from sqlalchemy.orm import Session, sessionmaker
from typing import Optional
import logging
from functools import cached_property

from app.common.repositories.outbox_repository import OutboxRepository

logger = logging.getLogger(__name__)


class UnitOfWork:
    """
    Unit of Work - 管理 transaction
    
    用法：
        with UnitOfWork(session_factory) as uow:
            uow.order_repo.save(...)
            uow.commit()
    """
    
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory
        self._session: Optional[Session] = None
    
    async def __aenter__(self):
        """進入 "async" context manager"""
        self._session = self.session_factory()
        return self
    
    async def __aexit__(self, exc_type, _exc_val, _exc_tb):
        """
        離開 "async" context manager
        """
        if exc_type is not None:
            # 有例外發生，rollback
            logger.warning(f"Transaction failed with {exc_type.__name__}, rolling back")
            await self.rollback() # <--- 你的 rollback 是 async，正確
        
        # 無論如何都要關閉 session
        # 【重要】: _session.close() 必須是 async
        # (我假設你用 AsyncSession，它有關閉的方法)
        await self._session.close()
    
    @property
    def session(self) -> Session:
        """取得當前 session"""
        if self._session is None:
            raise RuntimeError(
                "UnitOfWork not initialized. "
                "Use 'with UnitOfWork() as uow:' instead."
            )
        return self._session
    
    async def commit(self):
        """提交 transaction"""
        await self._session.commit()
    
    async def rollback(self):
        """回滾 transaction"""
        await self._session.rollback()
    
    async def flush(self):
        """Flush（不 commit，但同步到 DB）"""
        await self._session.flush()