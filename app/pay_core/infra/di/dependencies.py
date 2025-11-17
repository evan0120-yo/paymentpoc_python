from fastapi import Depends
from typing import AsyncGenerator
from app.common.database import AsyncSessionFactory

# --- 2. 匯入 "本模組" 的型別 ---
from app.pay_core.infra.uow import PayCoreUnitOfWork
from app.pay_core.repositories.sql_order_repository import SqlOrderRepository
from app.pay_core.repositories.sql_payment_repository import SqlPaymentRepository
from app.pay_core.repositories.sql_recharge_repository import SqlRechargeRepository
from app.pay_core.usecase.command.pay_core_usecase import PayCoreCommandUsecase
from app.pay_core.services.command.pay_core_service import PayCoreCommandService
from app.pay_core.services.query.pay_core_service import PayCoreQueryService
from app.pay_core.events.pay_core_event import PayCoreEvent

#Uow

async def get_uow() -> AsyncGenerator[PayCoreUnitOfWork, None]:
    """Provider: 提供 UoW (管理生命週期, 給 CommandUsecase 用)"""
    async with PayCoreUnitOfWork(AsyncSessionFactory) as uow:
        yield uow
# service

def get_command_service() -> PayCoreCommandService:
    """Provider: 提供 Command Service (無狀態, 直接 new)"""
    return PayCoreCommandService()

async def get_event_service() -> PayCoreEvent:
    """Provider: 提供 Event Service (無狀態, 直接 new)"""
    return PayCoreEvent()

async def get_query_service(
    uow: PayCoreUnitOfWork = Depends(get_uow)  # 👈 修正：先取得 UoW
) -> PayCoreQueryService:
    session = uow.session
    return PayCoreQueryService(
        order_repo=SqlOrderRepository(session),
        payment_repo=SqlPaymentRepository(session),
        recharge_repo=SqlRechargeRepository(session)
        )

# usecase

async def get_command_usecase(
    # FastAPI 會自動解析下面的 Depends，
    # 並去執行對應的 Provider 函式 (例如 get_uow)
    uow: PayCoreUnitOfWork = Depends(get_uow),
    query_service: PayCoreQueryService = Depends(get_query_service),
    command_service: PayCoreCommandService = Depends(get_command_service),
    event_service: PayCoreEvent = Depends(get_event_service)
) -> PayCoreCommandUsecase:
    """
    Provider (組合器): 
    組合 Command Usecase
    """
    return PayCoreCommandUsecase(
        pay_core_query_service=query_service,
        pay_core_command_service=command_service,
        pay_core_event=event_service,
        uow=uow
    )

# listener
async def get_command_usecase_for_listener() -> AsyncGenerator[PayCoreCommandUsecase, None]:
    """
    提供 UseCase 給 Listener 使用
    
    ⚠️ 這個版本不使用 Depends(),適合在非 FastAPI context 中使用
    (例如: RabbitMQ Listener, Background Worker 等)
    """
    async with PayCoreUnitOfWork(AsyncSessionFactory) as uow:
        # 建立 Services
        command_service = PayCoreCommandService()
        event_service = PayCoreEvent()
        
        # 建立 Query Service (需要 session)
        query_service = PayCoreQueryService(
            order_repo=SqlOrderRepository(uow.session),
            payment_repo=SqlPaymentRepository(uow.session),
            recharge_repo=SqlRechargeRepository(uow.session)
        )
        
        # 組合 UseCase
        usecase = PayCoreCommandUsecase(
            pay_core_query_service=query_service,
            pay_core_command_service=command_service,
            pay_core_event=event_service,
            uow=uow
        )
        
        yield usecase
