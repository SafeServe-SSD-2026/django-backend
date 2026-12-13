# SafeServe

System for restaurant managing

## Setup

### Prerequisites
- Python `^3.14`
- [Poetry](https://python-poetry.org/)

### 1. Install dependencies and initialize the database

```bash
git clone <repo-url>
cd django-backend
poetry install
poetry run python manage.py migrate
```

### 2. Create a superuser

```bash
poetry run python manage.py createsuperuser
```

### 3. Create operational roles (`managers` and `waiters`)

API permissions rely on two Django `Group` names (exact lowercase): **`managers`** and **`waiters`**.
Note that `is_superuser` / `is_staff` flags alone do **not** grant access to `/api/v1/restaurant/` endpoints — a user must belong to at least one of these two groups.

- **`managers`**: full CRUD on `tables`, `dishes`, `orders`, and `order-items`.
- **`waiters`**: read-only on `tables` and `dishes`; read/create/update (no `DELETE`) on `orders`; read/create/patch/delete (no `PUT`) on `order-items`.

You can create the groups and assign users either via **Django Admin** or via the **Django shell**:

**Option A — Django Admin**
1. Start the server (`poetry run python manage.py runserver`) and open `http://127.0.0.1:8000/admin-k9Xm4pR2/`.
2. Log in with the superuser created in step 2.
3. Under **Authentication and Authorization → Groups**, create `managers` and `waiters`.
4. Under **Users**, create users (or edit existing ones) and add them to `managers` and/or `waiters`.

**Option B — Django shell (quick setup)**
```bash
poetry run python manage.py shell -c "
from django.contrib.auth.models import Group
Group.objects.get_or_create(name='managers')
Group.objects.get_or_create(name='waiters')
"
```

### 4. Run the development server

```bash
poetry run python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/` (restaurant endpoints under `/api/v1/restaurant/`, auth under `/api/v1/auth/`).

## Running tests

```bash
poetry run pytest
poetry run pytest --cov=restaurant --cov-report=term-missing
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
