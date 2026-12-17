# Opportunity Scout — Web Demo

Deployable web version of the Opportunity Scout prototype
(`../opportunity-scout/`), built for judges of the Dubai **Create AI Agents
Championship** (Best Youth AI Agent). English UI: enter a student profile,
get eligible opportunities ranked by score, blocked ones with the exact
reason and fix, this week's actions, and the single fix that unlocks the
most doors.

Zero dependencies — Python 3.10+ standard library only (`http.server`).
The matching logic and data are copied unchanged from the prototype
(`scout/matcher.py`, `scout/agent.py`, `scout/opportunities.json`):
10 real, verified opportunities, each linked to its official page.
Demo/sample profiles are labelled as such; deadlines change — always
confirm on the official page before applying.

## Run locally

```bash
cd opportunity-scout-web
python3 app.py                 # http://0.0.0.0:8080
PORT=80 python3 app.py         # custom port (root for <1024)
```

Endpoints: `GET /` demo page · `GET /healthz` · `POST /api/plan`
(JSON profile → JSON plan).

## Deploy to ECS (Alibaba Cloud, Hong Kong)

```bash
./deploy.sh root@<ecs-public-ip> 8080
```

Uploads this directory to `/opt/opportunity-scout-web`, installs
`opportunity-scout.service` (systemd, auto-restart, enabled at boot),
starts it, and health-checks `/healthz`.

Then open inbound **TCP 8080** in the ECS security group (or deploy with
port 80). Demo URL: `http://<ecs-public-ip>:8080`

No pip installs needed; Alibaba Cloud Linux 3 ships python3.
Logs: `journalctl -u opportunity-scout -f` on the instance.
