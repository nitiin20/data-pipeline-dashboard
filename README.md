# Sales Data Pipeline Dashboard

![CI/CD](https://github.com/nitiin20/data-pipeline-dashboard/actions/workflows/ci-cd.yml/badge.svg)

An end-to-end data engineering project. Raw sales data in CSV files is cleaned by a Python ETL pipeline, stored in PostgreSQL, served by a Flask REST API, and shown on a web dashboard. Everything runs in Docker containers, is deployed on OpenShift, and is shipped automatically by a GitHub Actions CI/CD pipeline on every push.

**Live demo:** https://sales-web-nraturi08-dev.apps.rm3.7wse.p1.openshiftapps.com
(hosted on the free Red Hat Developer Sandbox, so it may be asleep or offline)

## Architecture

```
data/raw/sales.csv
        │
        ▼
  ETL (Python + pandas)  ── extract → transform (clean) → load
        │
        ▼
    PostgreSQL  ◀──── SQL ────  Flask REST API  ◀──── JSON / HTTP ────  Dashboard (HTML, CSS, JS)
```

- The **ETL** runs once per deployment (a Kubernetes Job) and reloads the `sales` table.
- The **API** is the only component that talks to the database.
- The **dashboard** is served by Flask and calls the API with `fetch()`.

## Tech stack

| Area | Technology |
|---|---|
| ETL | Python 3.12, pandas, SQLAlchemy |
| Database | PostgreSQL |
| API | Flask, served by gunicorn |
| Frontend | HTML, CSS, vanilla JavaScript (no chart library) |
| Containers | Docker, Docker Compose |
| Deployment | OpenShift (Deployment, Job, Service, Route, PVC, Secret) |
| CI/CD | GitHub Actions, GitHub Container Registry |
| Tests | pytest |

## Project structure

```
├── api/                 Flask app (REST API + serves the dashboard)
├── data/raw/            Raw CSV input
├── db/init.sql          Table definition with constraints
├── etl/                 extract.py, transform.py, load.py, run_etl.py, db.py
├── frontend/            index.html, style.css, app.js
├── openshift/           Kubernetes/OpenShift manifests
├── tests/               Unit tests (transform) and integration tests (API + DB)
├── .github/workflows/   CI/CD pipeline
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Run locally with Docker Compose

```bash
git clone git@github.com:nitiin20/data-pipeline-dashboard.git
cd data-pipeline-dashboard
cp .env.example .env          # then set your own password in .env
docker compose up --build
```

Open http://localhost:8080. Compose starts PostgreSQL, creates the table, runs the ETL once, then starts the web app.

Stop with `docker compose down` (add `-v` to also delete the database volume).

## Run the tests

```bash
python3.12 -m venv pipeline-env
source pipeline-env/bin/activate
pip install -r requirements.txt
cp .env.example .env                 # then set your own password in .env
docker run -d --name sales-postgres --env-file .env -p 5432:5432 postgres:17
sleep 5                              # give PostgreSQL a moment to start
docker exec -i sales-postgres psql -U pipeline -d sales_db < db/init.sql
python -m etl.run_etl
python -m pytest -v
```

The same steps run automatically in GitHub Actions against a temporary PostgreSQL service.

## API endpoints

| Endpoint | Returns |
|---|---|
| `GET /api/health` | `{"status": "ok"}` if the API can reach the database |
| `GET /api/sales` | All cleaned sales rows |
| `GET /api/summary` | Total orders, units, revenue, average order value |
| `GET /api/revenue/by-region` | Revenue per region, largest first |
| `GET /api/revenue/by-category` | Revenue per category, largest first |
| `GET /api/revenue/monthly` | Revenue per month |

## Data cleaning rules (transform step)

- Trim extra spaces in text columns
- Normalise region names (`south`, `SOUTH` → `South`)
- Drop rows with invalid dates, or missing quantity or price
- Drop rows with negative quantity or price
- Drop duplicate `order_id`s (keep the first)
- Add `total_amount = quantity × unit_price`

The database enforces the same rules with `NOT NULL`, `CHECK` and `PRIMARY KEY` constraints as a safety net.

## CI/CD pipeline

Every push to `main` runs `.github/workflows/ci-cd.yml`:

1. **test**: start PostgreSQL, create the table, run the ETL, run pytest
2. **build-and-push**: build the Docker image and push it to GHCR, tagged `latest` and with the commit SHA
3. **deploy**: log in to OpenShift with a service account, re-run the ETL Job, roll out the web app with the new image, then smoke-test `/api/health`

Pull requests only run the test job.

## One-time OpenShift setup

```bash
oc create secret generic sales-db-secret \
  --from-literal=POSTGRES_USER=pipeline \
  --from-literal=POSTGRES_PASSWORD=<password> \
  --from-literal=POSTGRES_DB=sales_db
oc apply -f openshift/postgres.yaml
# create the table once:
oc exec -i deploy/sales-db -- bash -c 'PGPASSWORD=$POSTGRESQL_PASSWORD psql -h 127.0.0.1 -U $POSTGRESQL_USER -d $POSTGRESQL_DATABASE' < db/init.sql
# service account used by GitHub Actions:
oc create serviceaccount github-actions
oc policy add-role-to-user edit -z github-actions
```

Then add the repository secrets `OPENSHIFT_SERVER` and `OPENSHIFT_TOKEN` in GitHub.

## Author

Built by Nitin as a hands-on learning project in data engineering and DevOps.
