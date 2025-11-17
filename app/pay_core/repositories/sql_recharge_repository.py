from datetime import datetime, UTC
from sqlalchemy import select
from typing import Optional
from sqlalchemy.orm import Session

from app.common.utils.id_generator import IdGenerator
from app.pay_core.models.bbps_recharge import BbpsRecharge
from app.pay_core.repositories.port.recharge_repository import RechargeRepository

class SqlRechargeRepository(RechargeRepository):

    def __init__(self, session: Session):
        self.session = session

    def save(self, recharge: BbpsRecharge):
        now = datetime.now(UTC)
        recharge.recharge_id = IdGenerator.generate_id()
        recharge.create_time = now
        recharge.update_time = now
        self.session.add(recharge)
        return recharge
    
    def update(self, recharge: BbpsRecharge):
        now = datetime.now(UTC)
        recharge.update_time = now
        self.session.add(recharge)
        return recharge
    
    async def find_by_id(self, recharge_id: str) -> Optional[BbpsRecharge]:
        return await self.session.get(BbpsRecharge, recharge_id)
    
    async def find_by_order_id(self, order_id: str) -> Optional[BbpsRecharge]:
        stmt = select(BbpsRecharge).where(BbpsRecharge.order_id == order_id)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()