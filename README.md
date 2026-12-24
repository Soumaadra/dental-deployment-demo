# dental-deployment-demo
ESOF401 dental planning API with Docker Compose, GitHub Actions, Prometheus and Grafana.
# Dental planning API

ESOF401 · Ismail Adra

[View deployment runs and screenshots](https://github.com/Soumaadra/dental-deployment-demo/actions)

This classroom demo stores synthetic treatment categories in SQLite. Use only example data. The API has no user authentication.

## Start the demo

Use Bash with Python 3, Docker Engine and Docker Compose v2. A GitHub Codespace with Docker is also suitable. Run from the repository root.

```bash
python3 -m unittest discover -s tests -v
bash demo.sh
```

The script creates a random local Grafana password in .env on its first run. It starts Compose, sends 204 requests over about one minute and checks the dashboard queries. Keep .env private. The initial Grafana username is student. Read the password locally with `cat .env`.

| Port | Service | What to open |
| --- | --- | --- |
| 8000 | Python API | /health, /plans and /metrics |
| 9090 | Prometheus | Query `up{job="dental-app"}` and expect 1 |
| 3000 | Grafana | Dashboards → Ismail Adra — Dental Deployment Demo |

Use localhost on your computer or open the forwarded addresses in the Codespaces Ports tab. Keep the ports private. Re-run `python3 scripts/traffic.py` to refresh the graphs.

## Try a request

```bash
curl -i -H 'Content-Type: application/json' -d '{"treatment":"crowns"}' http://localhost:8000/plans
curl http://localhost:8000/plans
docker compose logs --tail=10 app
```

A valid plan returns 201. Crowns, implants and bonding are accepted in lowercase. An empty object returns 400 and /missing returns 404. The traffic script expects 120 successful reads, 60 inserts and 24 intentional errors. Unexpected response codes fail the run.

## Delivery and monitoring

GitHub Actions tests and builds the API, then starts a temporary Compose deployment. Prometheus scrapes app:8000 every five seconds. Grafana shows request rate, mean response time and error rate. The workflow checks these queries, takes browser screenshots, recreates the app and checks for all 60 records. Open a completed run and download deployment-evidence for the logs and PNGs. The CI runner shuts down after the job.

## Stop and troubleshoot

Use `docker compose ps` to check services and `docker compose logs app` for JSON request logs. If a dashboard is empty, check the Prometheus target and generate traffic again. Stop with `docker compose down` to retain the named volumes. Stop your Codespace separately if using one.

ChatGPT and Claude helped explain concepts such as Prometheus’s rate() function, debug errors and review drafts. ChatGPT also helped write the code, tests, deployment files and report.
