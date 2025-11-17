from abc import ABC, abstractmethod

from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.factory.recharge.schemas.bo.pa_payment_bo import PaPaymentBo
from app.pay_in.factory.recharge.schemas.dto.pa_payment_dto import PaPaymentDto


class IPayInRechargeFactory(ABC):

    @property
    @abstractmethod
    def channel(
        self
    ) -> ChannelEnum:
        pass

    @abstractmethod
    async def initiate_pa_payment(
        self,
        pa_payment_bo : PaPaymentBo
    ) -> PaPaymentDto:
        pass

    