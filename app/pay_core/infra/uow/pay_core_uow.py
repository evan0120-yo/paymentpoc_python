from sqlalchemy.ext.asyncio import AsyncSession
from functools import cached_property  # ← 每個 UoW 實例快取一次

from app.common.models.outbox_message import OutboxMessage
from app.common.repositories.outbox_repository import OutboxRepository
from app.common.uow.unit_of_work import UnitOfWork

# 介面（型別標註用，讓上層依賴介面而非實作）
from app.pay_core.repositories.port.order_repository import OrderRepository
from app.pay_core.repositories.port.payment_repository import PaymentRepository
from app.pay_core.repositories.port.recharge_repository import RechargeRepository

# 具體實作（真正要 new 的）
from app.pay_core.repositories.sql_order_repository import SqlOrderRepository
from app.pay_core.repositories.sql_payment_repository import SqlPaymentRepository
from app.pay_core.repositories.sql_recharge_repository import SqlRechargeRepository


class PayCoreUnitOfWork(UnitOfWork):
    """
    PayCore 模組的 Unit of Work
    - 持有一個短生命期 AsyncSession（由 Base UnitOfWork 在 __aenter__ 建好）
    - 對外暴露介面型別（Protocol）以利依賴反轉
    - 內部實際 new 對應的 SQL 實作
    """

    # 你 Base UnitOfWork 應該會在 __aenter__ 設定 self.session
    # 這裡只是把型別註明清楚，方便編輯器/型別檢查
    session: AsyncSession

    @cached_property
    def order_repo(self) -> OrderRepository:
        # 回傳「介面型別」，實際是 SQL 實作
        return SqlOrderRepository(self.session)

    @cached_property
    def payment_repo(self) -> PaymentRepository:
        return SqlPaymentRepository(self.session)

    @cached_property
    def recharge_repo(self) -> RechargeRepository:
        return SqlRechargeRepository(self.session)
    
    @cached_property
    def outbox_repo(self) -> OutboxRepository:
        """Outbox Repository（共用）"""
        return OutboxRepository(self.session, OutboxMessage)