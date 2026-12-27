# Travel Planner

Full-stack travel planning application built with **FastAPI**, **React**, **PostgreSQL**, **SQLAlchemy Async ORM**, **JWT Authentication**, and **Docker**.

Users can create personal travel projects and organize places inside them. Each project is linked to a user, and places are connected to projects. Integrates OpenStreetMap API for location search.

The application also exchanges data with an independent partner application through REST APIs: it publishes its public trips and shows the partner's items next to its own.

| | This application | Partner application |
|---|---|---|
| Name | Travel Planner | Groove Records |
| Student ID | 79823 | 79792 |
| Application | [travel-planner.nazarsupertest.win:8443](https://travel-planner.nazarsupertest.win:8443) | [groove-records-production.up.railway.app](https://groove-records-production.up.railway.app) |
| Local + external data | [/explore](https://travel-planner.nazarsupertest.win:8443/explore) (no login needed) | [Main page](https://groove-records-production.up.railway.app) |
| Repository | [cross_api67_travel](https://github.com/vistula-team-project-79823-NazarKoldun/cross_api67_travel) | [groove-records](https://github.com/79792/groove-records) |

---

# Cross-Application Integration

```mermaid
flowchart LR
    user([Browser])

    subgraph A["Travel Planner (this application)"]
        caddy[Caddy, HTTPS] --> front[React + nginx]
        front -->|/api| back[FastAPI backend]
        back --> dbA[(PostgreSQL)]
    end

    subgraph B["Groove Records (partner)"]
        backB[Flask backend] --> dbB[(SQLite)]
    end

    user --> caddy
    back -->|GET /api/public/records| backB
    backB -->|GET /api/public/trips| caddy
```

- The backends talk only through REST. Neither application can reach the other's database.
- The browser never calls the partner directly: our backend does it and returns the result.
- `/explore` shows two sections, **Our trips** (own database) and **Partner offers** (partner's API). Every card is labelled with its source.
- The sections load independently. If the partner is down, slow (over 5 seconds) or returns invalid data, its section shows a message and everything else keeps working.
- Trips are private by default. Only trips marked **Public trip** by their owner are shared, without any user data.

## API contract

Both applications return a JSON array of objects in this format:

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string or number | yes | Identifier in the source application |
| `name` | string | yes | Title |
| `description` | string or null | no | Short text |
| `image_url` | string or null | no | `http(s)` link to an image |
| `url` | string or null | no | `http(s)` link to the item in the source application |

Extra fields are ignored.

### `GET /api/public/trips`

Public trips from our own database. This is the endpoint the partner calls. No authentication.

```bash
curl https://travel-planner.nazarsupertest.win:8443/api/public/trips
```

```json
[
  {
    "id": "15c6d84d-4721-4ce2-8de3-9839e69920dc",
    "name": "Summer in Japan",
    "description": "Two weeks in Tokyo and Kyoto",
    "image_url": null,
    "url": "https://travel-planner.nazarsupertest.win:8443/explore#15c6d84d-4721-4ce2-8de3-9839e69920dc"
  }
]
```

### `GET /api/public/trips/{id}`

One public trip in the same format. Private and missing trips both return `404`:

```json
{"detail": "Trip 15c6d84d-4721-4ce2-8de3-9839e69920dc not found"}
```

### `GET /api/partner/trips`

The partner's items, requested from the partner's API by our backend. Always returns `200`; `status` is `ok`, `unavailable` or `not_configured`.

```bash
curl https://travel-planner.nazarsupertest.win:8443/api/partner/trips
```

```json
{
  "source": "Groove Records",
  "status": "ok",
  "items": [
    {
      "id": "1",
      "name": "Kind of Blue",
      "description": "Miles Davis. Modal jazz recorded in 1959. 139.00 PLN",
      "image_url": "https://groove-records-production.up.railway.app/records/1/cover.svg",
      "url": "https://groove-records-production.up.railway.app/#record-1"
    }
  ]
}
```

```json
{"source": "Groove Records", "status": "unavailable", "items": []}
```

## Connecting the partner

Set these in `.env` and run `docker compose up -d`:

```env
PARTNER_API_URL=https://groove-records-production.up.railway.app/api/public/records
PARTNER_NAME=Groove Records
```

For local development without a partner, use the built-in stub: set
`PARTNER_API_URL=http://partner-stub:9000/api/public/trips` and run
`docker compose --profile stub up --build -d`.

## Screenshots

TODO: add screenshots of `/explore` with local and partner data.

---

# Features

## Authentication
- User registration
- JWT login authentication
- Access & refresh tokens
- Logout with token revoke support

## Projects
- Create travel project
- Get all user projects
- Get project by ID
- Update project
- Delete project

## Places
- Add place to project
- Get all project places
- Update place
- Delete place
- Maximum 10 places per project
- Location search via OpenStreetMap (Nominatim API)

---

# Tech Stack

**Backend**
- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy Async ORM
- Alembic
- JWT Authentication
- Pydantic

**Frontend**
- React
- Vite
- Nginx

**Infrastructure**
- Docker & Docker Compose
- Caddy (reverse proxy)
- Oracle Cloud (deployment)

---

# Project Structure

```bash
Travel_Planner_Vistula/
├── backend/
│   ├── app/
│   │   ├── core/          # config, security, dependencies
│   │   ├── model/         # SQLAlchemy models
│   │   ├── repository/    # database queries layer
│   │   ├── service/       # business logic layer
│   │   ├── router/        # API endpoints
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── db/            # database setup & session
│   │   └── clients/       # external API clients
│   ├── migrations/        # Alembic migrations
│   │   └── versions/
│   ├── logs/
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   └── pages/
│   ├── Dockerfile
│   └── nginx.conf         # serves the app, proxies /api to backend
│
├── caddy/
│   ├── Dockerfile         # Caddy + Cloudflare DNS module
│   └── Caddyfile          # entry point, HTTPS, the only service with published ports
├── deploy/
│   ├── deploy.sh          # first deploy
│   └── update.sh          # DB backup + pull + rebuild + restart
├── dev/
│   └── partner_stub.py    # fake partner API for local development
├── backups/               # database dumps (not in git)
├── docker-compose.yml
└── .env                   # environment variables (not in git)
```

---

# Local Development

## Environment Variables

Create `.env` file in the root:

```env
APP_NAME=Travel Project API

DATABASE_URL=postgresql+asyncpg://user:password@db:5432/db_name

POSTGRES_USER=user
POSTGRES_PASSWORD=password
POSTGRES_DB=db_name
POSTGRES_HOST=db
POSTGRES_PORT=5432

JWT_SECRET=super_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Host ports (HTTP only redirects to HTTPS)
HTTP_PORT=8080
HTTPS_PORT=8443

# internal = self-signed certificate (local), letsencrypt = real one (server)
TLS_MODE=internal
DOMAIN=
CF_API_TOKEN=

# Partner application (empty = not connected)
PARTNER_API_URL=
PARTNER_NAME=Partner
```

## Run Project

Build and start containers:

```bash
docker compose up --build -d
```

The site opens on `https://localhost:8443`. Locally Caddy uses a
self-signed certificate, so the browser shows a warning: accept it.

Only Caddy publishes ports. The backend and the database are reachable
only inside the Docker network, so they never clash with other projects
on the same host.

```
browser → caddy :8443 (HTTPS) → frontend (nginx) → /api/* → app :8000 → db :5432
```

## Database Setup

Enter backend container:

```bash
docker exec -it travel_app sh
```

Create initial migration:

```bash
alembic revision --autogenerate -m "init_tables"
```

Apply migration:

```bash
alembic upgrade head
```

---

# Alembic Commands

| Command | Description |
|---|---|
| `alembic revision --autogenerate -m "message"` | Create new migration |
| `alembic upgrade head` | Apply all migrations |
| `alembic downgrade -1` | Rollback last migration |
| `alembic current` | Show current revision |

---

# Deployment (Oracle Cloud)

The server also hosts another project that owns ports 80/443, so this one
runs on its own ports: HTTPS on `HTTPS_PORT` (8443), and `HTTP_PORT` (8080)
only redirects to it.

Without port 80 Let's Encrypt can't use the usual HTTP challenge, so Caddy
proves domain ownership through DNS instead (DNS-01 challenge): it creates
a TXT record via the Cloudflare API. Certificates are renewed automatically
and kept in the `caddy_data` volume.

## Before the first deploy

1. **DNS** (Cloudflare): A record `travel-planner` → server IP, **DNS only**
   (grey cloud).
2. **API token**: Cloudflare → My Profile → API Tokens → Create Token →
   template *Edit zone DNS*, Zone Resources: only this domain.
3. **Oracle Cloud Security List**: ingress TCP 8443 and 8080.

## First deploy

```bash
git clone https://github.com/vistula-team-project-79823-NazarKoldun/cross_api67_travel.git ~/travel
cd ~/travel
./deploy/deploy.sh   # asks for the domain and the API token
```

If `.env` is missing, the script generates it: a random database password
and JWT secret, the other values default. Then it asks for `DOMAIN` and
`CF_API_TOKEN` (they can also be passed:
`DOMAIN=... CF_API_TOKEN=... ./deploy/deploy.sh`). `.env` is created once and never
overwritten. Keep it: the database password is set when the volume is first
created, so a new `.env` won't match an existing database (the script
refuses to generate one if the `travel_pgdata` volume already exists).

The first certificate takes about a minute: `sudo docker compose logs -f caddy`
should show `certificate obtained successfully`.

## Update

```bash
./deploy/update.sh
```

The script:

1. dumps the database to `backups/db_<date>.sql.gz` (keeps the latest 14)
2. runs `git pull`
3. builds the new images (the old version keeps running if the build fails)
4. runs `docker compose down` and `docker compose up -d`

Run the scripts **without** `sudo`: they add it to docker commands themselves,
and `git pull` has to run as the user who owns the SSH key.

## Restore a backup

```bash
gunzip -c backups/db_<date>.sql.gz | sudo docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
```

---

# API Documentation

The backend port is not published, so Swagger is not available from outside.
To open it locally, temporarily add `ports: ["8000:8000"]` to the `app`
service in `docker-compose.yml`, then:

| Interface | URL |
|---|---|
| Swagger UI | `http://localhost:8000/docs` |
| ReDoc | `http://localhost:8000/redoc` |

---

# Main Endpoints

On the deployed site all paths start with `/api`, for example `/api/projects`.
Projects and places need an `Authorization: Bearer <access_token>` header.
The public endpoints are described in
[Cross-Application Integration](#cross-application-integration).

Example: create a trip.

```bash
curl -X POST https://travel-planner.nazarsupertest.win:8443/api/projects \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Summer in Japan", "is_public": true}'
```

```json
{
  "id": "15c6d84d-4721-4ce2-8de3-9839e69920dc",
  "user_id": "0b0e5a52-6c0f-4c4e-9d0b-0f3f5f0a7c11",
  "name": "Summer in Japan",
  "description": null,
  "start_date": null,
  "is_completed": false,
  "is_public": true,
  "cover_url": null,
  "created_at": "2026-12-27T12:00:00Z",
  "updated_at": "2026-12-27T12:00:00Z",
  "places": []
}
```

## Authentication

| Method | Endpoint |
|---|---|
| POST | `/auth/register` |
| POST | `/auth/login` |
| POST | `/auth/refresh` |
| POST | `/auth/logout` |

## Projects

| Method | Endpoint |
|---|---|
| POST | `/projects` |
| GET | `/projects` |
| GET | `/projects/{project_id}` |
| PATCH | `/projects/{project_id}` |
| DELETE | `/projects/{project_id}` |

## Places

| Method | Endpoint |
|---|---|
| POST | `/projects/{project_id}/places` |
| GET | `/projects/{project_id}/places` |
| PATCH | `/projects/{project_id}/places/{place_id}` |
| DELETE | `/projects/{project_id}/places/{place_id}` |

---

# Notes

- Maximum 10 places per project
- Users can manage only their own projects; public trips are readable by everyone
- Logs are stored in `logs/`
- Database dumps are stored in `backups/`
- All database schema changes should go through Alembic migrations

---

# Author

**Nazar Koldun**
