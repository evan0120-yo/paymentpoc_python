
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.pay_core.models import BbpsOrder, BbpsPayment, BbpsRecharge

class PayCoreBo(BaseModel):
    # (這是 Pydantic v2 的語法)
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        from_attributes=True
    )
    
    bbps_order: Optional[BbpsOrder] = None
    bbps_payment: Optional[BbpsPayment] = None
    bbps_recharge: Optional[BbpsRecharge] = None
