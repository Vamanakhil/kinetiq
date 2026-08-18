import type { Section } from "@kinetiq/content-ir"
import { AbsoluteFill } from "remotion"

/** Brand-consistent motion components composed from Content IR sections. */

export function SectionRenderer({ section }: { section: Section }) {
  switch (section.type) {
    case "terminal_demo":
      return <TerminalDemo command={section.command ?? ""} />
    case "explanation":
      return <Explanation text={section.text ?? ""} />
    case "project_card":
      return <ProjectCard repository={section.repository ?? ""} />
    case "stat":
      return <Stat value={section.value ?? ""} label={section.label ?? ""} />
    case "callout":
      return <Callout text={section.text ?? ""} tone={section.tone ?? "note"} />
    case "cta":
      return <CTA text={section.text ?? ""} target={section.target ?? "channel"} />
    case "diagram":
    case "browser_shot":
      // handled by diagram/playwright renderers in media-worker
      return <AbsoluteFill />
    default:
      return <AbsoluteFill />
  }
}

function TerminalDemo({ command }: { command: string }) {
  return (
    <AbsoluteFill className="bg-zinc-950 p-12 font-mono">
      <div className="rounded-lg border border-zinc-800 bg-black p-6 text-cyan-300">
        <span className="text-zinc-500">$ </span>
        {command}
      </div>
    </AbsoluteFill>
  )
}

function Explanation({ text }: { text: string }) {
  return (
    <AbsoluteFill className="flex items-center justify-center bg-zinc-950 p-14">
      <p className="text-center text-3xl font-semibold text-zinc-100">{text}</p>
    </AbsoluteFill>
  )
}

function ProjectCard({ repository }: { repository: string }) {
  return (
    <AbsoluteFill className="flex items-center justify-center bg-zinc-950 p-12">
      <div className="rounded-2xl border border-cyan-500/30 bg-zinc-900 p-8">
        <p className="font-mono text-lg text-cyan-300">gh repo</p>
        <p className="mt-2 text-3xl font-bold text-zinc-100">{repository}</p>
      </div>
    </AbsoluteFill>
  )
}

function Stat({ value, label }: { value: string; label: string }) {
  return (
    <AbsoluteFill className="flex items-center justify-center bg-zinc-950">
      <div className="text-center">
        <p className="text-6xl font-black text-cyan-300">{value}</p>
        <p className="mt-3 text-xl text-zinc-400">{label}</p>
      </div>
    </AbsoluteFill>
  )
}

function Callout({ text, tone }: { text: string; tone: string }) {
  const color = tone === "warning" ? "text-amber-300" : "text-cyan-300"
  return (
    <AbsoluteFill className="flex items-center justify-center bg-zinc-950 p-12">
      <div className={`rounded-lg border border-zinc-700 p-6 text-2xl ${color}`}>{text}</div>
    </AbsoluteFill>
  )
}

function CTA({ text, target }: { text: string; target: string }) {
  return (
    <AbsoluteFill className="flex flex-col items-center justify-center gap-4 bg-zinc-950">
      <p className="text-center text-2xl font-semibold text-zinc-100">{text}</p>
      <p className="font-mono text-sm text-zinc-500">{target.toUpperCase()}</p>
    </AbsoluteFill>
  )
}
