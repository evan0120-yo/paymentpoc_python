
from pydantic import BaseModel


class PayCoreRechargeSuccessReq(BaseModel):
    ref_id: str