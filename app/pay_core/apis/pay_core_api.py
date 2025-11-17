from fastapi import APIRouter, Depends

from app.pay_core.schemas.req.pay_core_init_req import PayCoreInitReq
from app.pay_core.schemas.req.pay_core_recharge_success_req import PayCoreRechargeSuccessReq
from app.pay_core.usecase.command.pay_core_usecase import PayCoreCommandUsecase
from app.pay_core.infra.di import dependencies as deps


router = APIRouter(
    prefix="/parcore",
    tags=["parcore"],
)
@router.post(
    "/test",
    summary="test"
)
async def test(
    req:PayCoreInitReq,
    usecase: PayCoreCommandUsecase = Depends(deps.get_command_usecase),
):
    await usecase.create_payment_order_init(req)
    return {"status": "ok", "message": "Request processed"}

@router.post(
    "/test2",
    summary="test2"
)
async def test2(
    req:PayCoreRechargeSuccessReq,
    usecase: PayCoreCommandUsecase = Depends(deps.get_command_usecase),
):
    await usecase.handle_recharge_success(req)
    return {"status": "ok", "message": "Request processed"}