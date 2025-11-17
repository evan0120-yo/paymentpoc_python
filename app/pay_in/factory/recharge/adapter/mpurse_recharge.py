

from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.factory.recharge.pay_in_recharge_factory import IPayInRechargeFactory
from app.pay_in.factory.recharge.schemas.bo.pa_payment_bo import PaPaymentBo
from app.pay_in.factory.recharge.schemas.dto.pa_payment_dto import PaPaymentDto


class MpurseRecharge(IPayInRechargeFactory):

    @property
    def channel(
        self
    ) -> ChannelEnum:
        return ChannelEnum.MPURSE
    
    async def initiate_pa_payment(
        self,
        pa_payment_bo : PaPaymentBo
    ) -> None:
        
        bo = pa_payment_bo.mpurse_bo

        payload = (
            "{"
            + f'"currency":"{bo.currency}",'
            + f'"amount":"{bo.payment_amount}",'
            + f'"notify_url":"{bo.notify_url}",'
            + f'"callback_url":"{bo.callback_url}",'
            + f'"customer_id":"{bo.customer_id}",'
            + f'"remark":"{bo.remark}"'
            + "}"
        )

        return PaPaymentDto(
            channel_name=ChannelEnum.MPURSE.name,
            channel_txn_id="testMpurseFinalChannelTxnId",
            payment_amount=bo.payment_amount,
            currency=bo.currency,
            payload_resp=payload,
            is_success=True  # 👈 第二個 channel 成功
        )