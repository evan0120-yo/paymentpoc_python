from enum import StrEnum

class BbpsPaymentStatusEnum(StrEnum):
    INIT = "INIT"
    CANCEL = "CANCEL"
    PAYING = "PAYING"	
    PAID = "PAID"					
    PAYMENT_FAILURE = "PAYMENT_FAILURE"