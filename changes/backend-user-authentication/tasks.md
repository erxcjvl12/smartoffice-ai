# Implementation Tasks

## File Structure

| Action | Path | Responsibility |
|---|---|---|
| Create | `backend/pyproject.toml` | Pin the Python runtime and backend dependencies plus test commands. |
| Create | `backend/.env.example` | Document non-secret application, MySQL, Redis, JWT, CORS, pool, and rate-limit settings. |
| Create | `backend/.gitignore` | Exclude local environment files, caches, coverage output, and generated secrets. |
| Create | `backend/README.md` | Document backend setup, migration, run, test, and API documentation commands. |
| Create | `backend/app/__init__.py` | Mark the backend application package. |
| Create | `backend/app/main.py` | Construct the FastAPI application, middleware, exception handlers, and API router. |
| Create | `backend/app/config.py` | Load and validate typed settings from environment variables. |
| Create | `backend/app/core/errors.py` | Define stable authentication error codes and domain exceptions. |
| Create | `backend/app/core/logging.py` | Configure redacted structured request and error logging. |
| Create | `backend/app/db.py` | Create the async SQLAlchemy engine, pool, session factory, and lifecycle hooks. |
| Create | `backend/app/models/base.py` | Define the SQLAlchemy declarative base and shared timestamp conventions. |
| Create | `backend/app/models/user.py` | Map the PRD `users` table and its constraints. |
| Create | `backend/app/models/__init__.py` | Export ORM models for metadata and migrations. |
| Create | `backend/app/schemas/common.py` | Define the generic API response envelope and error payload types. |
| Create | `backend/app/schemas/auth.py` | Define registration, login, refresh, public-user, and session schemas. |
| Create | `backend/app/security/passwords.py` | Hash and verify passwords through the configured Passlib bcrypt context. |
| Create | `backend/app/security/tokens.py` | Encode, decode, validate, and classify access and refresh JWTs. |
| Create | `backend/app/security/redis.py` | Provide async Redis access and atomic refresh-token state operations. |
| Create | `backend/app/repositories/users.py` | Encapsulate parameterized user lookups and inserts. |
| Create | `backend/app/services/auth.py` | Implement registration, login, refresh rotation, and safe user projection. |
| Create | `backend/app/api/deps.py` | Provide database sessions, settings, Redis, and current-user dependencies. |
| Create | `backend/app/api/routes/auth.py` | Expose the three versioned authentication endpoints. |
| Create | `backend/app/api/router.py` | Mount `/api/v1` routers under the application. |
| Create | `backend/app/middleware/rate_limit.py` | Apply Redis-backed IP/identifier rate limits and retry metadata. |
| Create | `backend/alembic.ini` | Configure migration script location and database URL loading. |
| Create | `backend/alembic/env.py` | Run async Alembic migrations against application metadata. |
| Create | `backend/alembic/script.py.mako` | Provide the migration file template. |
| Create | `backend/alembic/versions/0001_create_users.py` | Create the PRD-compatible `users` table and indexes. |
| Create | `backend/tests/conftest.py` | Build isolated app, database, Redis, and HTTP fixtures for tests. |
| Create | `backend/tests/unit/test_schemas.py` | Verify validation, normalization, and boundary rules. |
| Create | `backend/tests/unit/test_passwords.py` | Verify password hashing and non-reversible verification. |
| Create | `backend/tests/unit/test_tokens.py` | Verify JWT claims, expiry, token type, and decode errors. |
| Create | `backend/tests/unit/test_rate_limit.py` | Verify Redis keys, windows, limits, and fail-closed behavior. |
| Create | `backend/tests/api/test_auth_register.py` | Verify registration success, validation, duplicates, and secret exclusion. |
| Create | `backend/tests/api/test_auth_login.py` | Verify email/phone login, generic credential errors, disabled users, and limits. |
| Create | `backend/tests/api/test_auth_refresh.py` | Verify refresh authorization, rotation, replay rejection, and Redis failures. |
| Create | `backend/tests/integration/test_mysql_users.py` | Verify the users migration and ORM behavior against an explicit test MySQL database. |
| Create | `backend/docs/auth-api.md` | Document request bodies, response envelopes, error codes, storage policy, and curl examples. |
| Modify | `front-end/package.json` | Add the HTTP client dependency and frontend verification command required by the API adapter. |
| Modify | `front-end/package-lock.json` | Record the resolved HTTP client dependency tree through the package manager. |
| Create | `front-end/src/types/auth.ts` | Define frontend representations of users, sessions, API envelopes, and API errors. |
| Create | `front-end/src/api/http.ts` | Configure the API client, authorization header, one-refresh retry, and session clearing hook. |
| Create | `front-end/src/api/auth.ts` | Implement typed register, login, and refresh API calls. |
| Modify | `front-end/src/stores/user.ts` | Replace the mock store implementation with real session state and storage restoration. |
| Modify | `front-end/src/views/auth/Login.vue` | Submit the existing login form to the typed API and render safe server errors. |
| Modify | `front-end/src/views/auth/Register.vue` | Submit the existing registration form to the typed API and render duplicate/validation errors. |

