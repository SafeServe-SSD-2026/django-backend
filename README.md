# SafeServe

System for restaurant managing

## Setup

```bash
poetry install
poetry run python manage.py migrate
poetry run python manage.py runserver
```

## Endpoints

- `/` — Health check
- `/swagger/` — Swagger UI
- `/redoc/` — ReDoc
- `/schema/` — OpenAPI schema
- `/admin-k9Xm4pR2/` — Django Admin


## API authentication

The DRF defaults try `TokenAuthentication` before `SessionAuthentication`.
This applies to the restaurant API, `dj-rest-auth` endpoints under
`/api/v1/auth/`, and other DRF views that inherit these defaults.

- Invalid, revoked, inactive-user or malformed Token credentials return
  `401 Unauthorized` with `WWW-Authenticate: Token`.
- Anonymous requests to protected API resources return the same `401`
  challenge. Public endpoints retain their existing permissions.
- A valid token with insufficient permissions returns `403 Forbidden`
  without an authentication challenge. Existing group rules still apply.
- Without Token credentials, a valid session remains supported. Session
  writes require a valid CSRF cookie and token; a CSRF failure returns `403`.
- When both credentials are present, the token determines the identity.
  A rejected token returns `401` even if the session is valid; authentication
  does not fall back to that session. Valid Token authentication uses DRF's
  existing token behavior and does not require session CSRF validation.

Login without an Authorization header still accepts username/password and
returns the existing `key` payload while creating a session. Invalid login
credentials still return `400`. Logout still revokes the authenticated
user's token and clears the session; session-only logout requires CSRF.
The existing anonymous logout response remains `200`.
Login and logout also authenticate supplied headers: a rejected Token
header returns `401`, including when a valid session is present. Clients
must remove stale Token credentials before retrying login.

The Django admin and browsable API login/logout pages use Django session
views; their authentication and CSRF middleware are unchanged.


## Current user and operational roles

`GET /api/v1/auth/user/` requires authentication and returns the current
user's existing profile fields plus `roles`, a read-only array of strings.
Only persisted memberships in `waiters` and `managers` are included:

- Waiters only: `["waiters"]`.
- Managers only: `["managers"]`.
- Both groups: `["waiters", "managers"]`, always in this order.
- Neither group, including users in unrelated groups: `[]`.

Staff and superuser flags do not imply operational roles. Unrelated group
names, group IDs and internal permissions are not exposed. Roles contain
no duplicates and reflect group membership at the time of each request.
They describe memberships; existing authorization rules remain unchanged.
A manager does not receive `"waiters"` unless also in that group.

Example response using fictional profile data:

```json
{
  "pk": 17,
  "username": "sample-user",
  "email": "sample@example.invalid",
  "first_name": "Sample",
  "last_name": "User",
  "roles": ["waiters", "managers"]
}
```

`PUT` and `PATCH` retain the existing profile update rules. Client values
for `roles`, `groups`, `is_staff` and `is_superuser` are ignored and cannot
grant privileges. Login still returns only the existing `key` payload.
Swagger/ReDoc describe `roles` as a read-only array of strings.
