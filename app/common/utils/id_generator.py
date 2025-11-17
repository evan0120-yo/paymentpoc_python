from uuid_utils import uuid7

class IdGenerator:
    def generate_id() -> str:
        return str(uuid7())