## Interfaces

### Backend Consumes

- `POST /api/v1/auth/register` consumes `RegisterRequest = { username: string; email: string; password: SecretStr; phone?: string | null }`.
- `POST /api/v1/auth/login` consumes `LoginRequest = { email: string; password: SecretStr; remember: boolean = false }`.
- `POST /api/v1/auth/refresh` consumes `Authorization: Bearer <refresh JWT>`.
- `AuthService.register(payload: RegisterRequest) -> AuthSession`.
- `AuthService.login(payload: LoginRequest, client_ip: str) -> AuthSession`.
- `AuthService.refresh(refresh_token: str) -> RefreshSession`.
- `UserRepository.find_by_username(username: str) -> User | None`.
- `UserRepository.find_by_email_or_phone(identifier: str) -> User | None`.
- `UserRepository.create(user: UserCreate) -> User`.
- `TokenStore.register(jti: str, subject: int, expires_at: datetime) -> None`.
- `TokenStore.rotate_once(jti: str) -> bool`.
- `RateLimiter.check(key: str, limit: int, window_seconds: int) -> RateLimitResult`.

### Backend Produces

- `ApiResponse[T] = { code: int; message: string; data: T | null; timestamp: int }`.
- `UserPublic = { id: int; username: string; email: string; phone: string | null; avatar: string | null; role: "user" | "admin" | "superadmin" }`.
- `AuthSession = { access_token: string; refresh_token: string; token_type: "bearer"; expires_in: int; user: UserPublic }`.
- `RegisterData = { user_id: int; username: string; email: string; token: string; expires_at: string; access_token: string; refresh_token: string; token_type: "bearer"; expires_in: int; user: UserPublic }`.
- `RefreshSession = { access_token: string; refresh_token: string; token_type: "bearer"; expires_in: int }`.
- `ApiError = { code: int; message: string; data: { error_code: string; fields?: Record<string, string>; retry_after?: int } | null; timestamp: int }`.

### Frontend Produces

- `AuthApi.register(payload: RegisterPayload): Promise<RegisterData>`.
- `AuthApi.login(payload: LoginPayload): Promise<AuthSession>`.
- `AuthApi.refresh(refreshToken: string): Promise<RefreshSession>`.
- `UserStore.login(payload: { identifier: string; password: string; remember: boolean }): Promise<void>`.
- `UserStore.register(payload: RegisterPayload): Promise<void>`.
- `UserStore.restoreSession(): Promise<boolean>`.

## Batches

### Batch 1: Backend Skeleton And Configuration

Depends on: None

#### Task 1.1: Create backend package metadata and environment contract

Paths: `backend/pyproject.toml`, `backend/.env.example`, `backend/.gitignore`, `backend/README.md`.

TDD phases:

1. **RED (3 min)**: Add a smoke test expectation for the configured app import and documented test command in `backend/tests/conftest.py`.
2. **GREEN (5 min)**: Add FastAPI, SQLAlchemy, asyncmy, Alembic, Pydantic settings, PyJWT, Passlib bcrypt, Redis, pytest, pytest-asyncio, httpx, and fakeredis dependencies plus commands.
3. **REFACTOR (3 min)**: Pin compatible major versions and separate runtime from test dependencies.
4. **VERIFY (3 min)**: Run the dependency resolver and confirm `.env` patterns exclude local secrets.
5. **CONTRACT (3 min)**: Record setup, migration, run, and test commands in `backend/README.md`.

#### Task 1.2: Implement typed settings and FastAPI application shell

Paths: `backend/app/__init__.py`, `backend/app/config.py`, `backend/app/core/logging.py`, `backend/app/main.py`, `backend/app/api/router.py`.

TDD phases:

