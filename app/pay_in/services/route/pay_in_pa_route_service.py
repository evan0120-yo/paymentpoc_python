import decimal
from typing import List, Optional
from app.pay_in.factory.callback.pay_in_callback_map import PayInCallbackMap
from app.pay_in.factory.recharge.pay_in_recharge_factory import IPayInRechargeFactory
from app.pay_in.factory.recharge.pay_in_recharge_map import PayInRechargeMap
from app.pay_in.factory.recharge.schemas.bo.pa_payment_bo import BilldeskPaPaymentBo, MpursePaPaymentBo, PaPaymentBo
from app.pay_in.factory.recharge.schemas.dto.pa_payment_dto import PaPaymentDto
from app.pay_in.infra.uow.pay_in_uow import PayInUnitOfWork
from app.pay_in.schemas.dto.callback_dto import CallbackDto
from app.pay_in.schemas.dto.callback_pa_dto import CallbackPaDto
from app.pay_in.schemas.dto.save_pa_pay_in_dto import SavePaPayInDto
from app.pay_in.schemas.dto.sync_order_dto import SyncOrderDto
from app.pay_in.services.command.pay_in_route_service import PayInRouteCommandService


class PayInPaRouteService:
    def __init__(
        self,
        pay_in_route_command_service: PayInRouteCommandService,
        pay_in_recharge_map: PayInRechargeMap,
        pay_in_callback_map: PayInCallbackMap
    ):
        self.pay_in_route_command_service = pay_in_route_command_service
        self.pay_in_recharge_map = pay_in_recharge_map
        self.pay_in_callback_map = pay_in_callback_map

    async def execute_pa(
        self,
        uow: PayInUnitOfWork,
        order_id: str,
        recharge_id: str,
        user_id: str,
        bill_id: str,
        ref_id: str,
        payment_amount: decimal,
        recharge_info: Optional[str],
        currency: str
    ) -> PaPaymentDto:
        # 1. 取得排序好的 channel 列表
        factories: List[IPayInRechargeFactory] = (
            self.pay_in_recharge_map.get_default_channel_list()
        )
        if not factories:
            raise ValueError("No channel found")
        # 2. 遍歷 channel 列表
        pay_in_record = None
        for channel in factories:
            # 2.1 建立 BO（給 Provider 用）
            bo = PaPaymentBo(
                mpurse_bo=MpursePaPaymentBo(
                    payment_amount=payment_amount,
                    currency=currency
                ),
                billdesk_bo=BilldeskPaPaymentBo(
                    payment_amount=payment_amount,
                    currency=currency
                )
            )
            # 2.2 呼叫 Provider
            pa_payment_dto = await channel.initiate_pa_payment(bo)
            # 2.3 儲存 PayIn 記錄（使用 Command Service）
            save_dto = SavePaPayInDto(
                order_id=order_id,
                recharge_id=recharge_id,
                user_id=user_id,
                bill_id=bill_id,
                ref_id=ref_id,
                payment_amount=payment_amount,
                recharge_info=recharge_info,
                pa_payment_dto=pa_payment_dto,
                pay_in_record=pay_in_record
            )
                
            # 👇 呼叫 CommandService（傳入 Repository）
            pay_in_record = self.pay_in_route_command_service.save_pa_payin_bo(
                dto=save_dto,
                pay_in_record_repo=uow.record_repo,      # 👈 傳入 Repository
                pay_in_attempt_repo=uow.attempt_repo,
                pay_in_log_repo=uow.log_repo
            )
            # 2.4 uow.commit()
            await uow.commit()
            # 2.5 check loop break
            if pa_payment_dto.is_success:
                return pa_payment_dto
            

    async def handle_pa_callback(
        self, 
        callback_dto: CallbackDto
    ) -> CallbackPaDto:
        return await self.pay_in_callback_map.get(callback_dto.channel_enum).handle_pa_callback(callback_dto)
    

    async def sync_order_status(
        self,
        sync_order_dto: SyncOrderDto,
    ) -> CallbackPaDto:
        return await self.pay_in_callback_map.get(sync_order_dto.callback_channel).sync_order_status(sync_order_dto)



        
    

