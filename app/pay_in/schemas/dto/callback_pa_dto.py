from typing import Optional

from pydantic import BaseModel
from app.pay_in.enums.pay_in_callback_enum import PayInCallbackEnum
from app.pay_in.factory.channel_enum import ChannelEnum


class CallbackPaDto(BaseModel):
    is_success: bool
    ref_id: str
    callback_channel: ChannelEnum
    raw_body: Optional[str] = None
    header: Optional[dict[str, str]] = None