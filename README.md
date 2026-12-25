# ESOF401 To-Do API — Deployment and Observability

**Student:** Youssef Mohamed  
**Student ID:** 20232022087  
**Course:** ESOF401 — Software Deployment and Maintenance

A small FastAPI task service packaged with Docker, tested and built through GitHub Actions, and monitored with Prometheus and Grafana.

## 1. Application endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health status |
| GET | `/tasks` | List tasks |
| POST | `/tasks` | Create a task; JSON body: `{"title":"Read course notes"}` |
| GET | `/tasks/{task_id}` | Retrieve one task |
| GET | `/metrics` | Prometheus metrics |

The application uses structured JSON logs and records request count and request duration.

## 2. Run without installing Docker locally

This repository is designed to be run in **GitHub Codespaces** if Docker Desktop is unsupported on the local computer.

1. Open the repository on GitHub.
2. Select **Code → Codespaces → Create codespace on main**.
3. In the Codespaces terminal, run `docker compose up --build -d`.
4. Open the forwarded ports: API `8000`, Prometheus `9090`, Grafana `3000`.
5. Grafana default local demo credentials are `admin` / `admin`. Change them if the environment is persistent or shared.

If Codespaces is unavailable, use another Linux cloud VM with Docker Engine and the Docker Compose plugin.

## 3. Local Python test (no Docker required)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -v
uvicorn main:app --reload
```

Open `/health`, `/docs`, and `/metrics` on port 8000.

## 4. Start monitoring stack in Codespaces or a Docker-enabled Linux host

```bash
docker compose up --build -d
docker compose ps
```

- API: `http://localhost:8000`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000`

Generate traffic:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Complete ESOF401"}'
curl http://localhost:8000/tasks
curl http://localhost:8000/tasks/999
```

The Grafana dashboard is provisioned automatically. Prometheus scrapes the API every five seconds.

## 5. CI/CD

`.github/workflows/ci.yml` runs on pushes, pull requests and manual dispatch. It checks out the repository, installs Python dependencies, runs pytest, and builds the Docker image on a GitHub-hosted Ubuntu runner. Therefore, Docker Desktop is not required for the CI build.

Check the **Actions** tab in GitHub for the actual run result.

## 6. Architecture

Developer → GitHub repository → GitHub Actions (install → test → Docker image build).

At runtime, clients send HTTP requests to FastAPI. FastAPI emits JSON logs and exposes `/metrics`; Prometheus scrapes `/metrics`; Grafana queries Prometheus and displays request rate, average latency and error count.

## 7. Troubleshooting

- If port forwarding is not visible in Codespaces, open the **Ports** tab and add the port manually.
- If Prometheus cannot scrape the API, confirm the target is `api:8000` from inside the Compose network, not `localhost:8000`.
- If Grafana has no data, check Prometheus targets at `/targets` and generate API traffic.
- If CI fails, open the failed step in the Actions run and inspect its log.

## 8. AI assistance disclosure

AI assistance was used to help review the assignment requirements, explain configuration, and draft or debug parts of the deployment and monitoring setup. The student should review, run, and be able to explain every configuration before submission.
