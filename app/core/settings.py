
from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os
load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./test.db"
    # SECRET_KEY: str = os.getenv("SECRET_KEY")
    ACCESS_TOKEN:str =os.getenv("token")
    BASE_ID:str = os.getenv("BASE_ID")
    TABLE_ID:str = os.getenv("TABLE_ID")
    WEBHOOK_COLUMN_ID:str = os.getenv("WEBHOOK_COLUMN_ID")
    NOTIFICATION_URL:str = os.getenv("NOTIFICATION_URL")

settings = Settings()  # one instance; can be injected
