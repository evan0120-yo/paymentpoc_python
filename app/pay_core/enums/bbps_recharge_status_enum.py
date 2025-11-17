from enum import StrEnum

class BbpsRechargeStatusEnum(StrEnum):
    INIT = "INIT"
    RECHARGING = "RECHARGING"
    RECHARGED = "RECHARGED"
    RECHARGE_FAILURE = "RECHARGE_FAILURE"

