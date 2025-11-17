from fastapi import APIRouter, Depends, Request

from app.pay_in.schemas.dto.callback_dto import CallbackDto
from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.usecases.command.pay_in_usecase import PayInCommandUsecase
from app.pay_in.infra.di import dependencies as deps


router = APIRouter(
    prefix="/payin/callback",
    tags=["payin/callback"],
)

@router.post(
    "/mpurse",
    summary="mpurse",
    response_model=dict | None,
)
async def handle_mpurse_callback(
    req: Request,
    usecase: PayInCommandUsecase = Depends(deps.get_command_usecase),
):
    # 1. 讀取內容轉換成raw_body
    body_bytes = await req.body()
    raw_body = body_bytes.decode("utf-8", errors="ignore")

    # 2. get header
    headers: dict[str, str] = {}
    for key, value in req.headers.items():
        headers[key] = value
    # 3. make dto
    dto = CallbackDto(
        raw_body=raw_body,
        header=headers,
        channel_enum=ChannelEnum.MPURSE,
    )
    # 4. call usecase
    await usecase.handle_pa_callback(dto)
    return {"status": "ok", "message": "Request processed"}