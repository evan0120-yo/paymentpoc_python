from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field


class PaPaymentDto(BaseModel):
    is_success: bool = Field(..., description="是否成功")
    channel_name: str = Field(..., description="Channel 名稱")
    channel_txn_id: Optional[str] = Field(None, description="甲方交易 ID")
    payment_amount: Decimal = Field(..., description="金額")
    currency: str = Field(..., description="幣別")
    header_req: Optional[str] = Field(None, description="Request Header")
    payload_req: Optional[str] = Field(None, description="Request Payload")
    header_resp: Optional[str] = Field(None, description="Response Header")
    payload_resp: Optional[str] = Field(None, description="Response Payload")
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "is_success": True,
                    "channel_name": "billdesk",
                    "channel_txn_id": "testBilldeskFinalChannelTxnId",
                    "payment_amount": "199.00",
                    "currency": "TWD",
                    "header_req": "{}",
                    "payload_req": "{}",
                    "header_resp": "{}",
                    "payload_resp": "{}"
                }
            ]
        }
    }