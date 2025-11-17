

from app.common.utils.id_generator import IdGenerator
from app.pay_in.schemas.dto.callback_dto import CallbackDto
from app.pay_in.events.pay_in_event import PayInEvent
from app.pay_in.infra.uow.pay_in_uow import PayInUnitOfWork
from app.pay_in.schemas.dto.sync_order_dto import SyncOrderDto
from app.pay_in.schemas.req.initiate_payment_req import InitiatePaymentReq
from app.pay_in.services.command.pay_in_service import PayInCommandService
from app.pay_in.services.query.pay_in_service import PayInQueryService
from app.pay_in.services.route.pay_in_pa_route_service import PayInPaRouteService


class PayInCommandUsecase:
    def __init__(
        self,
        pay_in_query_service: PayInQueryService,
        pay_in_command_service: PayInCommandService,
        pay_in_event: PayInEvent,
        pay_in_pa_route_service: PayInPaRouteService,
        uow: PayInUnitOfWork
    )->None:
        self.pay_in_query_service = pay_in_query_service
        self.pay_in_command_service = pay_in_command_service
        self.pay_in_event = pay_in_event
        self.pay_in_pa_route_service = pay_in_pa_route_service
        self.uow = uow
        
    async def initiate_pa_payment(
        self,
        req : InitiatePaymentReq
    ) -> None:
        order_id = IdGenerator.generate_id()
        recharge_id = IdGenerator.generate_id()
        user_id = req.user_id
        ref_id = req.ref_id
        payment_amount = req.payment_amount
        recharge_info = req.recharge_info
        # 1. user是否存在(這裡跳過)
        # 2. 檢查金額是否正確並且檢查billid是否存在
        # 3. init paycore order單
        await self.pay_in_event.fire_pa_valided(
            uow=self.uow,
            user_id = user_id, 
            order_id = order_id, 
            recharge_id = recharge_id,
            ref_id = ref_id,
            payment_amount = payment_amount, 
            recharge_info = recharge_info
        )
        # 4. choice channel -> call甲方 and save payin
        await self.pay_in_pa_route_service.execute_pa(
            uow=self.uow,
            order_id=order_id,
            recharge_id=recharge_id,
            user_id=user_id,
            bill_id=req.bill_id,
            ref_id=ref_id,
            payment_amount=payment_amount,
            recharge_info=recharge_info,
            currency="TWD"  # 假資料，正常從 biller 拿
        )

    async def handle_pa_callback(
        self,
        callback_dto:CallbackDto
    ) -> None:
        # 1. apapter to handle callback
        callback_pa_dto = await self.pay_in_pa_route_service.handle_pa_callback(callback_dto)
        ref_id = callback_pa_dto.ref_id
        # 2. findpayin record and attempt
        pay_in_bo = await self.pay_in_query_service.query_pay_in_bo(
            ref_id=ref_id
        )
        if pay_in_bo is None:
            # 2.1 save retry callback event
            await self.pay_in_event.fire_callback_failed(
                ref_id=ref_id,
                channel_enum=callback_pa_dto.callback_channel,
                raw_body=callback_pa_dto.raw_body,
                header=callback_pa_dto.header
            )
            return None
        # 3. update payin record and attempt
        pay_in_bo = await self.pay_in_command_service.update_pa_callback_pre_check(
            pay_in_bo=pay_in_bo,
            callback_pa_dto=callback_pa_dto
        )
        # 4. insert log
        pay_in_bo = await self.pay_in_command_service.save_pa_callback_log(
            pay_log_repo=self.uow.log_repo,
            pay_in_bo=pay_in_bo,
            callback_pa_dto=callback_pa_dto
        )
        # 5. save commit
        await self.uow.commit()
        # 6. query and guard payin bo
        sync_order_dto = SyncOrderDto(
            ref_id=ref_id, 
            callback_channel=callback_pa_dto.callback_channel, 
            pay_in_bo=pay_in_bo
        )
        pay_in_bo = await self.pay_in_query_service.query_sync_order(sync_order_dto)
        # 7. adapter -> handle check callback
        callback_pa_dto = await self.pay_in_pa_route_service.sync_order_status(sync_order_dto)
        # 8. update payin record
        pay_in_bo = await self.pay_in_command_service.update_pa_callback(
            pay_in_bo=pay_in_bo,
            callback_pa_dto=callback_pa_dto
        )
        # 9. publish > save outbox
        await self.pay_in_event.fire_callback_success(
            uow=self.uow,
            ref_id=ref_id
        )
        # 10. save commit
        await self.uow.commit()