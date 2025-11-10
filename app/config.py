from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    bot_token: str
    database_url: str
    admin_ids: str
    webhook_url: str = ""
    webhook_secret: str = ""
    redis_url: str = ""

    @property
    def admin_ids_list(self) -> List[int]:
        return [int(admin_id.strip()) for admin_id in self.admin_ids.split(",") if admin_id.strip()]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

