from sqlalchemy import String, JSON, Integer, DateTime, Index, BigInteger
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, UTC

from app.common.enums.outbox_status_enum import OutboxStatusEnum
from app.common.database import Base


class OutboxMessage(Base):
    """Outbox Message（PostgreSQL Advisory Lock 版本）"""
    
    __tablename__ = "outbox_message"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="訊息 ID")
    aggregate_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="聚合根類型")
    aggregate_id: Mapped[str] = mapped_column(String(50), nullable=False, comment="聚合根 ID")
    event_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="事件類型（Topic）")
    payload: Mapped[dict] = mapped_column(JSON, nullable=False, comment="訊息內容")
    status: Mapped[str] = mapped_column(String(20), default=OutboxStatusEnum.PENDING.value, comment="狀態")
    retry_count: Mapped[int] = mapped_column(Integer, default=0, comment="重試次數")
    create_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(UTC),
        comment="建立時間"
    )
    sent_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, comment="發送時間")
    error_message: Mapped[str | None] = mapped_column(String(500), nullable=True, comment="錯誤訊息")
    
    __table_args__ = (
        Index('idx_status_create_time', 'status', 'create_time'),
        Index('idx_aggregate', 'aggregate_type', 'aggregate_id'),
    )