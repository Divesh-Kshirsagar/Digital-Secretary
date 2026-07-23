import uuid
import enum
from datetime import datetime
from sqlalchemy import String, Text, Enum, ForeignKey, Boolean, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from core.database import CoreModel


class SubscriptionStatus(str, enum.Enum):
    TRIALING = "TRIALING"
    ACTIVE = "ACTIVE"
    PAST_DUE = "PAST_DUE"
    CANCELED = "CANCELED"
    INCOMPLETE = "INCOMPLETE"


class UpgradeRequestStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class Plan(CoreModel):
    __tablename__ = "billing_plans"

    name: Mapped[str] = mapped_column(String, nullable=False)
    slug: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    price_monthly: Mapped[int] = mapped_column(Integer, default=0)  # stored in cents
    price_yearly: Mapped[int] = mapped_column(Integer, default=0)
    currency: Mapped[str] = mapped_column(String, default="USD")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    subscriptions: Mapped[list["Subscription"]] = relationship(
        "Subscription", back_populates="plan"
    )
    plan_features: Mapped[list["PlanFeature"]] = relationship(
        "PlanFeature", back_populates="plan"
    )


class Customer(CoreModel):
    __tablename__ = "billing_customers"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True
    )
    organization_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    email: Mapped[str] = mapped_column(String, nullable=False)

    user: Mapped["User"] = relationship("User")
    subscriptions: Mapped[list["Subscription"]] = relationship(
        "Subscription", back_populates="customer"
    )
    upgrade_requests: Mapped[list["UpgradeRequest"]] = relationship(
        "UpgradeRequest", back_populates="customer"
    )


class Subscription(CoreModel):
    __tablename__ = "billing_subscriptions"

    customer_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("billing_customers.id", ondelete="CASCADE")
    )
    plan_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("billing_plans.id", ondelete="RESTRICT")
    )

    status: Mapped[SubscriptionStatus] = mapped_column(
        Enum(SubscriptionStatus), default=SubscriptionStatus.INCOMPLETE
    )

    trial_start: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    trial_end: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    current_period_start: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    current_period_end: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    customer: Mapped["Customer"] = relationship(
        "Customer", back_populates="subscriptions"
    )
    plan: Mapped["Plan"] = relationship("Plan", back_populates="subscriptions")


class Feature(CoreModel):
    __tablename__ = "billing_features"

    name: Mapped[str] = mapped_column(String, nullable=False)
    slug: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)

    plan_features: Mapped[list["PlanFeature"]] = relationship(
        "PlanFeature", back_populates="feature"
    )


class PlanFeature(CoreModel):
    __tablename__ = "billing_plan_features"

    plan_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("billing_plans.id", ondelete="CASCADE")
    )
    feature_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("billing_features.id", ondelete="CASCADE")
    )

    limit: Mapped[int] = mapped_column(Integer, default=-1)  # -1 implies unlimited
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)

    plan: Mapped["Plan"] = relationship("Plan", back_populates="plan_features")
    feature: Mapped["Feature"] = relationship("Feature", back_populates="plan_features")


class UpgradeRequest(CoreModel):
    __tablename__ = "billing_upgrade_requests"

    customer_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("billing_customers.id", ondelete="CASCADE")
    )
    requested_plan_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("billing_plans.id", ondelete="CASCADE")
    )

    status: Mapped[UpgradeRequestStatus] = mapped_column(
        Enum(UpgradeRequestStatus), default=UpgradeRequestStatus.PENDING, index=True
    )
    user_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    admin_note: Mapped[str | None] = mapped_column(Text, nullable=True)

    customer: Mapped["Customer"] = relationship(
        "Customer", back_populates="upgrade_requests"
    )
    requested_plan: Mapped["Plan"] = relationship("Plan")
