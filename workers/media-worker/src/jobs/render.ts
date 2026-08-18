/** Render job — Remotion composition + FFmpeg normalization into a 9:16 MP4. */

export interface RenderData {
  compositionId: string
  inputProps: Record<string, unknown>
  outputDir: string
  platformProfile: "master" | "youtube" | "instagram" | "tiktok"
}

export async function renderJob(job: { data: Record<string, unknown> }): Promise<{ mp4: string }> {
  const data = job.data as unknown as RenderData
  // Phase 1: bundle the motion-engine composition, render with Remotion, then normalize:
  //   npx remotion render <compositionId> out/raw.mp4
  //   ffmpeg -i out/raw.mp4 -af loudnorm -c:v libx264 -c:a aac -pix_fmt yuv420p out/final.mp4
  console.log(
    `[render] composition=${data.compositionId} profile=${data.platformProfile} -> ${data.outputDir}`,
  )
  return { mp4: `${data.outputDir}/final.mp4` }
}
