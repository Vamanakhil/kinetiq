/** Browser capture job — Playwright cinematic shots (repo → README → highlight → demo). */

import type { Page } from "playwright"

export interface BrowserShot {
  url: string
  action: "open" | "scroll_readme" | "highlight_stats" | "click_demo"
  outputPath: string
}

export async function browserCaptureJob(job: {
  data: Record<string, unknown>
}): Promise<{ shot: string }> {
  const data = job.data as unknown as { shot: BrowserShot }
  const { url, action, outputPath } = data.shot
  // Phase 4: launch chromium, navigate, perform cinematic action, screenshot region.
  console.log(`[browser_capture] ${action} ${url} -> ${outputPath}`)
  return { shot: outputPath }
}

// eslint-disable-next-line @typescript-eslint/no-unused-vars
function _screenshot(page: Page, outputPath: string) {
  return page.screenshot({ path: outputPath })
}
