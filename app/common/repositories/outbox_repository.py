from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
from typing import List
from app.common.models.outbox_message import OutboxStatusEnum


class OutboxRepository:
    """
    Outbox Repository
    
    ⚠️ 不直接綁定 Entity，由呼叫端提供
    """
    
    def __init__(self, session: AsyncSession, entity_class):
        """
        Args:
            session: SQLAlchemy Session
            entity_class: OutboxMessage Entity Class
        """
        self.session = session
        self.entity_class = entity_class
    
    def save(self, message):
        """儲存訊息"""
        self.session.add(message)
        return message
    
    async def update(self, message):
        """更新訊息 (merge 而不是 add)"""
        # ✅ 使用 merge 來更新已存在的物件
        # AsyncSession.merge() 是 async 方法,需要 await
        merged = await self.session.merge(message)
        return merged
    
    async def find_by_id(self, message_id: int):
        """根據 ID 查詢"""
        return await self.session.get(self.entity_class, message_id)
    
    async def find_pending_with_lock(
        self,
        limit: int = 100,
        max_retry: int = 3
    ) -> List:
        """
        查詢待發送的訊息（Advisory Lock）
        
        ⚠️ PostgreSQL 專用
        
        ✅ 修正：使用兩階段查詢
        1. raw SQL 取得要鎖定的 ID (Advisory Lock)
        2. ORM 查詢取得完整物件 (讓 Session 追蹤)
        
        為什麼要這樣改?
        - 舊版用 raw SQL + 手動建立物件 → SQLAlchemy 認為是新物件 (INSERT)
        - 新版用 ORM 查詢 → SQLAlchemy 知道是已存在的物件 (UPDATE)
        """
        # === 第一步: 用 raw SQL + Advisory Lock 取得要鎖定的 ID ===
        lock_stmt = text("""
            SELECT id FROM outbox_message
            WHERE status = :status
            AND retry_count < :max_retry
            AND pg_try_advisory_lock(id)
            ORDER BY create_time
            LIMIT :limit
        """)
        
        lock_result = await self.session.execute(
            lock_stmt,
            {
                "status": OutboxStatusEnum.PENDING.value,
                "max_retry": max_retry,
                "limit": limit
            }
        )
        
        # 取得被鎖定的 ID 列表
        locked_ids = [row.id for row in lock_result.fetchall()]
        
        if not locked_ids:
            return []
        
        # === 第二步: 用 ORM 查詢這些 ID 的完整物件 ===
        # ✅ 關鍵: 用 ORM 查詢,讓 SQLAlchemy Session 追蹤這些物件
        # 這樣後續修改會被識別為 UPDATE 而不是 INSERT
        stmt = select(self.entity_class).where(
            self.entity_class.id.in_(locked_ids)
        ).order_by(self.entity_class.create_time)
        
        result = await self.session.execute(stmt)
        messages = result.scalars().all()
        
        # 返回 Session 追蹤的物件列表
        return list(messages)