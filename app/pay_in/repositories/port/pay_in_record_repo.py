from typing import Protocol, Optional, runtime_checkable

from app.pay_in.enums.pay_in_status_enum import PayInStatusEnum
from app.pay_in.models.pay_in_record import PayInRecord

@runtime_checkable
class PayInRecordRepository(Protocol):
    def save(self, pay_in_record: PayInRecord) -> PayInRecord: ...
    def update(self, pay_in_record: PayInRecord) -> PayInRecord: ...
    async def find_by_ref_id_status_async(self, ref_id: str, status:PayInStatusEnum) -> Optional[PayInRecord]: ...

__all__ = ["PayInRecordRepository"]