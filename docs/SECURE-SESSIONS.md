# Secure application sessions

Migration 007 adds opaque server-side sessions. The application generates a high-entropy bearer token and stores only its SHA-256 digest in `app_sessions`. The raw token is returned once and must only be delivered in a cookie by a trusted HTTPS web layer.

The session primitives in `backend/app/security/sessions.py` support creation, database-backed resolution and revocation. Resolution rejects expired sessions, revoked sessions and sessions belonging to inactive local users. Default lifetime is eight hours; the database and application cap lifetime at twelve hours.

## Cookie and lifecycle requirements before production

- Set cookies with `Secure`, `HttpOnly`, `SameSite=Lax` (or stricter), `Path=/`, and an appropriate `Max-Age`; omit `Domain` unless cross-subdomain sharing is explicitly approved.
- Rotate the session identifier after authentication and every privilege change; never accept a session ID from a URL or browser-controlled identity header.
- Clear the browser cookie on logout and revoke the corresponding server-side row. Revoke all sessions when an account is disabled or compromise is suspected.
- Add CSRF protection to every state-changing cookie-authenticated route. SameSite is defense-in-depth, not a complete CSRF control.
- Use TLS, request-scoped database transactions, rate limits and audit events for session creation/revocation. Keep database permissions least-privileged.
- Add a bounded cleanup job for expired rows; do not let the application role own the table.

These are primitives only. They are not yet wired to an OIDC callback, cookie middleware, CSRF middleware, logout route or protected application routes. GitHub Pages remains a static demo and cannot provide production authentication.
