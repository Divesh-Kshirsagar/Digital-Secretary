import asyncio
import httpx

async def main():
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        # Register a new user
        import uuid
        test_email = f"test_{uuid.uuid4()}@example.com"
        resp = await client.post("/api/v1/auth/register", json={
            "email": test_email,
            "password": "Password123!",
            "name": "Test User"
        })
        if resp.status_code != 201:
            print("Register failed:", resp.text)
            return
            
        print("Register Success")
        
        # Login
        resp = await client.post("/api/v1/auth/login", data={
            "username": test_email,
            "password": "Password123!"
        })
        if resp.status_code != 200:
            print("Login failed:", resp.text)
            return
            
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get Subscription
        resp = await client.get("/api/v1/billing/subscription", headers=headers)
        print("Subscription response:", resp.json())

if __name__ == "__main__":
    asyncio.run(main())
