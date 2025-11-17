from datetime import datetime
from decimal import Decimal
from typing import Optional
from app.common.database import Base

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Numeric, Enum as SQLAlchemyEnum, DateTime, func

from app.pay_in.enums import PayInAttemptStatusEnum


class PayInAttempt(Base):
    __tablename__ = "pay_in_attempt"

    pay_in_attempt_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    pay_in_record_id: Mapped[str] = mapped_column(String(255), nullable=False)
    order_id: Mapped[str] = mapped_column(String(255), nullable=False)
    ref_id: Mapped[str] = mapped_column(String(255), nullable=False)
    channel_name: Mapped[str] = mapped_column(String(255), nullable=False)
    channel_tx_id: Mapped[str] = mapped_column(String(255), nullable=False)
    payment_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(19, 4), nullable=False)
    currency: Mapped[Optional[str]] = mapped_column(String(255), nullable=False)
    channel_res_payload: Mapped[Optional[str]] = mapped_column(String(255))
    pay_in_attempt_status: Mapped[Optional[PayInAttemptStatusEnum]] = mapped_column(SQLAlchemyEnum(PayInAttemptStatusEnum))
    create_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    update_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

