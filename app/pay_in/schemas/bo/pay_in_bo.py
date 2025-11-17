from typing import Optional
from pydantic import BaseModel, ConfigDict

from app.pay_in.models import PayInRecord
from app.pay_in.models.pay_in_attempt import PayInAttempt
from app.pay_in.models.pay_in_log import PayInLog


class PayInBo(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, from_attributes=True)

    pay_in_record: Optional[PayInRecord] = None
    pay_in_attempt: Optional[PayInAttempt] = None
    pay_in_log: Optional[PayInLog] = None