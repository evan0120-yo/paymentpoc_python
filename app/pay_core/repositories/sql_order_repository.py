from sqlalchemy import select
from sqlalchemy.orm import Session
from app.pay_core.repositories.port.order_repository import OrderRepository
from app.pay_core.models.bbps_order import BbpsOrder
from datetime import datetime, UTC
from typing import Optional

class SqlOrderRepository(OrderRepository):

    def __init__(self, session : Session):
        self.session = session

    def save(self, order : BbpsOrder):
        now = datetime.now(UTC)
        order.create_time = now
        order.update_time = now
        self.session.add(order)
        return order
    
    def update(self, order : BbpsOrder):
        now = datetime.now(UTC)
        order.update_time = now
        self.session.add(order)
        return order
    
    async def find_by_id(self, order_id : str) -> Optional[BbpsOrder]:
        return await self.session.get(BbpsOrder, order_id)
    
    async def find_by_ref_id(self, ref_id : str) -> Optional[BbpsOrder]:
        stmt = select(BbpsOrder).where(BbpsOrder.ref_id == ref_id)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()