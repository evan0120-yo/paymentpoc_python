


from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.factory.recharge.pay_in_recharge_factory import IPayInRechargeFactory
from app.pay_in.factory.recharge.schemas.bo.pa_payment_bo import PaPaymentBo
from app.pay_in.factory.recharge.schemas.dto.pa_payment_dto import PaPaymentDto


class BilldeskRecharge(IPayInRechargeFactory):

    @property
    def channel(
        self
    ) -> ChannelEnum:
        return ChannelEnum.BILLDESK
    
    async def initiate_pa_payment(
        self,
        pa_payment_bo : PaPaymentBo
    ) -> None:
        
        bo = pa_payment_bo.billdesk_bo

        payload = (
            "{"
            + f'"product_code":"{bo.product_code}",'
            + f'"merchant_order_no":"{bo.merchant_order_no}",'
            + f'"currency":"{bo.currency}",'
            + f'"amount":"{bo.payment_amount}",'
            + f'"notify_url":"{bo.notify_url}",'
            + f'"callback_url":"{bo.callback_url}",'
            + f'"customer_id":"{bo.customer_id}",'
            + f'"remark":"{bo.remark}"'
            + "}"
        )

        return PaPaymentDto(
            channel_name=ChannelEnum.BILLDESK.name,
            channel_txn_id="testBilldeskFinalChannelTxnId",
            payment_amount=bo.payment_amount,
            currency=bo.currency,
            payload_resp=payload,
            is_success=False  # 👈 測試用：第一個 channel 失敗
        )
        
