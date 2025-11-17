from datetime import datetime
from decimal import Decimal
from typing import Optional
from app.common.database import Base

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Numeric, Enum as SQLAlchemyEnum, DateTime, func, Integer

from app.pay_core.enums import BbpsPaymentStatusEnum

class BbpsPayment(Base):
    __tablename__ = "bbps_payment"

    payment_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    order_id: Mapped[str] = mapped_column(String(255), nullable=False)
    actual_payment_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(19, 4))
    bbps_payment_status: Mapped[Optional[BbpsPaymentStatusEnum]] = mapped_column(
        SQLAlchemyEnum(BbpsPaymentStatusEnum)
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    __mapper_args__ = {
        "version_id_col": version,
        # 可選：讓 SQLAlchemy 自動從 N -> N+1（數字型別會自動加 1）
        # "version_id_generator": False,  # 如果你想自己在 DB 端處理遞增才設 False
    }
