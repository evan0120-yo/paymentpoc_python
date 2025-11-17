from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.biller.listeners.biller_recharge_success_listener import BillerRechargeSuccessListener
from app.common.database import init_db, get_db_session, async_engine
from sqlalchemy.ext.asyncio import AsyncSession

from app.pay_core.infra.di.pay_core_di import include_pay_core_module
from app.pay_core.listeners.pay_core_callback_listener import PayCoreCallbackListener
from app.pay_in.infra.di.pay_in_di import include_pay_in_module
from app.common.mq.rabbitmq_binding_manager import setup_rabbitmq

# ✅ 匯入所有 Listeners
from app.pay_core.listeners.pay_core_init_listener import PayCoreInitListener
# 未來如果有更多 Listener,在這裡 import
# from app.pay_core.listeners.other_listener import OtherListener

import logging
import asyncio

from app.pay_ledger.listeners.pay_ledger_recharge_success_listener import PayLedgerRechargeSuccessListener

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI Lifespan
    
    啟動時：
    1. 初始化 DB（reset schema）
    2. 建立 RabbitMQ Bindings
    3. ✅ 啟動所有 Listeners (新加的!)
    
    關閉時：
    1. ⛔ 停止所有 Listeners (新加的!)
    2. 關閉 DB 連線
    """
    # === 👍 Startup（伺服器開始前執行一次）===
    
    # 1. 初始化 DB（reset schema）
    await init_db(reset_schema=True)
    
    # 2. 建立 RabbitMQ Bindings
    try:
        await setup_rabbitmq()
        logger.info("✅ RabbitMQ bindings setup completed")
    except Exception as e:
        logger.error(f"❌ Failed to setup RabbitMQ: {e}")
        # 可以選擇是否要終止啟動7
        # raise
    
    # ✅ 3. 啟動所有 Listeners
    listeners = []
    listener_tasks = []
    
    try:
        logger.info("=" * 60)
        logger.info("🚀 Starting RabbitMQ Listeners...")
        logger.info("=" * 60)
        
        # === 在這裡註冊所有 Listener ===
        # 未來有新的 Listener,就在這裡加一行!
        pay_core_listener = PayCoreInitListener()
        listeners.append(pay_core_listener)
        pay_core_callback_listener = PayCoreCallbackListener()
        listeners.append(pay_core_callback_listener)
        biller_recharge_success_listener = BillerRechargeSuccessListener()
        listeners.append(biller_recharge_success_listener)
        payLedger_recharge_success_listener = PayLedgerRechargeSuccessListener()
        listeners.append(payLedger_recharge_success_listener)
        
        # 如果有更多 Listener,繼續加:
        # other_listener = OtherListener()
        # listeners.append(other_listener)
        
        # 啟動所有 Listener (在背景執行,不阻塞 FastAPI)
        for listener in listeners:
            task = asyncio.create_task(listener.start())
            listener_tasks.append(task)
            logger.info(f"✅ Started Listener: {listener.__class__.__name__}")
        
        logger.info("=" * 60)
        logger.info(f"✅ Total {len(listeners)} Listener(s) started")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"❌ Failed to start listeners: {e}", exc_info=True)
    
    try:
        yield
    finally:
        # === 👍 Shutdown（伺服器關閉時執行一次）===
        
        # ⛔ 停止所有 Listener
        logger.info("⛔ Stopping RabbitMQ Listeners...")
        for task in listener_tasks:
            task.cancel()
        
        # 等待所有 task 真正結束
        if listener_tasks:
            await asyncio.gather(*listener_tasks, return_exceptions=True)
        
        logger.info("✅ All listeners stopped")
        
        # 關閉資料庫
        await async_engine.dispose()
        logger.info("✅ Database connection closed")


# 建立 FastAPI 應用程式實例
app = FastAPI(title="Payment System POC", lifespan=lifespan, root_path="/citrus")

# 註冊共用依賴
app.dependency_overrides[AsyncSession] = get_db_session

# 注入 module 依賴
include_pay_core_module(app)
include_pay_in_module(app)


# @app.get("/")
# def read_root():
#     """ 根目錄 API """
#     return {"hello": "world", "system": "Payment POC", "database_driver": "psycopg"}