from datetime import datetime, UTC
import select
from typing import Optional
from sqlalchemy.orm import Session

from app.common.utils.id_generator import IdGenerator
from app.pay_core.models.bbps_payment import BbpsPayment
from app.pay_core.repositories.port.payment_repository import PaymentRepository

class SqlPaymentRepository(PaymentRepository):
    def __init__(self, session : Session):
        self.session = session

    def save(self, payment : BbpsPayment):
        now = datetime.now(UTC)
        payment.payment_id = IdGenerator.generate_id()
        payment.create_time = now
        payment.update_time = now
        self.session.add(payment)
        return payment
    
    def update(self, payment : BbpsPayment):
        now = datetime.now(UTC)
        payment.update_time = now
        self.session.add(payment)
        return payment
    
    async def find_by_id(self, payment_id : str) -> Optional[BbpsPayment]:
        return await self.session.get(BbpsPayment, payment_id)
    
    async def find_by_order_id(self, order_id : str) -> Optional[BbpsPayment]:
        stmt = select(BbpsPayment).where(BbpsPayment.order_id == order_id)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()