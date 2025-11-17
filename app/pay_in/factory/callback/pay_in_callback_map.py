from typing import Dict, Iterable, List
from app.pay_in.factory.callback.pay_in_callback_factory import IPayInCallbackFactory
from app.pay_in.factory.channel_enum import ChannelEnum

class PayInCallbackMap:

    def __init__(self, factories_in_order: Iterable[IPayInCallbackFactory]):
        # 用 channel 當 key，確保唯一
        self._by_enum: Dict[ChannelEnum, IPayInCallbackFactory] = {}
        self._all: List[IPayInCallbackFactory] = []
        for f in factories_in_order:
            self._by_enum[f.channel] = f
        # 去重後的穩定清單（保持傳入順序當作「註冊順序」）
        self._all = [self._by_enum[name] for name in self._by_enum]
            
    # --- Map 能力：點名取單一工廠 ---
    def get(self, key: ChannelEnum | str) -> IPayInCallbackFactory | None:
        if isinstance(key, str):
            try:
                key = ChannelEnum[key.upper()]
            except Exception:
                return None
        return self._by_enum.get(key)