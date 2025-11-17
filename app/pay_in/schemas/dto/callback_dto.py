

from typing import Optional
from pydantic import BaseModel

from app.pay_in.factory.channel_enum import ChannelEnum


class CallbackDto(BaseModel):
    raw_body: Optional[str] = None
    header: Optional[dict[str,str]] = None
    channel_enum: ChannelEnum