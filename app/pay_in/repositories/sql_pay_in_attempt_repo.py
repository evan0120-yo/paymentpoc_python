from datetime import datetime, UTC
from sqlalchemy import select as sa_select
from sqlalchemy.orm import Session
from app.common.utils.id_generator import IdGenerator
from app.pay_in.enums.pay_in_attempt_status_enum import PayInAttemptStatusEnum
from app.pay_in.models.pay_in_attempt import PayInAttempt
from app.pay_in.repositories.port.pay_in_attempt_repo import PayInAttemptRepository


class SqlPayInAttemptRepository(PayInAttemptRepository):
    def __init__(
        self, 
        session:Session
    ):
        self.session = session

    def save(
        self,
        pay_in_attempt: PayInAttempt
    ) -> PayInAttempt:
        now = datetime.now(UTC)
        pay_in_attempt.create_time = now
        pay_in_attempt.update_time = now
        pay_in_attempt.pay_in_attempt_id = IdGenerator.generate_id()
        self.session.add(pay_in_attempt)
        return pay_in_attempt
    
    def update(
        self,
        pay_in_attempt: PayInAttempt
    ):
        now = datetime.now(UTC)
        pay_in_attempt.update_time = now
        self.session.add(pay_in_attempt)
        return pay_in_attempt
    
    async def find_by_ref_id_and_status_async(
        self,
        ref_id: str,
        status: PayInAttemptStatusEnum,
    ) -> PayInAttempt | None:
        stmt = sa_select(PayInAttempt).where(
            (PayInAttempt.ref_id == ref_id) &
            (PayInAttempt.pay_in_attempt_status == status)
        )

        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()