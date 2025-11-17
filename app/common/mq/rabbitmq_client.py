import aio_pika
import json
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class RabbitMQClient:
    """
    RabbitMQ Client
    
    封裝 RabbitMQ 的操作
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 5672,
        username: str = "guest",
        password: str = "guest",
        exchange_name: str = "payment_events"
    ):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.exchange_name = exchange_name
        self.connection: Optional[aio_pika.abc.AbstractRobustConnection] = None
        self.channel: Optional[aio_pika.abc.AbstractChannel] = None
        self.exchange: Optional[aio_pika.abc.AbstractExchange] = None
    
    async def connect(self):
        """連線到 RabbitMQ"""
        self.connection = await aio_pika.connect_robust(
            f"amqp://{self.username}:{self.password}@{self.host}:{self.port}/"
        )
        
        self.channel = await self.connection.channel()
        
        self.exchange = await self.channel.declare_exchange(
            self.exchange_name,
            aio_pika.ExchangeType.TOPIC,
            durable=True
        )
        
        logger.info(f"Connected to RabbitMQ: {self.host}:{self.port}, exchange: {self.exchange_name}")
    
    async def publish(
        self,
        routing_key: str,
        message: Dict[str, Any]
    ):
        """
        發送訊息
        
        Args:
            routing_key: Routing Key（例如 "payin.init"）
            message: 訊息內容（Dict，會被序列化成 JSON）
        """
        if self.exchange is None:
            await self.connect()
        
        body = json.dumps(message).encode()
        
        msg = aio_pika.Message(
            body=body,
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT
        )
        
        await self.exchange.publish(msg, routing_key=routing_key)
        
        logger.info(f"Published message: routing_key={routing_key}")
    
    async def close(self):
        """關閉連線"""
        if self.connection:
            await self.connection.close()
            logger.info("RabbitMQ connection closed")