1. **RED (4 min)**: Add tests asserting required secret, database, Redis, CORS, pool, and rate-limit settings reject invalid values.
2. **GREEN (5 min)**: Implement typed settings, redacted logging, app construction, health/startup diagnostics, and `/api/v1` router mounting.
3. **REFACTOR (4 min)**: Keep app creation side-effect free for tests and move lifecycle cleanup into one async context manager.
4. **VERIFY (3 min)**: Import the app with test settings and assert OpenAPI exposes the versioned root without authentication routes yet.
5. **CONTRACT (3 min)**: Document required environment keys and startup failure semantics.

### Batch 2: Database Model And Migration

Depends on: Batch 1

#### Task 2.1: Add async database session infrastructure

Paths: `backend/app/db.py`, `backend/app/models/base.py`, `backend/app/models/__init__.py`.

TDD phases:

1. **RED (4 min)**: Add a test that creates an async session from test settings and closes the engine without leaking connections.
2. **GREEN (5 min)**: Implement the `mysql+asyncmy` engine, pool settings, `async_sessionmaker`, dependency, and lifecycle disposal.
3. **REFACTOR (4 min)**: Keep connection URL construction centralized and redact it before any diagnostic output.
4. **VERIFY (4 min)**: Run the session lifecycle test with a fake or explicit test database URL.
5. **CONTRACT (3 min)**: Document pool size, overflow, timeout, recycle, and transaction ownership.

#### Task 2.2: Map the PRD users table and migration

Paths: `backend/app/models/user.py`, `backend/alembic.ini`, `backend/alembic/env.py`, `backend/alembic/script.py.mako`, `backend/alembic/versions/0001_create_users.py`.

TDD phases:

1. **RED (4 min)**: Add metadata assertions for columns, enum values, indexes, and unique constraints.
2. **GREEN (5 min)**: Implement the `User` model and Alembic migration with unsigned ID, nullable phone, role/status defaults, quotas, and timestamps.
3. **REFACTOR (4 min)**: Keep ORM column names exactly aligned with the PRD and migration metadata.
4. **VERIFY (5 min)**: Generate SQL or run `upgrade head` against an isolated MySQL schema and inspect constraints.
5. **CONTRACT (3 min)**: Document the migration command and explicitly prohibit running integration tests against production data.

### Batch 3: Validation And Security Primitives

Depends on: Batch 2

#### Task 3.1: Implement common and authentication schemas

Paths: `backend/app/schemas/common.py`, `backend/app/schemas/auth.py`, `backend/app/core/errors.py`.

TDD phases:

1. **RED (5 min)**: Add boundary tests for username, email, phone, password, remember, and response serialization.
2. **GREEN (5 min)**: Implement Pydantic schemas, normalization, `SecretStr` passwords, typed public-user/session models, and stable domain error codes.
3. **REFACTOR (4 min)**: Reuse validators for registration and login while preserving login's PRD `email` field name.
4. **VERIFY (4 min)**: Run schema tests for valid boundaries, invalid control characters, malformed JSON types, and oversized strings.
5. **CONTRACT (3 min)**: Add the exact request and response types to `backend/docs/auth-api.md`.

#### Task 3.2: Implement password and JWT services

Paths: `backend/app/security/passwords.py`, `backend/app/security/tokens.py`.

TDD phases:

1. **RED (5 min)**: Add tests for non-equal bcrypt hashes, password verification, access claims, refresh claims, expiry, wrong token type, and malformed tokens.
2. **GREEN (5 min)**: Implement Passlib bcrypt hashing, PyJWT encode/decode, `sub`, `type`, `jti`, `iat`, and `exp` claims, and typed token errors.
3. **REFACTOR (4 min)**: Centralize algorithm, secret, and TTL configuration and make decode failures indistinguishable to callers.
4. **VERIFY (4 min)**: Run security primitive tests and assert secrets never appear in exception messages.
5. **CONTRACT (3 min)**: Document access and refresh lifetimes and the Bearer token requirement.

### Batch 4: User Repository And Registration

Depends on: Batch 3

#### Task 4.1: Implement parameterized user repository operations

Paths: `backend/app/repositories/users.py`, `backend/tests/unit/test_schemas.py`.

TDD phases:

