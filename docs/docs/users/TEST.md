# Automated Testing Strategy

This document outlines the testing strategy for the DigitalSecretary application, particularly concerning User workflows, Authentication, and end-to-end (E2E) integration.

## Test Environment
All automated tests must run using the `.env.test` configuration. This environment points to a separate isolated database (`digitalsecretary_test`) to prevent corruption of development or production data.

## 1. Testing Mail Delivery

We use **Mailpit** to catch and inspect emails locally and during automated tests.

### How to use Mailpit for testing:
1. Ensure the Mailpit service is running via the root `docker-compose.yml`:
   ```bash
   docker compose up -d
   ```
2. Any email dispatched by the backend (e.g., password reset, email verification) will be safely intercepted.
3. **Manual Verification:** Open the Mailpit Web UI at [http://localhost:8025](http://localhost:8025).
4. **Automated Verification:** Automated integration tests can query the Mailpit API (`GET http://localhost:8025/api/v1/messages`) to extract and verify contents such as OTP tokens or verification links.

## 2. Integration Tests

Integration tests ensure that the API endpoints (FastAPI) interact correctly with the database, authentication providers, and third-party services like SMTP (Mailpit).

- **Framework:** `pytest` combined with `httpx` for asynchronous HTTP requests.
- **Scope:** Endpoint validation, correct status codes, correct JSON schemas, and database side-effects.

## 3. End-to-End (E2E) Tests

E2E tests simulate real user interactions within the browser.

- **Framework:** `Playwright` (TypeScript).
- **Scope:** 
  - Complete user registration and onboarding flow.
  - Form validation on the React frontend.
  - Capturing emails from Mailpit to click verification links in the browser.
  - Session persistence and cookie handling across multiple tabs.

## 4. Penetration & Security Tests

Security tests are executed continuously to prevent regression of our strict authorization logic.

- **Framework:** Custom `pytest` suites simulating malicious actors.
- **Scope:**
  - Attempting to access endpoints without `HttpOnly` cookies.
  - Reusing expired or revoked `refresh_token`s.
  - Bypassing organization/project ownership checks (IDOR testing).
  - Rate limiting verification (ensuring brute-force attacks on `/login` fail).
