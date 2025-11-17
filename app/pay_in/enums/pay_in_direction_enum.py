from enum import StrEnum

class PayInDirectionEnum(StrEnum):
    REQ = "REQ",
    RESP = "RESP",
    CALLBACK = "CALLBACK",