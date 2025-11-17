import asyncio
import logging
from datetime import datetime, UTC
from app.common.database import AsyncSessionFactory
from app.common.repositories.outbox_repository import OutboxRepository
from app.common.models.outbox_message import OutboxMessage, OutboxStatusEnum
from app.common.mq.rabbitmq_client import RabbitMQClient
from app.common.enums.rabbit_enum import RabbitEnum

logger = logging.getLogger(__name__)


class OutboxPublisher:
    """Outbox Publisher（定期掃描 Outbox，發送到 RabbitMQ）"""
    
    def __init__(self):
        self.session_factory = AsyncSessionFactory
        self.mq_clients = {}
        self.topic_to_routing_key = {}
        self.running = False
    
    async def start(self):
        """啟動 Worker"""
        self.running = True
        logger.info("OutboxPublisher started (Advisory Lock mode)")
        
        await self._init_mq_clients()
        
        while self.running:
            try:
                await self.publish_pending_messages()
            except Exception as e:
                logger.error(f"OutboxPublisher error: {e}", exc_info=True)
            
            await asyncio.sleep(5)
    
    async def stop(self):
        """停止 Worker"""
        self.running = False
        for client in self.mq_clients.values():
            await client.close()
        logger.info("OutboxPublisher stopped")
    
    async def _init_mq_clients(self):
        """初始化 RabbitMQ Clients"""
        bindings = RabbitEnum.get_all_bindings()
        
        for binding in bindings:
            topic = binding["topic"]
            routing_key = binding["routing_key"]
            
            if topic not in self.mq_clients:
                client = RabbitMQClient(exchange_name=topic)
                await client.connect()
                self.mq_clients[topic] = client
                self.topic_to_routing_key[topic] = routing_key
                logger.info(f"✅ MQ Client: {topic}")
    
    async def publish_pending_messages(self):
        """發送待發送的訊息"""
        async with self.session_factory() as session:
            outbox_repo = OutboxRepository(session, OutboxMessage)
            messages = await outbox_repo.find_pending_with_lock(limit=100)
            
            if not messages:
                return
            
            logger.info(f"Found {len(messages)} pending messages")
            
            for msg in messages:
                try:
                    topic = msg.event_type
                    mq_client = self.mq_clients.get(topic)
                    routing_key = self.topic_to_routing_key.get(topic)
                    
                    if not mq_client or not routing_key:
                        raise ValueError(f"Config not found for: {topic}")
                    
                    await mq_client.publish(routing_key=routing_key, message=msg.payload)
                    
                    msg.status = OutboxStatusEnum.SENT.value
                    msg.sent_time = datetime.now(UTC) 
                    await outbox_repo.update(msg)
                    
                    logger.info(f"✅ Sent: {msg.id} ({topic})")
                
                except Exception as e:
                    msg.retry_count += 1
                    msg.error_message = str(e)[:500]
                    
                    if msg.retry_count >= 3:
                        msg.status = OutboxStatusEnum.FAILED.value
                    
                    await outbox_repo.update(msg)
                    logger.error(f"❌ Failed: {msg.id} - {e}")
            
            await session.commit()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    publisher = OutboxPublisher()
    try:
        asyncio.run(publisher.start())
    except KeyboardInterrupt:
        asyncio.run(publisher.stop())