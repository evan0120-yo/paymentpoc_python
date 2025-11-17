from datetime import datetime, UTC
from sqlalchemy.orm import Session
from typing import Protocol

from app.common.utils.id_generator import IdGenerator
from app.pay_in.models.pay_in_log import PayInLog


class SqlPayInLogRepository(Protocol):
    def __init__(
        self,
        session:Session
    ):
        self.session = session

    def save(
        self, 
        pay_in_log: PayInLog
    )-> PayInLog:
        now = datetime.now(UTC)
        pay_in_log.create_time = now
        pay_in_log.pay_in_log_id = IdGenerator.generate_id()
        self.session.add(pay_in_log)
        return pay_in_log