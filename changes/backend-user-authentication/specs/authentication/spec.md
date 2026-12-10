# Authentication

## ADDED Requirements

### Requirement: Register a user account

The system SHALL expose `POST /api/v1/auth/register` with a JSON body containing `username`, `email`, `password`, and optional `phone`. It MUST validate username length 3-50 characters, username characters as letters, digits, or underscore, email syntax, password length 8-32 characters with at least one uppercase letter, one lowercase letter, and one digit, and phone syntax when supplied. It MUST normalize email and phone values before uniqueness checks and persist only a password hash.

#### Scenario: Valid registration creates an account

- **WHEN** an unauthenticated client submits a valid unused username, email, password, and optional phone
- **THEN** the service creates one active `users` row with role `user`, default quota values, a password hash, and timestamps
- **AND** the response has HTTP status `200`, the documented success envelope, the new user identity, and an access session without exposing the password or hash

#### Scenario: Invalid registration input is rejected

- **WHEN** a client submits an invalid username, email, phone, password, missing required field, or mismatched JSON type
- **THEN** the service returns HTTP status `400` with field-level validation details
- **AND** no user row is created

#### Scenario: Duplicate registration is rejected

- **WHEN** a client submits a username, email, or non-null phone already owned by another user
- **THEN** the service returns HTTP status `409` with a stable duplicate-field error code
- **AND** no second user row is created

### Requirement: Authenticate with email or phone

The system SHALL expose `POST /api/v1/auth/login` with `email`, `password`, and optional `remember` fields. The identifier field MUST accept either a normalized email or a normalized phone number, while preserving the PRD request name `email` for API compatibility. The service MUST issue a one-hour JWT access token and a refresh token whose lifetime is 24 hours by default and 30 days when `remember` is true.

#### Scenario: Valid email login succeeds

- **WHEN** a client submits a registered email and matching password for an active user
- **THEN** the service returns HTTP status `200` with `access_token`, `refresh_token`, `token_type: bearer`, `expires_in: 3600`, and a safe user projection
- **AND** the user `last_login_at` value is updated

#### Scenario: Valid phone login succeeds

- **WHEN** a client submits a registered phone number and matching password for an active user
- **THEN** the service returns the same session envelope as email login
- **AND** the response does not expose the password, password hash, or refresh-token storage details

#### Scenario: Invalid credentials use a generic error

- **WHEN** the identifier is unknown or the password does not match
- **THEN** the service returns HTTP status `401` with one generic invalid-credentials error
- **AND** the response does not reveal whether the identifier exists

#### Scenario: Disabled accounts cannot log in

- **WHEN** the credentials belong to a user whose `status` is `0`
- **THEN** the service returns HTTP status `403` with a disabled-account error
- **AND** it does not issue access or refresh tokens

### Requirement: Refresh and rotate sessions

The system SHALL expose `POST /api/v1/auth/refresh` and accept a refresh token using the PRD Bearer authorization scheme. Refresh tokens MUST be signed JWTs containing a token type, subject, issued-at time, expiration time, and unique token identifier. The service MUST rotate a refresh token on successful use and reject a token that is expired, malformed, revoked, or already rotated.

#### Scenario: Valid refresh token returns a new access session

- **WHEN** a client sends an unexpired, unrevoked refresh token in `Authorization: Bearer <refresh_token>`
- **THEN** the service returns HTTP status `200` with a new one-hour access token, a new refresh token, and `expires_in: 3600`
- **AND** the previously used refresh token is marked revoked in Redis

#### Scenario: Invalid refresh token is rejected

- **WHEN** a client sends a missing, expired, malformed, wrong-type, revoked, or previously rotated token
- **THEN** the service returns HTTP status `401` with a token-invalid error
- **AND** it does not issue any new token

### Requirement: Persist users according to the PRD model

The system SHALL map the authentication model to the PRD `users` table in MySQL database `ai_office_assistant`. The table MUST contain an unsigned auto-increment identifier, unique username and email constraints, a nullable unique phone constraint, a `password_hash` column, status and role fields, quota fields, `last_login_at`, and created/updated timestamps. Database access MUST use SQLAlchemy parameter binding and an async connection pool configured by environment variables.

#### Scenario: Application starts with valid database configuration

- **WHEN** the backend starts with valid MySQL host, port, username, password, database, and pool settings
- **THEN** it creates the configured async engine and pool, runs the required migration path, and serves the authentication routes

#### Scenario: Database is unavailable

- **WHEN** the backend cannot connect to MySQL during startup or a required transaction fails
- **THEN** it emits a redacted structured error, fails the health/startup check with a service-unavailable result, and never returns a success response for a write that was not committed

### Requirement: Protect credentials and authentication data

