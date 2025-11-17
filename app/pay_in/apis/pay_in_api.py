from fastapi import APIRouter, Depends

from app.pay_in.schemas.req.initiate_payment_req import InitiatePaymentReq
from app.pay_in.usecases.command.pay_in_usecase import PayInCommandUsecase
from app.pay_in.infra.di import dependencies as deps


router = APIRouter(
    prefix="/payin",
    tags=["payin"],
)

@router.post(
    "/pa",
    summary="pa",
    response_model=dict | None,
)
async def init_payment(
    req: InitiatePaymentReq,
    usecase: PayInCommandUsecase = Depends(deps.get_command_usecase),
):
    await usecase.initiate_pa_payment(req)
    return {"status": "ok", "message": "Request processed"}
