import uuid
from sqlalchemy import String, Enum, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import enum
from core.database import CoreModel


class UserStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    PENDING = "PENDING"
    SUSPENDED = "SUSPENDED"
    DELETED = "DELETED"


class User(CoreModel):
    __tablename__ = "users"

    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[UserStatus] = mapped_column(
        Enum(UserStatus), default=UserStatus.PENDING
    )

    default_organization_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    onboarding_step: Mapped[str | None] = mapped_column(String, nullable=True)

    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)
    # TODO: Configure is_staff access levels and UI permissions later
    is_staff: Mapped[bool] = mapped_column(Boolean, default=False)

    preference: Mapped["UserPreference"] = relationship(
        "UserPreference", back_populates="user", uselist=False
    )


class UserPreference(CoreModel):
    __tablename__ = "user_preferences"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True
    )

    theme: Mapped[str] = mapped_column(String, default="system")
    language: Mapped[str] = mapped_column(String, default="en")
    timezone: Mapped[str] = mapped_column(String, default="UTC")
    date_format: Mapped[str] = mapped_column(String, default="YYYY-MM-DD")
    time_format: Mapped[str] = mapped_column(String, default="24h")
    start_week_on: Mapped[str] = mapped_column(String, default="monday")

    user: Mapped["User"] = relationship("User", back_populates="preference")
