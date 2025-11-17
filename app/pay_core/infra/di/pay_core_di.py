from app.pay_core.infra.di import dependencies as deps
from fastapi import FastAPI

from app.pay_core.apis import pay_core_api
from app.pay_core.events.pay_core_event import PayCoreEvent
from app.pay_core.infra.uow.pay_core_uow import PayCoreUnitOfWork
from app.pay_core.services.command.pay_core_service import PayCoreCommandService
from app.pay_core.services.query.pay_core_service import PayCoreQueryService
from app.pay_core.usecase.command.pay_core_usecase import PayCoreCommandUsecase


def include_pay_core_module(app: FastAPI):
    """
    將 PayCore 模組的 API 和 DI 註冊到 FastAPI App
    """
    print(">>> 正在註冊 [PayCore] 模組...")
    
    # --- A. 註冊 API 路由 ---
    app.include_router(pay_core_api.router)
    
    # --- B. 【關鍵】註冊本模組的 DI 規則 ---
    app.dependency_overrides[PayCoreCommandUsecase] = deps.get_command_usecase
    app.dependency_overrides[PayCoreUnitOfWork] = deps.get_uow
    app.dependency_overrides[PayCoreQueryService] = deps.get_query_service
    app.dependency_overrides[PayCoreCommandService] = deps.get_command_service
    app.dependency_overrides[PayCoreEvent] = deps.get_event_service
    
    print(">>> [PayCore] 模組註冊完成。")