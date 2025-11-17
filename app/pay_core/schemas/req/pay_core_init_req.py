
from decimal import Decimal
from pydantic import BaseModel, Field


class PayCoreInitReq(BaseModel):
    order_id: str = Field(...)
    recharge_id: str = Field(...)
    user_id: str = Field(...)
    ref_id: str = Field(...)
    recharge_info: str | None = None
    # 語感：
    # 1. Decimal: 我們使用 Python 內建的 `Decimal` 來對應資料庫的 `Numeric`
    # 2. Field(...): 我們用 Pydantic 的 `Field` 來增加「驗證規則」
    # 3. ... (省略號): 這是 Pydantic 的「語感」，代表「此欄位為必填」
    # 4. gt=Decimal("0.00"): 驗證規則，代表「必須大於 0」 (gt = Greater Than)
    actual_payment_amount: Decimal = Field(..., gt=Decimal("0.00"))