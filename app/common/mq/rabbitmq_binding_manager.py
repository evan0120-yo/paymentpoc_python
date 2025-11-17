import aio_pika
import logging
from app.common.enums.rabbit_enum import RabbitEnum

logger = logging.getLogger(__name__)


class RabbitMQBindingManager:
    """
    RabbitMQ Binding Manager
    
    開機自動註冊所有的 Exchange、Queue 和 Binding
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 5672,
        username: str = "guest",
        password: str = "guest"
    ):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.connection = None
        self.channel = None
    
    async def connect(self):
        """連線到 RabbitMQ"""
        self.connection = await aio_pika.connect_robust(
            f"amqp://{self.username}:{self.password}@{self.host}:{self.port}/"
        )
        self.channel = await self.connection.channel()
        logger.info(f"Connected to RabbitMQ: {self.host}:{self.port}")
    
    async def setup_bindings(self):
        """
        設定所有的 Binding
        
        根據 RabbitEnum.get_all_bindings() 自動建立：
        1. Exchange（Topic）
        2. Queue
        3. Binding
        """
        logger.info("Setting up RabbitMQ bindings...")
        
        bindings = RabbitEnum.get_all_bindings()
        
        for binding in bindings:
            topic = binding["topic"]
            subscription = binding["subscription"]
            routing_key = binding["routing_key"]
            
            # 1. 宣告 Exchange（Topic）
            exchange = await self.channel.declare_exchange(
                topic,
                aio_pika.ExchangeType.TOPIC,
                durable=True
            )
            logger.info(f"✅ Exchange: {topic}")
            
            # 2. 宣告 Queue
            queue = await self.channel.declare_queue(
                subscription,
                durable=True
            )
            logger.info(f"✅ Queue: {subscription}")
            
            # 3. 綁定 Queue 到 Exchange
            await queue.bind(
                exchange=exchange,
                routing_key=routing_key
            )
            logger.info(f"✅ Binding: {topic} -> {subscription} (routing_key={routing_key})")
        
        logger.info("RabbitMQ bindings setup completed!")
    
    async def close(self):
        """關閉連線"""
        if self.connection:
            await self.connection.close()


async def setup_rabbitmq():
    """開機時執行，設定 RabbitMQ Bindings"""
    manager = RabbitMQBindingManager()
    await manager.connect()
    await manager.setup_bindings()
    await manager.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(setup_rabbitmq())