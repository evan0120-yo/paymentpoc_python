from datetime import datetime, UTC
from typing import Optional
from app.common.enums.rabbit_enum import RabbitEnum
from app.common.service.outbox_service import OutboxService
from app.pay_core.infra.uow.pay_core_uow import PayCoreUnitOfWork


class PayCoreEvent:
    def __init__(
        self,
        outbox_service: OutboxService = OutboxService()
    ) -> None:
        self.outbox_service = outbox_service
        
    async def fire_payment_order_init(
        self,
    ) -> None:
        print("fire_payment_order_init")

    async def fire_order_duplicated(
        self,
    ) -> None:
        print("fire_order_duplicated")

    async def fire_order_not_found(
        self,
    ) -> None:
        print("fire_order_not_found")

    async def fire_recharge_not_found(
        self,
    ) -> None:
        print("fire_recharge_not_found")

    async def fire_recharge_success(
        self,
        uow: PayCoreUnitOfWork,
        user_id: str,
        order_id: str,
        ref_id: str,
        payment_amount: float,
        recharge_info: Optional[str]
    ) -> None:
        print("fire_recharge_success")

        binding = RabbitEnum.PAYCORE_RECHARGE_SUCCESS.value
        self.outbox_service.create_message(
            outbox_repo=uow.outbox_repo,
            aggregate_type="fire_recharge_success",
            aggregate_id=ref_id,
            event_type=binding.topic,
            payload={
                "user_id": user_id,
                "order_id": order_id,
                "ref_id": ref_id,
                "payment_amount": str(payment_amount),
                "recharge_info": recharge_info,
                "timestamp": datetime.now(UTC).isoformat()
            }
        )
        print(f"✅ Event saved to Outbox: {binding.topic}")