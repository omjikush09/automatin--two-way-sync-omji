from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class AirtableWebhook(Base):
    __tablename__ = "airtable_webhook"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )
    webhook_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    mac_secret_base64: Mapped[str] = mapped_column(String, nullable=True)
    cursor: Mapped[int] = mapped_column(Integer, default=1)
