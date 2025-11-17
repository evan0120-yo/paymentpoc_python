import asyncio
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.common.mq.rabbitmq_binding_manager import setup_rabbitmq

if __name__ == "__main__":
    asyncio.run(setup_rabbitmq())