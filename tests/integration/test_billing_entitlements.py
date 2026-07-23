import pytest
import uuid
from fastapi import HTTPException
from unittest.mock import AsyncMock

from features.billing.service import EntitlementService
from features.billing.dependencies import RequireFeature
from features.billing.models import (
    SubscriptionStatus,
    Plan,
    Customer,
    Subscription,
    Feature,
    PlanFeature,
)
from features.users.models import User


@pytest.fixture
def mock_repository():
    return AsyncMock()


@pytest.fixture
def entitlement_service(mock_repository):
    return EntitlementService(mock_repository)


@pytest.mark.asyncio
async def test_free_user_has_no_entitlements(entitlement_service, mock_repository):
    # Setup: User has no customer record
    mock_repository.get_customer_by_user_id.return_value = None

    entitlements = await entitlement_service.get_user_entitlements(uuid.uuid4())

    assert entitlements["plan_slug"] is None
    assert entitlements["status"] is None
    assert len(entitlements["features"]) == 0
    assert len(entitlements["limits"]) == 0


@pytest.mark.asyncio
async def test_canceled_subscription_has_no_features(
    entitlement_service, mock_repository
):
    user_id = uuid.uuid4()
    mock_customer = Customer(id=uuid.uuid4(), user_id=user_id, email="test@test.com")
    mock_plan = Plan(id=uuid.uuid4(), slug="pro")
    mock_sub = Subscription(
        id=uuid.uuid4(), status=SubscriptionStatus.CANCELED, plan=mock_plan
    )

    mock_repository.get_customer_by_user_id.return_value = mock_customer
    mock_repository.get_active_subscription_for_customer.return_value = mock_sub

    entitlements = await entitlement_service.get_user_entitlements(user_id)

    assert entitlements["plan_slug"] == "pro"
    assert entitlements["status"] == SubscriptionStatus.CANCELED
    assert len(entitlements["features"]) == 0


@pytest.mark.asyncio
async def test_active_subscription_grants_features(
    entitlement_service, mock_repository
):
    user_id = uuid.uuid4()
    mock_customer = Customer(id=uuid.uuid4(), user_id=user_id, email="test@test.com")

    feature_1 = Feature(id=uuid.uuid4(), slug="ai-assist")
    feature_2 = Feature(id=uuid.uuid4(), slug="unlimited-projects")

    pf1 = PlanFeature(feature=feature_1, enabled=True, limit=100)
    pf2 = PlanFeature(feature=feature_2, enabled=False, limit=-1)

    mock_plan = Plan(id=uuid.uuid4(), slug="pro", plan_features=[pf1, pf2])
    mock_sub = Subscription(
        id=uuid.uuid4(), status=SubscriptionStatus.ACTIVE, plan=mock_plan
    )

    mock_repository.get_customer_by_user_id.return_value = mock_customer
    mock_repository.get_active_subscription_for_customer.return_value = mock_sub

    entitlements = await entitlement_service.get_user_entitlements(user_id)

    # ai-assist is enabled
    assert entitlements["features"]["ai-assist"] is True
    assert entitlements["limits"]["ai-assist"] == 100

    # unlimited-projects is disabled
    assert "unlimited-projects" not in entitlements["features"]


@pytest.mark.asyncio
async def test_require_feature_dependency_success():
    # Mocking the dependency
    require_feature = RequireFeature("pro-tools")

    mock_user = User(id=uuid.uuid4())
    mock_service = AsyncMock()
    mock_service.can_consume.return_value = True

    # Should not raise exception
    result = await require_feature(
        current_user=mock_user, entitlement_service=mock_service
    )
    assert result is True
    mock_service.can_consume.assert_called_once_with(mock_user.id, "pro-tools")


@pytest.mark.asyncio
async def test_require_feature_dependency_forbidden():
    require_feature = RequireFeature("pro-tools")

    mock_user = User(id=uuid.uuid4())
    mock_service = AsyncMock()
    mock_service.can_consume.return_value = False

    with pytest.raises(HTTPException) as excinfo:
        await require_feature(current_user=mock_user, entitlement_service=mock_service)

    assert excinfo.value.status_code == 403
    assert "Subscription upgrade required" in excinfo.value.detail
