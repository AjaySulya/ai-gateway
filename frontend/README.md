# AI Gateway admin console

The console is a Python [Reflex](https://reflex.dev) application. Its server calls the FastAPI Control API using `GATEWAY_URL`; the browser uses the console origin for Reflex events unless `REFLEX_API_URL` is explicitly set.

## Local development

```bash
cd frontend
python -m venv .venv
.venv\\Scripts\\Activate.ps1       # Windows PowerShell
# source .venv/bin/activate          # macOS/Linux
pip install -r requirements.txt
reflex run
```

Open http://localhost:3000. The gateway should be reachable at http://localhost:8000. The first run downloads Node/frontend dependencies.

## Configuration

| Variable | Default | Use |
|---|---|---|
| `GATEWAY_URL` | `http://localhost:8000` | Server-side FastAPI address for Control API and chat calls |
| `REFLEX_API_URL` | `http://localhost:8080` in development | Browser-reachable Reflex event API; in single-port production, localhost is rewritten to the console origin |
| `PORT` | Reflex defaults | Render public listener; production uses the same port for UI and events |

The Render Blueprint supplies `GATEWAY_URL` from the gateway service's public URL. Keep gateway credentials and provider secrets on the gateway service. Provider `credential_ref` values are environment-variable names, never secret values.

## Production / Render

The frontend Docker image uses Python 3.12, Node 22, and the pinned Reflex 0.10 runtime. It exports a production frontend during the image build, then runs Reflex production mode on `0.0.0.0:$PORT`. The Reflex app serves the SPA, event backend, and `/_health` from the same listener. Render's frontend health check is `/_health`.

Set `GATEWAY_URL` to a network-reachable gateway address. Set `REFLEX_API_URL` only for a split-origin frontend/backend deployment; it must be reachable from the user's browser, not just from the container.

## Features

- Sign in, bootstrap the first admin, and sign out.
- Create organizations, teams, projects, and agents.
- View usage totals, observed provider circuit state, rate-limit status, and effective policy.
- Create and edit providers and models, including enable/disable and priority. The backend still authorizes writes; provider secrets are configured on the gateway.
- Create policies at organization, team, project, and agent scopes.
- Issue and revoke project API keys. The full key is shown once and can be copied into the Playground.
- Send non-streaming Playground requests and inspect response status, latency, tokens, retry-after, errors, and raw JSON. Manually pasted keys are not verified against the selected project; the gateway derives the project from the key.
- Browse project-scoped, paginated request records, filter by status/time, and inspect safe metadata. Prompts, responses, and raw stored errors are excluded. The Playground response cannot link to a record because the chat API does not return a stable request ID.

## Limits

- Usage totals are all-time; recent request rows are paginated and do not store prompt/response bodies.
- Sessions live in Reflex state and are lost when the service restarts; gateway access tokens expire after eight hours.
- Playground responses are non-streaming.
- Circuit status is a snapshot of observed routing failures, not a live provider probe.
- Some edits may be denied by the gateway based on the signed-in user's permissions; those backend checks remain authoritative.
