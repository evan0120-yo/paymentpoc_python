

from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class MpursePaPaymentBo(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    payment_amount: Decimal = Field(..., description="金額")
    currency: str = Field(..., description="幣別")
    product_code: Optional[str] = Field(None, description="產品代碼")
    merchant_order_no: Optional[str] = Field(None, description="商戶訂單號")
    notify_url: Optional[str] = Field(None, description="通知 URL")
    callback_url: Optional[str] = Field(None, description="回調 URL")
    customer_id: Optional[str] = Field(None, description="客戶 ID")
    remark: Optional[str] = Field(None, description="備註")


class BilldeskPaPaymentBo(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    product_code: Optional[str] = Field(None, description="產品代碼")
    merchant_order_no: Optional[str] = Field(None, description="商戶訂單號")
    payment_amount: Optional[Decimal] = Field(None, description="金額")
    currency: Optional[str] = Field(None, description="幣別")
    notify_url: Optional[str] = Field(None, description="通知 URL")
    callback_url: Optional[str] = Field(None, description="回調 URL")
    customer_id: Optional[str] = Field(None, description="客戶 ID")
    remark: Optional[str] = Field(None, description="備註")


class PaPaymentBo(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    mpurse_bo: MpursePaPaymentBo = Field(description="Mpurse BO")
    billdesk_bo: BilldeskPaPaymentBo = Field(description="Billdesk BO")