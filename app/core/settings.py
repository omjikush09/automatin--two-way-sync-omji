
from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os
load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./test.db"
    # SECRET_KEY: str = os.getenv("SECRET_KEY")
    AIRTABLE_ACCESS_TOKEN:str =os.getenv("AIRTABLE_ACCESS_TOKEN")
    AIRTABLE_BASE_ID:str = os.getenv("AIRTABLE_BASE_ID")
    AIRTABLE_TABLE_ID:str = os.getenv("AIRTABLE_TABLE_ID")
    AIRTABLE_WEBHOOK_COLUMN_ID:str = os.getenv("AIRTABLE_WEBHOOK_COLUMN_ID")
    NOTIFICATION_URL:str = os.getenv("NOTIFICATION_URL")

settings = Settings()  # one instance; can be injected
