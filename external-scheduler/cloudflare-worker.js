const OWNER = "macchi1014-oss";
const REPOSITORY = "boat-race-auto";
const API_VERSION = "2022-11-28";

async function dispatchWorkflow(workflowFile, env, scheduledTime) {
  if (!env.GITHUB_TOKEN) {
    throw new Error("Missing GITHUB_TOKEN secret");
  }

  const endpoint =
    `https://api.github.com/repos/${OWNER}/${REPOSITORY}/actions/workflows/${workflowFile}/dispatches`;

  const response = await fetch(endpoint, {
    method: "POST",
    headers: {
      "Accept": "application/vnd.github+json",
      "Authorization": `Bearer ${env.GITHUB_TOKEN}`,
      "X-GitHub-Api-Version": API_VERSION,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ ref: "main" }),
  });

  if (!response.ok) {
    const detail = (await response.text()).slice(0, 500);
    throw new Error(
      `GitHub dispatch failed for ${workflowFile}: HTTP ${response.status} ${detail}`
    );
  }

  console.log(JSON.stringify({
    event: "workflow_dispatch_sent",
    workflow: workflowFile,
    scheduled_time: new Date(scheduledTime).toISOString(),
    status: response.status,
  }));
}

export default {
  async scheduled(controller, env, ctx) {
    // Cloudflare Cron Triggers use UTC.
    // Run the full prediction/research pipeline every 15 minutes.
    // Run the lightweight near-deadline capture every 5 minutes.
    const jobs = [];

    if (controller.cron === "*/15 * * * *") {
      jobs.push(dispatchWorkflow("main.yml", env, controller.scheduledTime));
    }

    if (
      controller.cron === "*/5 * * * *" ||
      controller.cron === "*/15 * * * *"
    ) {
      jobs.push(
        dispatchWorkflow(
          "near-deadline-snapshot.yml",
          env,
          controller.scheduledTime
        )
      );
    }

    await Promise.all(jobs);
  },
};
