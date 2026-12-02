# Independent scheduler for Boat Race Auto

This optional Cloudflare Worker dispatches the existing GitHub Actions workflows independently of GitHub's own `schedule` event.

## What it runs

- Every 5 minutes (UTC): `.github/workflows/near-deadline-snapshot.yml`
- Every 15 minutes (UTC): `.github/workflows/main.yml`

The Worker only calls GitHub's workflow-dispatch API. It does not fetch race data, write repository files, or contain a GitHub token. The token is stored as a Cloudflare Worker secret named `GITHUB_TOKEN`.

Both workflows already support `workflow_dispatch`. Keep their existing GitHub schedules enabled as a fallback while testing the independent trigger.

## Required GitHub token

Create a fine-grained personal access token with:

- Resource owner: the owner of `macchi1014-oss/boat-race-auto`
- Repository access: only `boat-race-auto`
- Repository permissions: **Actions: Read and write**
- No Contents, Administration, or other permissions are needed for the workflow-dispatch endpoint.
- Set an expiration and rotate the token when it expires.

Never put the token in this repository, source code, a public Worker variable, or a chat message.

## Deploy

1. Create/sign in to a Cloudflare account and open **Workers & Pages**.
2. Create a Worker named `boat-race-auto-external-scheduler`.
3. Deploy the contents of `cloudflare-worker.js` as the Worker script.
4. In the Worker's **Settings → Variables and Secrets**, add a secret named `GITHUB_TOKEN` and paste the fine-grained token value.
5. Add both Cron Triggers:
   - `*/5 * * * *`
   - `*/15 * * * *`
6. Save/deploy the Worker.

Alternatively, use Wrangler from this directory:

```sh
npx wrangler deploy --config wrangler.toml
npx wrangler secret put GITHUB_TOKEN --config wrangler.toml
```

## Verify

- In Cloudflare: Worker → Settings → Triggers → Cron Triggers; inspect Cron Events / Workers Logs.
- In GitHub: Actions → Near Deadline Snapshot Capture and Boat Race Auto. The run event should be `workflow_dispatch`.
- Confirm the run cadence over at least 24 hours before treating the independent scheduler as reliable.
- Keep the native GitHub schedules enabled during the observation period. If duplicate runs become material, adjust them only after the independent scheduler has been verified.

## Operational notes

- Cloudflare Cron Triggers execute in UTC.
- Cron scheduling is not a hard real-time guarantee; monitor invocation logs and GitHub run history.
- The existing workflow concurrency groups remain responsible for serializing runs.
- The near-deadline capture remains research-only. It does not change live predictions.
- This Worker dispatches the full pipeline every 15 minutes, so watch for overlapping/queued runs and the existing 10-minute workflow timeout.