The system MUST hash passwords with bcrypt or Argon2 using a work factor suitable for the configured environment. It MUST never log, serialize, or return plaintext passwords, password hashes, JWT signing secrets, database passwords, or complete refresh tokens. Secrets SHALL be loaded from environment variables or an equivalent local secret provider, and `.env` files containing secrets SHALL be excluded from version control.

#### Scenario: Password storage is inspected after registration

- **WHEN** a valid registration completes and the corresponding row is read from MySQL
- **THEN** `password_hash` is present, it is not equal to the submitted password, and the submitted password is absent from the API response and application logs

#### Scenario: Authentication logs are emitted

- **WHEN** registration, login, refresh, validation, or database errors are logged
- **THEN** logs contain request correlation and safe error metadata only
- **AND** identifiers are masked where needed and secrets are absent

### Requirement: Return a consistent REST error envelope

The system SHALL return the PRD response shape with `code`, `message`, `data`, and `timestamp` for successful and handled error responses. Validation failures MUST map to `400`, authentication failures to `401`, disabled or forbidden access to `403`, duplicate resources to `409`, rate limits to `429`, and unavailable dependencies to `503`. Unexpected exceptions MUST be converted to a generic `500` response without an internal traceback.

#### Scenario: A handled authentication error is returned

- **WHEN** an authentication route raises a known validation, credential, duplicate, dependency, or rate-limit error
- **THEN** the response contains the documented HTTP status, stable machine-readable error code, user-safe message, and timestamp
- **AND** it does not expose SQL, filesystem, traceback, or secret details

### Requirement: Rate-limit authentication abuse

The system SHALL use Redis-backed counters or an equivalent Redis atomic rate-limit operation for authentication routes. It MUST rate-limit registration by source IP, login by source IP and normalized identifier, and refresh by token subject or token identifier. The default limits SHALL be 5 registrations per IP per 10 minutes, 10 login attempts per IP/identifier pair per 15 minutes, and 30 refresh attempts per token subject per minute. Limit configuration MUST be environment-controlled.

#### Scenario: A client exceeds a configured limit

- **WHEN** a client exceeds the applicable registration, login, or refresh limit within its window
- **THEN** the service returns HTTP status `429` with a retry indication
- **AND** it does not perform password verification or issue tokens for the rejected request

#### Scenario: Redis is unavailable for a protected route

- **WHEN** Redis cannot perform the required rate-limit or token-revocation operation
- **THEN** the service fails closed for the affected authentication operation with HTTP status `503`
- **AND** it does not silently disable rate limiting in a production configuration

### Requirement: Integrate the existing frontend authentication flow

The frontend SHALL replace mock authentication behavior with calls to the backend routes using a configurable API base URL. The user store MUST keep the returned safe user projection and access token in memory, use `sessionStorage` when `remember` is false, and use `localStorage` when `remember` is true. It MUST restore only valid stored sessions, attach `Authorization: Bearer <access_token>` to protected requests, attempt one refresh on an expired access token, and clear the session on refresh failure or logout.

#### Scenario: Frontend login succeeds

- **WHEN** a user submits valid login credentials and has accepted the displayed terms
- **THEN** the store calls the login API, updates the current user and token, persists the session according to `remember`, and navigates to the requested route

#### Scenario: Frontend registration succeeds

- **WHEN** a user submits valid registration data and has accepted the displayed terms
- **THEN** the register page calls the registration API, stores the returned session according to the selected policy, displays the success state, and navigates to the application

#### Scenario: Frontend receives an authentication error

- **WHEN** the API returns a validation, duplicate, invalid-credential, disabled-account, or rate-limit response
- **THEN** the page displays the server-provided safe message near the form, preserves user-entered non-secret fields, and does not persist the submitted password

### Requirement: Verify authentication behavior with automated tests

The project SHALL provide isolated unit tests for validation, password hashing, JWT claims, token rotation, error mapping, and rate-limit key generation. It SHALL provide API integration tests covering successful and failed registration, email and phone login, refresh, duplicate data, disabled users, invalid input, rate limiting, and unavailable dependencies. MySQL integration tests MUST run against a disposable or explicitly configured test database and MUST not mutate production data.

#### Scenario: The authentication test suite runs in a clean environment

- **WHEN** the documented test command is run with test configuration
- **THEN** unit and API integration tests complete deterministically without requiring the production database or real external message providers
- **AND** the suite verifies that plaintext passwords are not persisted or returned

#### Scenario: Boundary inputs are tested

- **WHEN** tests submit usernames at and outside 3/50 characters, passwords at and outside 8/32 characters, malformed emails, malformed phones, Unicode/control characters, duplicate values, and oversized JSON payloads
- **THEN** each case produces the documented validation or conflict result and does not create unintended records
