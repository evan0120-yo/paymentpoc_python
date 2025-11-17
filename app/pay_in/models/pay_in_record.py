from datetime import datetime
from decimal import Decimal
from typing import Optional
from app.common.database import Base

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Numeric, Enum as SQLAlchemyEnum, DateTime, func, Integer

from app.pay_in.enums import PayInStatusEnum

class PayInRecord(Base):
    __tablename__ = "pay_in_record"
    pay_in_record_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    order_id: Mapped[str] = mapped_column(String(255), nullable=False)
    ref_id: Mapped[str] = mapped_column(String(255), nullable=False)
    final_channel_name: Mapped[str] = mapped_column(String(255))
    final_channel_txn_id: Mapped[str] = mapped_column(String(255))
    payment_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(19, 4), nullable=False)
    currency: Mapped[Optional[str]] = mapped_column(String(255), nullable=False)
    pay_in_status: Mapped[Optional[PayInStatusEnum]] = mapped_column(SQLAlchemyEnum(PayInStatusEnum))
    create_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    update_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    __mapper_args__ = {
        "version_id_col": version,
        # 可選：讓 SQLAlchemy 自動從 N -> N+1（數字型別會自動加 1）
        # "version_id_generator": False,  # 如果你想自己在 DB 端處理遞增才設 False
    }