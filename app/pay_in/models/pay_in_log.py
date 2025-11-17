from datetime import datetime
from typing import Optional
from app.common.database import Base

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Enum as SQLAlchemyEnum, DateTime, Text, func

from app.pay_in.enums import PayInActionEnum
from app.pay_in.enums import PayInDirectionEnum

class PayInLog(Base):
    __tablename__ = "pay_in_log"
    pay_in_log_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    pay_in_record_id: Mapped[str] = mapped_column(String(255), nullable=False)
    pay_in_attempt_id: Mapped[str] = mapped_column(String(255), nullable=False)
    order_id: Mapped[str] = mapped_column(String(255), nullable=False)
    ref_id: Mapped[str] = mapped_column(String(255), nullable=False)
    pay_in_action: Mapped[Optional[PayInActionEnum]] = mapped_column(SQLAlchemyEnum(PayInActionEnum))
    pay_in_direction: Mapped[Optional[PayInDirectionEnum]] = mapped_column(SQLAlchemyEnum(PayInDirectionEnum))
    pay_load: Mapped[Optional[str]] = mapped_column(Text)
    header: Mapped[Optional[str]] = mapped_column(Text)
    create_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())