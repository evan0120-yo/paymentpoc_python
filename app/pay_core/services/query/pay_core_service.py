from typing import Optional
from app.pay_core.models.bbps_order import BbpsOrder
from app.pay_core.models.bbps_recharge import BbpsRecharge
from app.pay_core.repositories.port.order_repository import OrderRepository
from app.pay_core.repositories.port.payment_repository import PaymentRepository
from app.pay_core.repositories.port.recharge_repository import RechargeRepository



class PayCoreQueryService:
    def __init__(
        self,
        order_repo: OrderRepository,
        recharge_repo: RechargeRepository,
        payment_repo: PaymentRepository
    ) -> None:
        self.order_repo = order_repo
        self.recharge_repo = recharge_repo
        self.payment_repo = payment_repo
        
    async def find_order_by_ref_id(
        self,
        ref_id: str
    ) -> Optional[BbpsOrder]:
        return await self.order_repo.find_by_ref_id(ref_id)
    
    async def find_recharge_by_order_id(
        self,
        order_id: str
    ) -> Optional[BbpsRecharge]:
        return await self.recharge_repo.find_by_order_id(order_id
    )