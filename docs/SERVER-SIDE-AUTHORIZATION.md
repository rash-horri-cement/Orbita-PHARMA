# Server-side authorization evaluator

backend/app/security/authorization.py is a pure, fail-closed authorization evaluator. It does not authenticate users, read the database, issue sessions, or provide an HTTP dependency. It is an isolated policy layer that can be unit-tested before the production identity/database adapters exist.

## Trusted inputs only

A future request dependency must:
1. Validate the OIDC token signature, issuer, audience, expiry and nonce using the approved identity provider configuration.
2. Resolve the immutable subject to an active app_users row.
3. Load active roles, unexpired user_role_assignments, role_permissions, active sites/groups and the explicit holding_group_sites relationship from PostgreSQL.
4. Build an AuthorizationSnapshot from those server-side records only.
5. Call is_authorized for the required permission and exact requested site/group before reading application data.

Never construct a snapshot from browser-supplied identity, role, permission, site or group values. Never treat a hidden navigation item as access control.

## Policy behavior

- Missing identity, inactive user, inactive role, inactive grant, expired grant and unknown site/group all deny.
- Site grants match only the exact site.
- Group grants reach only a site explicitly mapped to that group in the server-loaded relationship.
- Global access requires an explicit global grant with no scope ID.
- Missing permissions deny. Malformed or ambiguous scope requests deny.
- A group scope and site scope cannot be requested together.

## Remaining production work

No OIDC adapter, database repository, FastAPI authentication dependency, per-route enforcement, session revocation, runtime DB grants or immutable external audit sink is implemented here. The existing API remains demo-only and refuses DEMO_MODE=false. Do not deploy this policy module as proof of production authentication or GxP compliance.

## PostgreSQL snapshot adapter

`backend/app/security/authorization_repository.py` loads a fresh snapshot from PostgreSQL using a verified external identity subject. It resolves the local active user, scoped grants, active roles, permission mappings, active sites/groups and the explicit site-to-group mapping. Role and grant revocation flags are stored in the security migration. The adapter does not validate OIDC tokens and must only be called after a trusted identity layer has verified issuer, audience, signature, expiry and nonce.

The database-backed migration smoke test now creates a group-scoped grant, maps one site to that group and verifies that the permission reaches only that site. It also verifies that a permission absent from the role catalogue remains denied.

Do not cache snapshots across requests until revocation and cache-invalidation behavior has been designed and tested. Database errors must fail the request closed; they must never fall back to demo or permissive access.

## OIDC ID-token verification component

`backend/app/security/oidc.py` verifies an ID token's signature against the configured JWKS, restricts accepted algorithms to RS256/ES256, validates exact issuer and audience, checks required time/subject claims, requires the server-side transaction nonce, and checks the authorized-party claim when present. Configure OIDC_ISSUER, OIDC_AUDIENCE and OIDC_JWKS_URL only from the approved identity-provider metadata; all endpoints must use HTTPS.

This is a token-verification primitive, not a complete login system. Authorization-code exchange, PKCE, state and nonce generation/storage, callback handling, secure session cookies, CSRF defenses, logout, key-rotation operations and FastAPI route dependencies remain unimplemented. Never accept a raw ID token from an arbitrary browser field as an authenticated session. Never use unverified JWT claims to build the PostgreSQL authorization snapshot.

## FastAPI permission dependency

`backend/app/security/dependencies.py` provides `require_permission(permission)` for protected routes. A route receives access only when trusted authentication middleware has attached a `VerifiedIdentity` to `request.state.verified_identity`, and the request-scoped database lifecycle has attached a trusted connection to `request.state.db_connection`. The dependency loads a fresh authorization snapshot and checks the requested permission at the resolved site or group scope.

Failure behavior is explicit: missing identity returns 401; missing authorization storage or database errors return 503; missing user or insufficient permission returns 403. There is no browser header, query, or body fallback. Scope identifiers must be resolved by the server; do not treat a user-supplied query parameter as proof of membership.

The dependency is currently a reusable building block and is covered by isolated FastAPI tests. It is intentionally not wired to the synthetic demo routes: those routes remain openly accessible demo data and the backend refuses production mode. Before applying it to operational routes, implement and review the trusted OIDC login/session middleware and request-scoped database connection lifecycle, then attach this dependency to every protected endpoint and test the complete route matrix.

## OIDC login transaction and PKCE primitives

`backend/app/security/oidc_transactions.py` now creates cryptographically random `state`, `nonce` and PKCE `code_verifier` values, derives an S256 `code_challenge`, and validates state and a maximum ten-minute transaction lifetime. Unit tests cover generation, challenge shape, state mismatch, expiry, malformed clocks and TTL bounds.

This is deliberately not a complete authorization-code flow. The application still needs a shared server-side transaction store with atomic one-time consumption, secure callback validation, authorization-code exchange using the stored verifier, redirect URI allowlisting, issuer/discovery metadata validation, session rotation, secure HttpOnly/SameSite cookies, CSRF protections, logout and revocation. Do not store the verifier or nonce in browser local storage, and do not accept transaction values supplied by the browser as authoritative. The callback must retrieve the original transaction by state from the server-side store and consume it atomically before exchanging the code.

## PostgreSQL OIDC transaction persistence

Migration `006_oidc_login_transactions.sql` creates a short-lived transaction table. The `state` value is indexed only as a SHA-256 digest; the nonce and PKCE verifier are encrypted by `backend/app/security/oidc_transaction_store.py` using Fernet. Configure `OIDC_TRANSACTION_ENCRYPTION_KEY` from a secret manager; never commit it, put it in frontend configuration, or log it. The application stores a transaction before redirecting to the identity provider.

The callback path must call `consume_login_transaction` using the callback state and a trusted request-scoped PostgreSQL connection. It issues a DELETE ... RETURNING, so the state is consumed once. The caller must commit that deletion before exchanging the authorization code; otherwise a rollback could permit a replay. The returned nonce and verifier are available only after successful decryption and expiry/state validation. A wrong/missing encryption key, unknown state, expired transaction or database error fails closed.

The database runtime role should have only the minimum SELECT/INSERT/DELETE rights required for this table, without ownership, DDL, UPDATE or TRUNCATE. Encryption-key rotation requires expiring all outstanding login transactions or a carefully controlled migration strategy. The migration is included in the disposable PostgreSQL smoke-test sequence; it has not been applied to any production database.

This still does not implement the callback, code exchange, session issuance, cookie handling or CSRF defenses. Do not expose these helpers as an operational login endpoint until those pieces and the selected identity provider are reviewed together.
