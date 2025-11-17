
from datetime import datetime, UTC
from app.common.service.outbox_service import OutboxService
import decimal
from typing import Optional

from app.common.enums.rabbit_enum import RabbitEnum
from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.infra.uow.pay_in_uow import PayInUnitOfWork


class PayInEvent:
    def __init__(
        self,
        outbox_service: OutboxService = OutboxService()
    )-> None:
        self.outbox_service = outbox_service

    async def fire_pa_valided(
        self,
        uow: PayInUnitOfWork,
        user_id: str,
        order_id: str,
        recharge_id: str,
        ref_id: str,
        payment_amount: decimal,
        recharge_info: Optional[str]
    ) -> None:
        print("fire_pa_valided")
        binding = RabbitEnum.PAYIN_INIT_EVENT.value
        
        self.outbox_service.create_message(
            outbox_repo=uow.outbox_repo,
            aggregate_type="fire_pa_valided",
            aggregate_id=ref_id,
            event_type=binding.topic,
            payload={
                "user_id": user_id,
                "order_id": order_id,
                "recharge_id": recharge_id,
                "ref_id": ref_id,
                "payment_amount": str(payment_amount),
                "recharge_info": recharge_info,
                "timestamp": datetime.now(UTC).isoformat()
            }
        )
        print(f"✅ Event saved to Outbox: {binding.topic}")

    async def fire_callback_failed(
        self,
        channel_enum: ChannelEnum,
        ref_id: Optional[str],
        raw_body: Optional[str],
        header: Optional[dict[str, str]]
    ) -> None:
        print("fire_callback_failed")

    async def fire_callback_success(
        self,
        uow: PayInUnitOfWork,
        ref_id: Optional[str],
    ) -> None:
        print("fire_callback_success")

        binding = RabbitEnum.PAYIN_CALLBACK_SUCCESS.value
        self.outbox_service.create_message(
            outbox_repo=uow.outbox_repo,
            aggregate_type="fire_callback_success",
            aggregate_id=ref_id,
            event_type=binding.topic,
            payload={
                "ref_id": ref_id,
                "timestamp": datetime.now(UTC).isoformat()
            }
        )
        print(f"✅ Event saved to Outbox: {binding.topic}")