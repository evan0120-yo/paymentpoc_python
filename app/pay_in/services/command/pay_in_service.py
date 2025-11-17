from datetime import datetime, UTC
import json
from typing import Dict, Optional
from app.pay_in.enums.pay_in_action_enum import PayInActionEnum
from app.pay_in.enums.pay_in_attempt_status_enum import PayInAttemptStatusEnum
from app.pay_in.enums.pay_in_direction_enum import PayInDirectionEnum
from app.pay_in.enums.pay_in_status_enum import PayInStatusEnum
from app.pay_in.models.pay_in_log import PayInLog
from app.pay_in.repositories.port.pay_in_log_repo import PayInLogRepository
from app.pay_in.schemas.bo.pay_in_bo import PayInBo
from app.pay_in.schemas.dto.callback_pa_dto import CallbackPaDto

class PayInCommandService:
    def __init__(
        self
    ) -> None:
        pass

    def save_pa_callback(
        self,
        pay_log_repo:PayInLogRepository,
        pay_in_bo:PayInBo,
        callback_pa_dto:CallbackPaDto
    ) -> Optional[PayInBo]:
        pay_in_record = pay_in_bo.pay_in_record
        pay_in_attempt = pay_in_bo.pay_in_attempt
        json_header = None
        headers: Optional[Dict[str, str]] = callback_pa_dto.header
        if headers is not None:
            json_header: Optional[str] = json.dumps(headers, ensure_ascii=False)

        pay_log = pay_log_repo.save(
            pay_in_record_id=pay_in_record.pay_in_record_id,
            pay_in_attempt_id=pay_in_attempt.pay_in_attempt_id,
            order_id=pay_in_record.order_id,
            ref_id=pay_in_record.ref_id,
            payin_action=pay_in_attempt.channel_name,
            pay_in_direction=pay_in_attempt.channel_name,
            pay_load=callback_pa_dto.raw_body,
            header=json_header
        )
        return PayInBo(pay_in_record=pay_in_record, pay_in_attempt=pay_in_attempt, pay_in_log=pay_log)
    
    async def update_pa_callback_pre_check(
        self,
        pay_in_bo: PayInBo,
        callback_pa_dto: CallbackPaDto
    ) -> Optional[PayInBo]:
        if pay_in_bo.pay_in_record is None or pay_in_bo.pay_in_attempt is None:
            raise Exception('pay_in_record or pay_in_attempt is None')
        now = datetime.now(UTC)
        # update pay_in_record
        pay_in_bo.pay_in_record.update_time = now
        pay_in_bo.pay_in_record.pay_in_status = PayInStatusEnum.CONFIRMING
        # update attempt
        pay_in_bo.pay_in_attempt.update_time = now
        pay_in_bo.pay_in_attempt.pay_in_attempt_status = PayInAttemptStatusEnum.CONFIRMING
        return PayInBo(pay_in_record=pay_in_bo.pay_in_record, pay_in_attempt=pay_in_bo.pay_in_attempt, pay_in_log=pay_in_bo.pay_in_log)
    async def update_pa_callback(
        self,
        pay_in_bo: PayInBo,
        callback_pa_dto: CallbackPaDto
    ) -> Optional[PayInBo]:
        now = datetime.now(UTC)
        pay_in_status = PayInStatusEnum.SUCCESS
        pay_in_attempt_status = PayInAttemptStatusEnum.SUCCESS
        if not callback_pa_dto.is_success:
            pay_in_status = PayInStatusEnum.FAILED
            pay_in_attempt_status = PayInAttemptStatusEnum.FAILED
        # update pay_in_record
        pay_in_bo.pay_in_record.update_time = now
        pay_in_bo.pay_in_record.pay_in_status = pay_in_status
        # update attempt
        pay_in_bo.pay_in_attempt.update_time = now
        pay_in_bo.pay_in_attempt.pay_in_attempt_status = pay_in_attempt_status
        return PayInBo(pay_in_record=pay_in_bo.pay_in_record, pay_in_attempt=pay_in_bo.pay_in_attempt, pay_in_log=pay_in_bo.pay_in_log)
    
    async def save_pa_callback_log(
        self,
        pay_log_repo:PayInLogRepository,
        pay_in_bo:PayInBo,
        callback_pa_dto: CallbackPaDto
    ) -> PayInBo:
        if pay_in_bo.pay_in_record is None or pay_in_bo.pay_in_attempt is None:
            raise Exception('pay_in_log or pay_in_attempt is None')
        
        pay_in_record = pay_in_bo.pay_in_record
        pay_in_attempt = pay_in_bo.pay_in_attempt


        pay_log = pay_log_repo.save(
            PayInLog(
                pay_in_record_id=pay_in_record.pay_in_record_id,
                pay_in_attempt_id=pay_in_attempt.pay_in_attempt_id,
                order_id=pay_in_record.order_id,
                ref_id=pay_in_record.ref_id,
                pay_in_action=PayInActionEnum.CALLBACK.value,      # 如果欄位是 String 記得 .value
                pay_in_direction=PayInDirectionEnum.RESP.value,    # 同上
                pay_load=callback_pa_dto.raw_body,
                header=json.dumps(callback_pa_dto.header) if callback_pa_dto.header is not None else None,
            )
        )
        return PayInBo(pay_in_record=pay_in_bo.pay_in_record, pay_in_attempt=pay_in_bo.pay_in_attempt, pay_in_log=pay_log)
    
