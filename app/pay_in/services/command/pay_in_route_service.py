from app.pay_in.enums.pay_in_action_enum import PayInActionEnum
from app.pay_in.enums.pay_in_attempt_status_enum import PayInAttemptStatusEnum
from app.pay_in.enums.pay_in_direction_enum import PayInDirectionEnum
from app.pay_in.enums.pay_in_status_enum import PayInStatusEnum
from app.pay_in.models.pay_in_attempt import PayInAttempt
from app.pay_in.models.pay_in_log import PayInLog
from app.pay_in.repositories.port.pay_in_attempt_repo import PayInAttemptRepository
from app.pay_in.repositories.port.pay_in_log_repo import PayInLogRepository
from app.pay_in.repositories.port.pay_in_record_repo import PayInRecordRepository
from app.pay_in.schemas.dto.save_pa_pay_in_dto import SavePaPayInDto
from datetime import datetime, UTC
from app.pay_in.models.pay_in_record import PayInRecord


class PayInRouteCommandService:
    
    def __init__(
        self
    ):
        pass

    def save_pa_payin_bo(
        self, 
        dto: SavePaPayInDto,
        pay_in_record_repo: PayInRecordRepository,
        pay_in_attempt_repo: PayInAttemptRepository,
        pay_in_log_repo: PayInLogRepository
    ) -> PayInRecord:
        pay_in_record_repo = pay_in_record_repo
        pay_in_attempt_repo = pay_in_attempt_repo
        pay_in_log_repo = pay_in_log_repo
        pa_payment_dto = dto.pa_payment_dto
        pay_in_record = dto.pay_in_record

        
        # 判斷 Attempt 狀態
        if pa_payment_dto.is_success:
            pay_in_attempt_status = PayInAttemptStatusEnum.INITIATE_PAYMENT_SUCCESS
            pay_in_action = PayInActionEnum.INITIATE_PAYMENT_SUCCESS
        else:
            pay_in_attempt_status = PayInAttemptStatusEnum.INITIATE_PAYMENT_FAIL
            pay_in_action = PayInActionEnum.INITIATE_PAYMENT_FAIL
        
        now = datetime.now(UTC)
        
        # === 1. 儲存 PayinRecord（主記錄）===
        if pay_in_record is None:
            # 第一次：建立新的 PayinRecord
            pay_in_record = PayInRecord(
                order_id=dto.order_id,
                ref_id=dto.ref_id,
                final_channel_name=pa_payment_dto.channel_name,
                final_channel_txn_id=pa_payment_dto.channel_txn_id,
                payment_amount=pa_payment_dto.payment_amount,
                currency=pa_payment_dto.currency,
                pay_in_status=PayInStatusEnum.CONFIRMING,
            )
            pay_in_record = pay_in_record_repo.save(pay_in_record)
        else:
            # 第二次以上：更新 PayinRecord
            pay_in_record.final_channel_name = pa_payment_dto.channel_name
            pay_in_record.final_channel_txn_id = pa_payment_dto.channel_txn_id
            pay_in_record.update_time = now
            # ⚠️ 注意：這裡不 update，SQLAlchemy 會自動追蹤
        
        # === 2. 儲存 PayinAttempt（嘗試記錄）===
        pay_in_attempt = PayInAttempt(
            pay_in_record_id=pay_in_record.pay_in_record_id,
            order_id=dto.order_id,
            ref_id=dto.ref_id,
            channel_name=pa_payment_dto.channel_name,
            channel_tx_id=pa_payment_dto.channel_txn_id,
            pay_in_attempt_status=pay_in_attempt_status,
            payment_amount=pa_payment_dto.payment_amount,
            currency=pa_payment_dto.currency,
        )
        pay_in_attempt = pay_in_attempt_repo.save(pay_in_attempt)
        
        # === 3. 儲存 PayinLog（Request）===
        pay_in_log_req = PayInLog(
            pay_in_attempt_id=pay_in_attempt.pay_in_attempt_id,
            pay_in_record_id=pay_in_record.pay_in_record_id,
            order_id=dto.order_id,
            ref_id=dto.ref_id,
            pay_in_action=pay_in_action,
            pay_in_direction=PayInDirectionEnum.REQ,
            pay_load=pa_payment_dto.payload_req,
            header=pa_payment_dto.header_req,
        )
        pay_in_log_repo.save(pay_in_log_req)
        
        # === 4. 儲存 PayinLog（Response）===
        pay_in_log_resp = PayInLog(
            pay_in_attempt_id=pay_in_attempt.pay_in_attempt_id,
            pay_in_record_id=pay_in_record.pay_in_record_id,
            order_id=dto.order_id,
            ref_id=dto.ref_id,
            pay_in_action=pay_in_action,
            pay_in_direction=PayInDirectionEnum.RESP,
            pay_load=pa_payment_dto.payload_resp,
            header=pa_payment_dto.header_resp,
        )
        pay_in_log_repo.save(pay_in_log_resp)
        
        return pay_in_record