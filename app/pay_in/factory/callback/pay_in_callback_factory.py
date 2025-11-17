from abc import ABC, abstractmethod

from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.schemas.dto.callback_dto import CallbackDto
from app.pay_in.schemas.dto.callback_pa_dto import CallbackPaDto
from app.pay_in.schemas.dto.sync_order_dto import SyncOrderDto


class IPayInCallbackFactory(ABC):

    @property
    @abstractmethod
    def channel(
        self
    ) -> ChannelEnum:
        pass

    @abstractmethod
    async def handle_pa_callback(
        self,
        callback_dto : CallbackDto
    ) -> CallbackPaDto:
        pass

    @abstractmethod
    async def sync_order_status(
        self,
        sync_order_dto : SyncOrderDto
    ) -> CallbackPaDto:
        pass