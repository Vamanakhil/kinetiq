/** Terminal capture job — compiles a VHS tape from a Content IR terminal_demo section. */

export interface TerminalCaptureData {
  tapePath: string // .tape file to render
  outputPath: string // destination MP4
  command: string
  duration: number
}

export async function terminalCaptureJob(job: {
  data: Record<string, unknown>
}): Promise<{ output: string }> {
  const data = job.data as unknown as TerminalCaptureData
  // Phase 1: shell out to `vhs` deterministically:
  //   vhs <tapePath>   →  renders GIF/MP4 (format from the tape's Output directive)
  console.log(`[terminal_capture] rendering ${data.tapePath} -> ${data.outputPath}`)
  // await $`vhs ${data.tapePath}`;   // wired in Phase 1
  return { output: data.outputPath }
}