1. **RED (4 min)**: Add repository tests for normalized username/email/phone lookups and safe public projections.
2. **GREEN (5 min)**: Implement SQLAlchemy `select`, `insert`, and transaction-aware repository methods without interpolated SQL.
3. **REFACTOR (4 min)**: Centralize normalization before queries and translate unique violations into field-specific domain errors.
4. **VERIFY (4 min)**: Run repository tests with an async test session and verify concurrent duplicate inserts are rejected by the database.
5. **CONTRACT (3 min)**: Record repository method signatures and transaction ownership in this task's interface block.

#### Task 4.2: Implement registration service and route

Paths: `backend/app/services/auth.py`, `backend/app/api/deps.py`, `backend/app/api/routes/auth.py`, `backend/tests/api/test_auth_register.py`.

TDD phases:

1. **RED (5 min)**: Add API tests for valid registration, invalid input, duplicate username/email/phone, password exclusion, and success envelope.
2. **GREEN (5 min)**: Implement service orchestration, password hashing, user creation transaction, initial session creation, and `POST /api/v1/auth/register`.
3. **REFACTOR (4 min)**: Keep route serialization limited to schemas and ensure rollback occurs on all failed writes.
4. **VERIFY (5 min)**: Run registration tests with dependency overrides and inspect the stored row for a hash rather than plaintext.
5. **CONTRACT (3 min)**: Add curl examples and `409` duplicate error examples to the API guide.

### Batch 5: Login, Refresh, And Redis State

Depends on: Batch 4

#### Task 5.1: Implement Redis connection and refresh-token state store

Paths: `backend/app/security/redis.py`, `backend/tests/unit/test_tokens.py`, `backend/tests/unit/test_rate_limit.py`.

TDD phases:

1. **RED (5 min)**: Add fakeredis tests for refresh registration, atomic one-time rotation, expiry, and Redis connection errors.
2. **GREEN (5 min)**: Implement async Redis client creation, namespaced keys, TTLs, atomic rotation, and fail-closed dependency errors.
3. **REFACTOR (4 min)**: Keep token state values minimal and never store complete refresh JWT strings.
4. **VERIFY (4 min)**: Run tests concurrently to prove a refresh `jti` can be consumed only once.
5. **CONTRACT (3 min)**: Document Redis key prefixes, TTL rules, and failure response `503`.

#### Task 5.2: Implement login and refresh routes

Paths: `backend/app/services/auth.py`, `backend/app/api/routes/auth.py`, `backend/tests/api/test_auth_login.py`, `backend/tests/api/test_auth_refresh.py`.

TDD phases:

1. **RED (5 min)**: Add tests for email login, phone login, generic invalid credentials, disabled users, refresh success, refresh replay, and wrong token type.
2. **GREEN (5 min)**: Implement credential verification, `last_login_at`, access/refresh issuance, refresh rotation, Bearer parsing, and route responses.
3. **REFACTOR (4 min)**: Use one credential verification path for email and phone and avoid account-existence disclosure.
4. **VERIFY (5 min)**: Run API tests with database and Redis overrides and assert all success payloads use safe user projections.
5. **CONTRACT (3 min)**: Add login and refresh status/error tables to the API guide.

### Batch 6: Rate Limiting And Error Handling

Depends on: Batch 5

#### Task 6.1: Implement Redis-backed authentication rate limits

Paths: `backend/app/middleware/rate_limit.py`, `backend/app/api/deps.py`, `backend/tests/unit/test_rate_limit.py`, `backend/tests/api/test_auth_login.py`.

TDD phases:

1. **RED (5 min)**: Add tests for IP registration keys, IP/identifier login keys, subject/JTI refresh keys, window expiry, and `429` retry metadata.
2. **GREEN (5 min)**: Implement atomic Redis counters, environment-controlled limits, route integration, and fail-closed `503` handling.
3. **REFACTOR (4 min)**: Keep key normalization deterministic and prevent passwords or complete tokens from entering keys or logs.
4. **VERIFY (4 min)**: Run limit tests with fakeredis and confirm rejected attempts skip password verification and token issuance.
5. **CONTRACT (3 min)**: Document default limits and configuration overrides in the API guide and README.

#### Task 6.2: Implement centralized errors and redacted logging

Paths: `backend/app/core/errors.py`, `backend/app/core/logging.py`, `backend/app/main.py`, `backend/tests/api/test_auth_register.py`, `backend/tests/api/test_auth_refresh.py`.

TDD phases:

