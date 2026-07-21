import asyncio
import uuid
import httpx
from main import app
from core.database import AsyncSessionLocal
from sqlalchemy import select, update
from features.billing.models import UpgradeRequest, Subscription, UpgradeRequestStatus, Plan

async def run_test():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="https://test") as client:
        # 1. Register a new user
        test_email = f"test_{uuid.uuid4()}@example.com"
        test_password = "TestPassword123!"
        
        print(f"[*] Registering user {test_email}...")
        resp = await client.post("/api/v1/auth/register", json={
            "email": test_email,
            "password": test_password,
            "name": "Test User"
        })
        assert resp.status_code == 200, f"Registration failed: {resp.text}"
        
        # 2. Login
        print("[*] Logging in...")
        resp = await client.post("/api/v1/auth/login", json={
            "email": test_email,
            "password": test_password
        })
        assert resp.status_code == 200, f"Login failed: {resp.text}"
        
        # FastAPI TestClient doesn't auto-persist cookies in AsyncClient across some versions. Let's extract token if not in cookies.
        # Actually it's probably setting a session cookie since BetterAuth/Custom auth is used.
        # Let's pass the client instance around so cookies are kept.
        
        # 3. Check Entitlements
        print("[*] Checking entitlements...")
        resp = await client.get("/api/v1/billing/entitlements")
        assert resp.status_code == 200, f"Entitlements failed: {resp.text}"
        entitlements = resp.json()["data"]
        print(f"    -> Current plan: {entitlements.get('plan_slug')}")
        assert entitlements.get("plan_slug") == "free", "Should default to free plan"
        
        # 4. Get plans and find Pro plan
        print("[*] Fetching plans...")
        resp = await client.get("/api/v1/billing/plans")
        assert resp.status_code == 200
        plans = resp.json()["data"]
        pro_plan = next((p for p in plans if p["slug"] == "pro"), None)
        assert pro_plan, "Pro plan not found in DB"
        print(f"    -> Found Pro plan ID: {pro_plan['id']}")
        
        # 5. Request Upgrade
        print("[*] Requesting upgrade to Pro plan...")
        resp = await client.post("/api/v1/billing/upgrade-request", json={
            "requested_plan_id": pro_plan["id"],
            "user_note": "I want more features please!"
        })
        assert resp.status_code == 201, f"Upgrade request failed: {resp.text}"
        req_data = resp.json()["data"]
        assert req_data["status"] == "PENDING"
        print(f"    -> Upgrade request created with ID: {req_data['id']}")
        
        # 6. Verify GET upgrade request returns PENDING
        print("[*] Verifying GET upgrade request...")
        resp = await client.get("/api/v1/billing/upgrade-request")
        assert resp.status_code == 200
        req_data = resp.json()["data"]
        assert req_data["status"] == "PENDING"
        assert req_data["requested_plan"]["id"] == pro_plan["id"]
        
        # 7. Simulate Admin Approving the request and updating subscription
        print("[*] Simulating admin approval...")
        async with AsyncSessionLocal() as session:
            # Get the user's customer and subscription
            from features.users.models import User
            
            # Find User
            result = await session.execute(select(User).where(User.email == test_email))
            user_rec = result.scalars().first()
            
            # Find Customer
            from features.billing.models import Customer, Subscription, UpgradeRequest, UpgradeRequestStatus
            result = await session.execute(select(Customer).where(Customer.user_id == user_rec.id))
            customer = result.scalars().first()
            
            # Find Subscription
            result = await session.execute(select(Subscription).where(Subscription.customer_id == customer.id))
            subscription = result.scalars().first()
            
            # Approve request
            await session.execute(
                update(UpgradeRequest)
                .where(UpgradeRequest.id == uuid.UUID(req_data["id"]))
                .values(status=UpgradeRequestStatus.APPROVED, admin_note="Approved by script")
            )
            
            # Update subscription
            await session.execute(
                update(Subscription)
                .where(Subscription.id == subscription.id)
                .values(plan_id=uuid.UUID(pro_plan["id"]))
            )
            await session.commit()
            print("    -> DB updated directly")
            
        # 8. Check Entitlements again
        print("[*] Checking entitlements post-upgrade...")
        resp = await client.get("/api/v1/billing/entitlements")
        assert resp.status_code == 200
        entitlements = resp.json()["data"]
        print(f"    -> New plan: {entitlements.get('plan_slug')}")
        assert entitlements.get("plan_slug") == "pro", "Plan should now be pro"
        
        # 9. Verify GET upgrade request returns APPROVED
        print("[*] Verifying GET upgrade request is APPROVED...")
        resp = await client.get("/api/v1/billing/upgrade-request")
        assert resp.status_code == 200
        req_data = resp.json()["data"]
        assert req_data["status"] == "APPROVED"
        print("    -> OK!")
        
        print("\n✅ End-to-end billing flow verified successfully!")

if __name__ == "__main__":
    asyncio.run(run_test())
