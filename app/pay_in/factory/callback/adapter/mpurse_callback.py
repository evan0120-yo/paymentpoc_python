from datetime import datetime, UTC
import json
from typing import Optional
from app.pay_in.factory.callback.pay_in_callback_factory import IPayInCallbackFactory
from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.schemas.dto.callback_dto import CallbackDto
from app.pay_in.schemas.dto.callback_pa_dto import CallbackPaDto
from app.pay_in.schemas.dto.sync_order_dto import SyncOrderDto


class MpurseCallbackAdapter(IPayInCallbackFactory):
    
    @property
    def channel(self) -> ChannelEnum:
        return ChannelEnum.MPURSE
    
    async def handle_pa_callback(
        self, 
        callback_dto: CallbackDto
    ) -> CallbackPaDto:
        
        # 1) 嘗試從 raw_body 解析 refId（若不是合法 JSON 或沒有欄位就給空字串）
        ref_id: str = ""

        raw = callback_dto.raw_body
        if raw:
            try:
                obj = json.loads(raw)
                # 只處理物件型態；其餘忽略
                if isinstance(obj, dict):
                    val: Optional[str] = obj.get("refId")
                    if isinstance(val, str):
                        ref_id = val
            except Exception:
                # raw 不是合法 JSON，忽略即可
                pass

        # 2) 回傳統一格式的 CallbackPaDto（照你的欄位命名）
        return CallbackPaDto(
            is_success=True,
            ref_id=ref_id,
            callback_channel=ChannelEnum.MPURSE,
            raw_body=callback_dto.raw_body,
            header=callback_dto.header,
        )
    
    async def sync_order_status(
        self,
        sync_order_dto : SyncOrderDto
    ) -> CallbackPaDto:
        # 1) 準備示範用的 headers
        headers: dict[str, str] = {}
        headers["Content-Type"] = "application/json"
        headers["X-Request-Id"] = f"trace-{sync_order_dto.ref_id}"
        headers["X-Mpurse-Signature"] = "sha256=dummy-signature"

        # 2) 準備示範用的 body（當作對方回應），只要能表達 ref_id 成功即可
        now = datetime.now(UTC)
        body_obj = {
            "transaction_id": sync_order_dto.ref_id,
            "status_code": "200",
            "status_message": "Transaction Successful",
            "amount": 199.00,
            "completed_at": now.isoformat(),
        }
        raw_body = json.dumps(body_obj, ensure_ascii=False, indent=2)

        # 3) 包成 CallbackPaDto 回傳
        return CallbackPaDto(
            is_success=True,
            ref_id=sync_order_dto.ref_id,
            callback_channel=ChannelEnum.MPURSE,
            raw_body=raw_body,
            header=headers,
        )