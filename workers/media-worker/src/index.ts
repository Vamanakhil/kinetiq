import { Worker } from "bullmq"
import { browserCaptureJob } from "./jobs/browser-capture"
import { renderJob } from "./jobs/render"
import { terminalCaptureJob } from "./jobs/terminal-capture"

const connection = { host: "localhost", port: 6379 }

const handlers: Record<string, (job: { data: Record<string, unknown> }) => Promise<unknown>> = {
  terminal_capture: terminalCaptureJob,
  browser_capture: browserCaptureJob,
  render: renderJob,
}

export function startMediaWorker() {
  for (const [name, handler] of Object.entries(handlers)) {
    const worker = new Worker(name, handler, { connection })
    worker.on("completed", (job) => console.log(`[${name}] completed ${job.id}`))
    worker.on("failed", (job, err) => console.error(`[${name}] failed ${job?.id}: ${err.message}`))
  }
  console.log("media-worker: listening on terminal_capture, browser_capture, render")
}

if (import.meta.main) {
  startMediaWorker()
}
