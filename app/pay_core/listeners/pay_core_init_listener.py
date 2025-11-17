from decimal import Decimal
import aio_pika
import json
import logging

from app.pay_core.infra.di.dependencies import get_command_usecase_for_listener
from app.pay_core.schemas.req.pay_core_init_req import PayCoreInitReq


logger = logging.getLogger(__name__)


class PayCoreInitListener:
    """PayCore Init Listener（監聽 PayIn 的初始化事件）"""
    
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
    
    async def start(self):
        """啟動 Listener"""
        logger.info("PayCoreInitListener starting...")
        
        self.connection = await aio_pika.connect_robust(
            f"amqp://{self.username}:{self.password}@{self.host}:{self.port}/"
        )
        self.channel = await self.connection.channel()
        await self.channel.set_qos(prefetch_count=1)
        
        queue_name = "paycore-init-subscription"
        queue = await self.channel.get_queue(queue_name)

        await queue.consume(self.on_message)
        
        logger.info(f"✅ PayCoreInitListener started, listening on: {queue_name}")
    
    async def on_message(self, message: aio_pika.abc.AbstractIncomingMessage):
        """處理訊息"""
        async with message.process():
            try:
                payload = json.loads(message.body.decode())
                logger.info(f"📨 Received: {payload}")
                
                user_id = payload.get("user_id")
                order_id = payload.get("order_id")
                recharge_id = payload.get("recharge_id")
                ref_id = payload.get("ref_id")
                actual_payment_amount = payload.get("payment_amount")
                recharge_info = payload.get("recharge_info")
                print(f"✅ Processing: order_id={order_id}, amount={actual_payment_amount}")
                # TODO: 呼叫 PayCore UseCase 建立 Order
                logger.info(f"✅ Processing: order_id={order_id}, amount={actual_payment_amount}")
                req = PayCoreInitReq(
                    order_id=order_id,
                    recharge_id=recharge_id,
                    user_id=user_id,
                    ref_id=ref_id,
                    actual_payment_amount=Decimal(actual_payment_amount),  # 轉成 Decimal
                    recharge_info=recharge_info
                )
                # ✅ 使用 DI function 取得 UseCase (超乾淨!)
                async for usecase in get_command_usecase_for_listener():
                    await usecase.create_payment_order_init(req)
                
                logger.info("=" * 60)
                logger.info("✅ Order created successfully!")
                logger.info("=" * 60)
                
            except Exception as e:
                logger.error(f"❌ Error: {e}", exc_info=True)
                raise


if __name__ == "__main__":
    import asyncio
    import logging
    
    logging.basicConfig(level=logging.INFO)
    listener = PayCoreInitListener()
    loop = asyncio.get_event_loop()
    loop.run_until_complete(listener.start())
    loop.run_forever()