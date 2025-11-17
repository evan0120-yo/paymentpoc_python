

from typing import Optional

from pydantic import BaseModel
from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.schemas.bo.pay_in_bo import PayInBo


class SyncOrderDto(BaseModel):
    ref_id: str
    callback_channel: ChannelEnum
    pay_in_bo: Optional[PayInBo] = None