1. **RED (5 min)**: Add tests for validation, JWT, duplicate, rate-limit, dependency, database, and unexpected exception mappings.
2. **GREEN (5 min)**: Implement global handlers, stable envelope serialization, correlation IDs, safe messages, and redaction filters.
3. **REFACTOR (4 min)**: Remove route-local response duplication and keep internal exception details behind structured logs.
4. **VERIFY (4 min)**: Scan captured responses and logs for passwords, hashes, signing secrets, database credentials, and complete refresh tokens.
5. **CONTRACT (3 min)**: Finalize the error-code table and HTTP mapping in `backend/docs/auth-api.md`.

### Batch 7: Frontend API Integration

Depends on: Batch 6

#### Task 7.1: Add typed frontend API client and storage policy

Paths: `front-end/package.json`, `front-end/package-lock.json`, `front-end/src/types/auth.ts`, `front-end/src/api/http.ts`, `front-end/src/api/auth.ts`.

TDD phases:

1. **RED (5 min)**: Add type-level checks and a mocked-client test harness for request payloads, envelope parsing, Authorization headers, and one-refresh retry behavior.
2. **GREEN (5 min)**: Add Axios, configure the API base URL, implement typed auth methods, storage helpers, and a single refresh retry.
3. **REFACTOR (4 min)**: Prevent retry loops, avoid persisting passwords, and keep API error extraction in one helper.
4. **VERIFY (5 min)**: Run `npm run type-check` and build the frontend with a local API base URL.
5. **CONTRACT (3 min)**: Document `VITE_API_BASE_URL` and browser storage behavior in `backend/docs/auth-api.md`.

#### Task 7.2: Replace mock store and auth form submissions

Paths: `front-end/src/stores/user.ts`, `front-end/src/views/auth/Login.vue`, `front-end/src/views/auth/Register.vue`.

TDD phases:

1. **RED (5 min)**: Add manual or component-level checks for successful login/register, duplicate errors, invalid credentials, storage choice, restore, and logout.
2. **GREEN (5 min)**: Replace the mock timer and default user with API calls, add typed session state, wire register payloads, and render safe server errors.
3. **REFACTOR (4 min)**: Preserve existing route redirect semantics, keep password fields transient, and avoid changing unrelated auth-page styling.
4. **VERIFY (5 min)**: Run type-check, build, and browser checks against a running backend with test dependencies.
5. **CONTRACT (3 min)**: Record the frontend-to-backend field mapping and expected error behavior in the API guide.

### Batch 8: Verification, Documentation, And Handoff

Depends on: Batch 7

#### Task 8.1: Complete isolated and MySQL integration test coverage

Paths: `backend/tests/conftest.py`, `backend/tests/unit/test_schemas.py`, `backend/tests/unit/test_passwords.py`, `backend/tests/unit/test_tokens.py`, `backend/tests/unit/test_rate_limit.py`, `backend/tests/api/test_auth_register.py`, `backend/tests/api/test_auth_login.py`, `backend/tests/api/test_auth_refresh.py`, `backend/tests/integration/test_mysql_users.py`.

TDD phases:

1. **RED (5 min)**: Add missing boundary cases for Unicode/control input, 3/50 and 8/32 edges, oversized payloads, duplicate races, disabled users, and dependency outages.
2. **GREEN (5 min)**: Complete fixtures and assertions using fake Redis and an explicit test database URL.
3. **REFACTOR (4 min)**: Remove test-order coupling, isolate data per test, and make production database access impossible without an explicit opt-in variable.
4. **VERIFY (5 min)**: Run unit/API tests, then run MySQL integration tests only when the test database variables are present; capture coverage.
5. **CONTRACT (3 min)**: Record the exact verification commands and expected pass criteria in `backend/README.md`.

#### Task 8.2: Finalize API documentation and local runbook

Paths: `backend/docs/auth-api.md`, `backend/README.md`, `backend/.env.example`.

TDD phases:

1. **RED (3 min)**: Compare every documented field, status, error code, TTL, and command with the OpenAPI schema and tests.
2. **GREEN (5 min)**: Add complete curl examples, environment setup, migration order, MySQL/Redis diagnostics, and frontend proxy/API URL instructions.
3. **REFACTOR (4 min)**: Remove credentials and ambiguous examples; keep production and test database instructions visibly separate.
4. **VERIFY (5 min)**: Run every documented command in a test configuration and confirm Swagger examples match actual responses.
5. **CONTRACT (3 min)**: Summarize the completed authentication contract and known environment gates for review.
