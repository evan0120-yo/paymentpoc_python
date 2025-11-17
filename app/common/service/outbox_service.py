from app.common.models.outbox_message import OutboxMessage, OutboxStatusEnum
from app.common.repositories.outbox_repository import OutboxRepository
from datetime import datetime
from typing import Dict, Any


class OutboxService:
    """Outbox Service（共用）"""
    
    def __init__(self):
        """無狀態"""
        pass
    
    def create_message(
        self,
        outbox_repo: OutboxRepository,
        aggregate_type: str,
        aggregate_id: str,
        event_type: str,
        payload: Dict[str, Any]
    ) -> OutboxMessage:
        """建立並保存 Outbox 訊息"""
        message = OutboxMessage(
            # id 自動產生（autoincrement）
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            event_type=event_type,
            payload=payload,
            status=OutboxStatusEnum.PENDING.value,
            retry_count=0,
            create_time=datetime.utcnow()
        )
        
        return outbox_repo.save(message)