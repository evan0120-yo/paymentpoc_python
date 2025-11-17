from typing import Protocol, runtime_checkable

from app.pay_in.models.pay_in_log import PayInLog

@runtime_checkable
class PayInLogRepository(Protocol):
    def save(self, pay_in_log:PayInLog) -> PayInLog: ...
__all__ = ["PayInLogRepository"]