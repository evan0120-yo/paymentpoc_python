

from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.pay_in.factory.recharge.schemas.dto.pa_payment_dto import PaPaymentDto
from app.pay_in.models.pay_in_record import PayInRecord


class SavePaPayInDto(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)  # 保留
    
    order_id: str
    recharge_id: str
    user_id: str
    bill_id: str
    ref_id: str
    payment_amount: Decimal
    recharge_info: Optional[str]
    pa_payment_dto: PaPaymentDto
    pay_in_record: Optional[PayInRecord]