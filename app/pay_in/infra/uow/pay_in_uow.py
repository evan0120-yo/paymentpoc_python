from sqlalchemy.ext.asyncio import AsyncSession
from functools import cached_property  # ← 每個 UoW 實例快取一次

from app.common.models.outbox_message import OutboxMessage
from app.common.repositories.outbox_repository import OutboxRepository
from app.common.uow.unit_of_work import UnitOfWork

# # 介面（型別標註用，讓上層依賴介面而非實作）
from app.pay_in.repositories.port.pay_in_record_repo import PayInRecordRepository
from app.pay_in.repositories.port.pay_in_attempt_repo import PayInAttemptRepository
from app.pay_in.repositories.port.pay_in_log_repo import PayInLogRepository

# # 具體實作（真正要 new 的）
from app.pay_in.repositories.sql_pay_in_record_repo import SqlPayInRecordRepository
from app.pay_in.repositories.sql_pay_in_attempt_repo import SqlPayInAttemptRepository
from app.pay_in.repositories.sql_pay_in_log_repo import SqlPayInLogRepository


class PayInUnitOfWork(UnitOfWork):
    """
    PayIn 模組的 Unit of Work
    - 持有一個短生命期 AsyncSession（由 Base UnitOfWork 在 __aenter__ 建好）
    - 對外暴露介面型別（Protocol）以利依賴反轉
    - 內部實際 new 對應的 SQL 實作
    """

    # 你 Base UnitOfWork 應該會在 __aenter__ 設定 self.session
    # 這裡只是把型別註明清楚，方便編輯器/型別檢查
    session: AsyncSession

    @cached_property
    def record_repo(self) -> PayInRecordRepository:
        # 回傳「介面型別」，實際是 SQL 實作
        return SqlPayInRecordRepository(self.session)

    @cached_property
    def attempt_repo(self) -> PayInAttemptRepository:
        return SqlPayInAttemptRepository(self.session)

    @cached_property
    def log_repo(self) -> PayInLogRepository:
        return SqlPayInLogRepository(self.session)
    
    @cached_property
    def outbox_repo(self) -> OutboxRepository:
        """Outbox Repository（共用）"""
        return OutboxRepository(self.session, OutboxMessage)