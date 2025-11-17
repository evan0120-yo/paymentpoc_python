from enum import StrEnum

class OutboxStatusEnum(StrEnum):
    PENDING = "PENDING"
    SENT = "SENT"
    FAILED = "FAILED"