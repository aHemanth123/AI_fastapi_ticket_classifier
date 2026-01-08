 
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    llama_api_url: str
    llama_model: str
    ai_api_timeout: int = 10
 
    test_database_url: str | None = None

    class Config:
        env_file = ".env"


settings = Settings()
