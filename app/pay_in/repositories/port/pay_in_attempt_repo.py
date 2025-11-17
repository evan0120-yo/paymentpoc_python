from typing import Protocol, runtime_checkable

from app.pay_in.enums.pay_in_attempt_status_enum import PayInAttemptStatusEnum
from app.pay_in.models.pay_in_attempt import PayInAttempt

@runtime_checkable
class PayInAttemptRepository(Protocol):
    def save(self, pay_in_attempt: PayInAttempt) -> PayInAttempt: ...
    def update(self, pay_in_attempt: PayInAttempt) -> PayInAttempt: ...
    def find_by_ref_id_and_status_async(self, ref_id: str, status: PayInAttemptStatusEnum) -> PayInAttempt: ...

__all__ = ["PayInAttemptRepository"]