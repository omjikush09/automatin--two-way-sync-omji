from typing import Optional
import enum

from sqlalchemy import String, ForeignKey, Integer, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class Status_Enum(enum.Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class Lead(Base):
    __tablename__ = "lead"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )

    airtable_lead_id: Mapped[str] = mapped_column(String, unique=True, index=True)

    tracker: Mapped[Optional["Tracker"]] = relationship(
        back_populates="lead",
        uselist=False,
        cascade="all, delete-orphan"
    )


class Tracker(Base):
    __tablename__ = "tracker"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )

    status: Mapped[Status_Enum] = mapped_column(
        SAEnum(Status_Enum, native_enum=False, length=20),
        default=Status_Enum.TODO,
        nullable=False
    )
    tags: Mapped[str] = mapped_column(String,default="",nullable=True)
    lead_id: Mapped[int] = mapped_column(
        ForeignKey("lead.id"),
        unique=True,   
        nullable=False
    )

    lead: Mapped["Lead"] = relationship(back_populates="tracker")
