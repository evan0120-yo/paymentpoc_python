from enum import StrEnum

class PayInStatusEnum(StrEnum):
    INIT = "INIT",
    PENDING = "PENDING",
    CONFIRMING = "CONFIRMING",
    SUCCESS = "SUCCESS",
    FAILED = "FAILED",