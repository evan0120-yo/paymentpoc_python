from typing import Optional
from app.pay_core.models.bbps_order import BbpsOrder
from app.pay_core.models.bbps_payment import BbpsPayment
from app.pay_core.models.bbps_recharge import BbpsRecharge
from app.pay_core.schemas.bo.pay_core_bo import PayCoreBo
from app.pay_core.repositories.port.order_repository import OrderRepository
from app.pay_core.repositories.port.payment_repository import PaymentRepository
from app.pay_core.repositories.port.recharge_repository import RechargeRepository
from app.pay_core.enums import BbpsOrderStatusEnum, BbpsPaymentStatusEnum, BbpsRechargeStatusEnum


class PayCoreCommandService:

    def __init__(
        self
    )-> None:
        pass
    
    def create_payment_order_init_async(
        self,
        order_repo: OrderRepository,
        payment_repo: PaymentRepository,
        recharge_repo: RechargeRepository,
        order_id: str,
        recharge_id: str,
        user_id: str,
        ref_id: str,
        actual_payment_amount: float,
        recharge_info: Optional[str],
    ) -> PayCoreBo:
        order = BbpsOrder(
            order_id=order_id,
            user_id=user_id,
            ref_id=ref_id,
            actual_payment_amount=actual_payment_amount,
            bbps_order_status=BbpsOrderStatusEnum.INIT,
        )
        order_repo.save(order)

        payment = BbpsPayment(
            order_id=order_id,
            actual_payment_amount=actual_payment_amount,
            bbps_payment_status=BbpsPaymentStatusEnum.INIT
        )
        payment_repo.save(payment)

        recharge = BbpsRecharge(
            recharge_id=recharge_id,
            order_id=order_id,
            recharge_info=recharge_info,
            bbps_recharge_status=BbpsRechargeStatusEnum.INIT,
        )
        recharge_repo.save(recharge)

        return PayCoreBo(order=order, payment=payment, recharge=recharge)