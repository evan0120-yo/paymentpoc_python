from datetime import datetime, UTC
from app.pay_core.enums.bbps_order_status_enum import BbpsOrderStatusEnum
from app.pay_core.infra.uow.pay_core_uow import PayCoreUnitOfWork
from app.pay_core.schemas.req.pay_core_init_req import PayCoreInitReq
from app.pay_core.schemas.req.pay_core_recharge_success_req import PayCoreRechargeSuccessReq
from app.pay_core.services.command.pay_core_service import PayCoreCommandService
from app.pay_core.services.query.pay_core_service import PayCoreQueryService
from app.pay_core.events import PayCoreEvent

class PayCoreCommandUsecase:
    def __init__(
         self,
         pay_core_query_service: PayCoreQueryService,
         pay_core_command_service: PayCoreCommandService,
         pay_core_event: PayCoreEvent,
         uow: PayCoreUnitOfWork
    ) -> None:
        self.pay_core_command_service = pay_core_command_service
        self.pay_core_query_service = pay_core_query_service
        self.pay_core_event = pay_core_event
        self.uow = uow

    async def create_payment_order_init(
        self,
        req : PayCoreInitReq
    ) -> None:
        # 1. findByRefid
        bbps_order = await self.pay_core_query_service.find_order_by_ref_id(req.ref_id)
        if bbps_order is not None:
            # 重複發送邏輯 event
            await self.pay_core_event.fire_order_duplicated()
        # 2. create
        order_repo = self.uow.order_repo
        payment_repo = self.uow.payment_repo
        recharge_repo = self.uow.recharge_repo
        self.pay_core_command_service.create_payment_order_init_async(
            order_repo=order_repo,
            payment_repo=payment_repo,
            recharge_repo=recharge_repo,
            order_id=req.order_id,
            recharge_id=req.recharge_id,
            user_id=req.user_id,
            ref_id=req.ref_id,
            actual_payment_amount=req.actual_payment_amount,
            recharge_info=req.recharge_info
        )
        # 3. save commit
        await self.uow.commit()
        # 4. init event
        await self.pay_core_event.fire_payment_order_init()

    async def handle_recharge_success(
        self,
        req: PayCoreRechargeSuccessReq
    )-> None:
        # 1. find bbps order
        bbps_order = await self.pay_core_query_service.find_order_by_ref_id(req.ref_id)
        # 2. 沒有Init的event
        if bbps_order is None:
            await self.pay_core_event.fire_order_not_found()
        # 3. find bbps recharge
        bbps_recharge = await self.pay_core_query_service.find_recharge_by_order_id(bbps_order.order_id)
        if bbps_recharge is None:
            await self.pay_core_event.fire_recharge_not_found()
        # 4. update order
        now = datetime.now(UTC)
        bbps_order.bbps_order_status = BbpsOrderStatusEnum.RECHARGED
        bbps_order.update_time = now
        # 5. update recharge
        bbps_recharge.bbps_recharge_status = BbpsOrderStatusEnum.RECHARGED
        bbps_recharge.update_time = now
        # 6. success event
        await self.pay_core_event.fire_recharge_success(
            uow=self.uow,
            user_id=bbps_order.user_id,
            order_id=bbps_order.order_id,
            ref_id=bbps_order.ref_id,
            payment_amount=bbps_order.actual_payment_amount,
            recharge_info=bbps_recharge.recharge_info
        )
        # 7. save commit
        await self.uow.commit()