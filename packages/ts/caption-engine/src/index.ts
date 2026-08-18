/** Word-timed kinetic caption timeline. */

export interface Word {
  text: string
  start: number // seconds
  end: number
}

export interface CaptionLine {
  words: Word[]
  start: number
  end: number
  index: number
}

/** Group word timestamps into display lines (max words per line) for kinetic captions. */
export function buildCaptionLines(words: Word[], maxWords = 3): CaptionLine[] {
  const lines: CaptionLine[] = []
  for (let i = 0; i < words.length; i += maxWords) {
    const chunk = words.slice(i, i + maxWords)
    lines.push({
      words: chunk,
      start: chunk[0]!.start,
      end: chunk[chunk.length - 1]!.end,
      index: lines.length,
    })
  }
  return lines
}

/** Resolve which caption line is active at time t (linear scan; fine for short reels). */
export function lineAt(lines: CaptionLine[], t: number): CaptionLine | null {
  for (const line of lines) {
    if (t >= line.start && t <= line.end) return line
  }
  return null
}

/** SRT export (safe-zone aware sizing left to the renderer). */
export function toSRT(lines: CaptionLine[]): string {
  const fmt = (s: number) => {
    const h = Math.floor(s / 3600)
    const m = Math.floor((s % 3600) / 60)
    const sec = s % 60
    const ms = Math.round((sec % 1) * 1000)
    const pad = (n: number, w = 2) => String(n).padStart(w, "0")
    return `${pad(h)}:${pad(m)}:${pad(Math.floor(sec))},${pad(ms, 3)}`
  }
  return lines
    .map(
      (l, i) =>
        `${i + 1}\n${fmt(l.start)} --> ${fmt(l.end)}\n${l.words.map((w) => w.text).join(" ")}`,
    )
    .join("\n\n")
}
