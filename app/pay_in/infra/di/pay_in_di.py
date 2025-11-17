from app.pay_in.events.pay_in_event import PayInEvent
from app.pay_in.infra.di import dependencies as deps
from fastapi import FastAPI

from app.pay_in.apis import callback_route_api, pay_in_api
from app.pay_in.infra.uow.pay_in_uow import PayInUnitOfWork
from app.pay_in.services.command.pay_in_service import PayInCommandService
from app.pay_in.services.query.pay_in_service import PayInQueryService
from app.pay_in.services.route.pay_in_pa_route_service import PayInPaRouteService
from app.pay_in.usecases.command.pay_in_usecase import PayInCommandUsecase


def include_pay_in_module(app:FastAPI):
    print(">>> 正在註冊 [PayIn] 模組...")
    app.include_router(pay_in_api.router)
    app.include_router(callback_route_api.router)

    app.dependency_overrides[PayInCommandUsecase] = deps.get_command_usecase
    app.dependency_overrides[PayInUnitOfWork] = deps.get_uow
    app.dependency_overrides[PayInQueryService] = deps.get_pay_in_query_service
    app.dependency_overrides[PayInCommandService] = deps.get_pay_in_command_service
    app.dependency_overrides[PayInEvent] = deps.get_pay_in_event
    app.dependency_overrides[PayInPaRouteService] = deps.get_pay_in_pa_route_service

    print(">>> [PayIn] 模組註冊完成。")