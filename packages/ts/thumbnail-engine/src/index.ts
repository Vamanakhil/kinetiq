/** Deterministic thumbnail spec — AI chooses the elements, a renderer builds them. */

export type Composition = "terminal-focus" | "stat-focus" | "question-focus" | "project-focus"

export interface ThumbnailSpec {
  headline: string
  subline?: string
  command?: string
  statValue?: string
  statLabel?: string
  repository?: string
  composition: Composition
  contrast: "high" | "soft"
  accent: string // hex color
}

export interface BrandThumbnailTheme {
  background: string
  foreground: string
  accent: string
  fontFamily: string
}

/**
 * Build a thumbnail spec from Content IR — the AI fills in headline/composition/contrast,
 * the deterministic renderer produces the final PNG for brand consistency.
 */
export function thumbnailFromIR(
  topic: string,
  hookText: string,
  sections: {
    type: string
    command?: string
    repository?: string
    value?: string
    label?: string
  }[],
  theme: BrandThumbnailTheme,
): ThumbnailSpec {
  const demo = sections.find((s) => s.type === "terminal_demo")
  const stat = sections.find((s) => s.type === "stat")
  const project = sections.find((s) => s.type === "project_card")

  const composition: Composition = demo
    ? "terminal-focus"
    : stat
      ? "stat-focus"
      : project
        ? "project-focus"
        : "question-focus"

  return {
    headline: hookText.length > 32 ? `${hookText.slice(0, 31)}…` : hookText,
    subline: topic,
    command: demo?.command,
    statValue: stat?.value,
    statLabel: stat?.label,
    repository: project?.repository,
    composition,
    contrast: "high",
    accent: theme.accent,
  }
}
