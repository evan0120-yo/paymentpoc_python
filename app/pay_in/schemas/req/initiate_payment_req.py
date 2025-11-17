

from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class InitiatePaymentReq(BaseModel):
    # 允許用欄位名或 alias 帶值
    model_config = ConfigDict(populate_by_name=True)
    
    user_id: str = Field(alias="userId")
    bill_id: str = Field(alias="billId")
    ref_id: str = Field(alias="refId")
    payment_amount:Decimal = Field(alias="paymentAmount")
    recharge_info: Optional[str] = Field(alias="rechargeInfo")

    