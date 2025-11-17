

from typing import Dict, Iterable, List
from app.pay_in.factory.channel_enum import ChannelEnum
from app.pay_in.factory.recharge.pay_in_recharge_factory import IPayInRechargeFactory


class PayInRechargeMap:

    def __init__(self, factories_in_order: Iterable[IPayInRechargeFactory]):
        # 用 channel 當 key，確保唯一
        self._by_enum: Dict[ChannelEnum, IPayInRechargeFactory] = {}
        self._all: List[IPayInRechargeFactory] = []
        for f in factories_in_order:
            self._by_enum[f.channel] = f
        # 去重後的穩定清單（保持傳入順序當作「註冊順序」）
        self._all = [self._by_enum[name] for name in self._by_enum]
    
    # --- Map 能力：點名取單一工廠 ---
    def get(self, key: ChannelEnum | str) -> IPayInRechargeFactory | None:
        if isinstance(key, str):
            try:
                key = ChannelEnum[key.upper()]
            except Exception:
                return None
        return self._by_enum.get(key)
    


    # --- List 能力：策略 1：預設排序 ---
    def get_default_channel_list(self) -> List[IPayInRechargeFactory]:
        preferred_order = [ChannelEnum.BILLDESK, ChannelEnum.MPURSE]

        seen: set[ChannelEnum] = set()
        result: List[IPayInRechargeFactory] = []

        for ch in preferred_order:
            f = self._by_enum.get(ch)
            if f and ch not in seen:
                result.append(f)
                seen.add(ch)

        for f in self._all:
            if f.channel not in seen:
                result.append(f)

        return result