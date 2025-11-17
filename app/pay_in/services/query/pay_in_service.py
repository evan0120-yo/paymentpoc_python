from typing import Optional
from app.pay_in.enums.pay_in_attempt_status_enum import PayInAttemptStatusEnum
from app.pay_in.enums.pay_in_status_enum import PayInStatusEnum
from app.pay_in.repositories.port.pay_in_record_repo import PayInRecordRepository
from app.pay_in.repositories.port.pay_in_attempt_repo import PayInAttemptRepository
from app.pay_in.repositories.port.pay_in_log_repo import PayInLogRepository
from app.pay_in.schemas.bo.pay_in_bo import PayInBo
from app.pay_in.schemas.dto.sync_order_dto import SyncOrderDto


class PayInQueryService:
    def __init__(
        self,
        pay_in_record_repo: PayInRecordRepository,
        pay_in_attempt_repo: PayInAttemptRepository,
        pay_in_log_repo: PayInLogRepository,
    ) -> None:
        self.pay_in_record_repo = pay_in_record_repo
        self.pay_in_attempt_repo = pay_in_attempt_repo
        self.pay_in_log_repo = pay_in_log_repo

    async def query_pay_in_bo(
        self,
        ref_id:str
    ) -> Optional[PayInBo]:
        # 1. find pay_in_record
        pay_in_record = await self.pay_in_record_repo.find_by_ref_id_status_async(ref_id, PayInStatusEnum.INIT)
        if pay_in_record is None:
            return None
        # 2. find pay_in_attempt
        pay_in_attempt = await self.pay_in_attempt_repo.find_by_ref_id_and_status_async(ref_id, PayInAttemptStatusEnum.INITIATE_PAYMENT_SUCCESS)
        return PayInBo(pay_in_record=pay_in_record, pay_in_attempt=pay_in_attempt)
    
    async def query_sync_order(
        self,
        sync_order_dto:SyncOrderDto
    ) -> Optional[PayInBo]:
        pay_in_bo = sync_order_dto.pay_in_bo
        # 1. find pay_in_bo
        if pay_in_bo is None:
            if sync_order_dto.ref_id  is None:
                raise Exception('ref_id is required')
            pay_in_bo = await self.query_pay_in_bo(sync_order_dto.ref_id)
        # 2. guard status
        if pay_in_bo.pay_in_record is None or pay_in_bo.pay_in_record.pay_in_status != PayInStatusEnum.CONFIRMING:
            raise Exception('pay_in_record status is not CONFIRMING')
        if pay_in_bo.pay_in_attempt is None or pay_in_bo.pay_in_attempt.pay_in_attempt_status != PayInAttemptStatusEnum.CONFIRMING:
            raise Exception('pay_in_attempt status is not CONFIRMING')
        return pay_in_bo