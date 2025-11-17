from typing import AsyncGenerator

from fastapi import Depends

from app.common.database import AsyncSessionFactory
from app.pay_in.events.pay_in_event import PayInEvent
from app.pay_in.factory.callback.adapter.mpurse_callback import MpurseCallbackAdapter
from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.factory.recharge.adapter.billdesk_recharge import BilldeskRecharge
from app.pay_in.factory.recharge.adapter.mpurse_recharge import MpurseRecharge
from app.pay_in.factory.recharge.pay_in_recharge_map import PayInRechargeMap
from app.pay_in.infra.uow.pay_in_uow import PayInUnitOfWork
from app.pay_in.services.command.pay_in_route_service import PayInRouteCommandService
from app.pay_in.services.command.pay_in_service import PayInCommandService
from app.pay_in.services.query.pay_in_service import PayInQueryService
from app.pay_in.services.route.pay_in_pa_route_service import PayInPaRouteService
from app.pay_in.usecases.command.pay_in_usecase import PayInCommandUsecase

# factory相關
def get_payin_recharge_map() -> PayInRechargeMap:
    factories = [
        MpurseRecharge(),
        BilldeskRecharge(),
    ]
    return PayInRechargeMap(factories_in_order=factories)
# Uow
async def get_uow() -> AsyncGenerator[PayInUnitOfWork, None]:
    """Provider: 提供 UoW (管理生命週期, 給 CommandUsecase 用)"""
    async with PayInUnitOfWork(AsyncSessionFactory) as uow:
        yield uow

# Service
def get_pay_in_route_command_service() -> PayInRouteCommandService:
    return PayInRouteCommandService()

def get_pay_in_command_service() -> PayInCommandService:
    """Provider: 提供 PayInCommandService（無狀態）"""
    return PayInCommandService()

def get_pay_in_pa_route_service(
    pay_in_route_command_service: PayInRouteCommandService = Depends(get_pay_in_route_command_service),
    pay_in_recharge_map: PayInRechargeMap = Depends(get_payin_recharge_map)
) -> PayInPaRouteService:
    mpurse_adapter = MpurseCallbackAdapter(
        # 如果它需要 repo / service，就從這裡塞進去
        # pay_in_repo=pay_in_repo,
        # ...
    )
    pay_in_callback_map = {
        ChannelEnum.MPURSE: mpurse_adapter,  # 👈 放 instance
    }
    return PayInPaRouteService(
        pay_in_callback_map=pay_in_callback_map,
        pay_in_route_command_service=pay_in_route_command_service,
        pay_in_recharge_map=pay_in_recharge_map
    )

async def get_pay_in_query_service(
    uow: PayInUnitOfWork = Depends(get_uow)
) -> PayInQueryService:
    return PayInQueryService(
        pay_in_record_repo = uow.record_repo,
        pay_in_attempt_repo = uow.attempt_repo,
        pay_in_log_repo = uow.log_repo
    )

# Event
async def get_pay_in_event() -> PayInEvent:
    """Provider: 提供 PayInEvent（無狀態）"""
    return PayInEvent()

# Usecase
async def get_command_usecase(
    uow: PayInUnitOfWork = Depends(get_uow),
    pay_in_query_service: PayInQueryService = Depends(get_pay_in_query_service),
    pay_in_command_service: PayInCommandService = Depends(get_pay_in_command_service),
    pay_in_event: PayInEvent = Depends(get_pay_in_event),
    pay_in_pa_route_service: PayInPaRouteService = Depends(get_pay_in_pa_route_service)
) -> PayInCommandUsecase:
    return PayInCommandUsecase(
        pay_in_query_service=pay_in_query_service,
        pay_in_command_service=pay_in_command_service,
        pay_in_event=pay_in_event,
        pay_in_pa_route_service=pay_in_pa_route_service,
        uow=uow
    )

