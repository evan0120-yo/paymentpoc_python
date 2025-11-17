import select
from typing import Optional
from sqlalchemy import select as sa_select
from sqlalchemy.orm import Session
from datetime import datetime, UTC

from app.common.utils.id_generator import IdGenerator
from app.pay_in.enums.pay_in_status_enum import PayInStatusEnum
from app.pay_in.models.pay_in_record import PayInRecord
from app.pay_in.repositories.port.pay_in_record_repo import PayInRecordRepository


class SqlPayInRecordRepository(PayInRecordRepository):
    def __init__(
        self, session:Session
    ): self.session = session

    def save(
        self, pay_in_record: PayInRecord
    ) -> PayInRecord:
        now = datetime.now(UTC)
        pay_in_record.create_time = now
        pay_in_record.update_time = now
        pay_in_record.pay_in_record_id = IdGenerator.generate_id()
        pay_in_record.pay_in_status = PayInStatusEnum.INIT
        self.session.add(pay_in_record)
        return pay_in_record
    
    def update(
        self, pay_in_record: PayInRecord
    ):
        now = datetime.now(UTC)
        pay_in_record.update_time = now
        self.session.add(pay_in_record)
        return pay_in_record
    
    async def find_by_ref_id_status_async(
        self, 
        ref_id: str,
        status: PayInStatusEnum
    ) -> Optional[PayInRecord]:
        stmt = sa_select(PayInRecord).where(
        (PayInRecord.ref_id == ref_id) &
        (PayInRecord.pay_in_status == status)
    )
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()
        