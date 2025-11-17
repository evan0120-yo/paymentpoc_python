from enum import Enum
from typing import Dict, List


class RabbitBinding:
    """
    Rabbit Binding 配置（不用 @dataclass）
    
    對應 Java 的配置物件
    """
    
    def __init__(
        self,
        topic: str,
        routing_key: str,
        subscriptions: Dict[str, str]
    ):
        """
        Args:
            topic: Topic 名稱（Exchange）
            routing_key: Routing Key
            subscriptions: {Module: Subscription}
                例如：{"PAYCORE": "paycore-init-subscription"}
        """
        self.topic = topic
        self.routing_key = routing_key
        self.subscriptions = subscriptions
    
    def get_all_subscriptions(self) -> List[tuple]:
        """
        取得所有的 (module, subscription) 配對
        
        Returns:
            [(module, subscription), ...]
        """
        return [(module, sub) for module, sub in self.subscriptions.items()]


class RabbitEnum(Enum):
    """
    Rabbit Enum
    
    定義所有的 Topic、Routing Key 和 Subscription
    
    ✅ 擴充方式：複製一個區塊即可！
    
    範例：
        PAYIN_INIT_EVENT = RabbitBinding(
            topic="payin-init-topic",
            routing_key="payin.init",
            subscriptions={
                "PAYCORE": "paycore-init-subscription"
            }
        )
    """
    
    # === PayIn Events ===
    
    PAYIN_INIT_EVENT = RabbitBinding(
        topic="payin-init-topic",
        routing_key="payin.init",
        subscriptions={
            "PAYCORE": "paycore-init-subscription"
        }
    )
    
    PAYIN_CALLBACK_SUCCESS = RabbitBinding(
        topic="payin-callback-success-topic",
        routing_key="payin.callback.success",
        subscriptions={
            "PAYCORE": "paycore-callback-success-subscription"
        }
    )
    
    # === PayCore Events ===
    
    PAYCORE_RECHARGE_SUCCESS = RabbitBinding(
        topic="paycore-recharge-success-topic",
        routing_key="paycore.recharge.success",
        subscriptions={
            "BILLER": "biller-recharge-success-subscription",
            "PAYLEDGER": "payledger-recharge-success-subscription"
        }
    )
    
    # === 未來擴充區域 ===
    # 複製上面任一區塊，改名稱和內容即可
    
    @classmethod
    def get_all_bindings(cls) -> List[Dict[str, str]]:
        """
        取得所有的 Binding 配置
        
        Returns:
            List[Dict]: [
                {
                    "topic": "payin-init-topic",
                    "routing_key": "payin.init",
                    "module": "PAYCORE",
                    "subscription": "paycore-init-subscription"
                },
                ...
            ]
        """
        bindings = []
        
        for event in cls:
            binding = event.value  # RabbitBinding 物件
            
            for module, subscription in binding.subscriptions.items():
                bindings.append({
                    "topic": binding.topic,
                    "routing_key": binding.routing_key,
                    "module": module,
                    "subscription": subscription
                })
        
        return bindings
    
    @classmethod
    def get_binding_by_topic(cls, topic: str):
        """
        根據 Topic 取得 Binding
        
        Args:
            topic: Topic 名稱
            
        Returns:
            RabbitBinding
        """
        for event in cls:
            if event.value.topic == topic:
                return event.value
        
        raise ValueError(f"Topic not found: {topic}")