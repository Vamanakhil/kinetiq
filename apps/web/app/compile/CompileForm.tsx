"use client"

import { useEffect, useRef, useState } from "react"

const FALLBACK_FORMATS = [
  {
    slug: "terminal_trick",
    name: "Terminal Trick",
    category: "demo",
    tagline: "one command changes everything",
  },
  {
    slug: "open_source_radar",
    name: "Open Source Radar",
    category: "showcase",
    tagline: "a project worth your time",
  },
  {
    slug: "under_the_hood",
    name: "Under The Hood",
    category: "explainer",
    tagline: "the magic, explained",
  },
  { slug: "build_log", name: "Build Log", category: "story", tagline: "built in a weekend" },
]

const SAMPLES = ["zoxide", "ripgrep", "tmux", "fzf", "btop"]

type Format = { slug: string; name: string; category: string; tagline: string }

type Job = {
  id: string
  status: string
  stage: string
  progress?: string[]
  error: string | null
  output: {
    video?: string
    thumbnail?: string
    captions?: string
    report?: string
    ir?: string
    fact_pack?: string
    duration?: number
    research?: {
      enriched: boolean
      repo?: string | null
      stars?: number
      verified_commands?: string[]
      hn_points?: number
      news?: number
      sources?: number
    }
  }
  report?: { qa?: { technical: { name: string; passed: boolean }[]; voice: { passed: boolean } } }
}

const EVENT_LABELS: Record<string, string> = {
  research: "Starting research…",
  searching_github: "Searching GitHub…",
  github_found: "Found repo on GitHub",
  github_failed: "GitHub search unavailable",
  fetching_readme: "Fetching README…",
  readme_found: "README parsed",
  readme_failed: "README unavailable",
  searching_hn: "Searching Hacker News…",
  hn_found: "Found Hacker News story",
  hn_failed: "Hacker News unavailable",
  searching_news: "Searching news headlines…",
  news_found: "News headlines found",
  news_failed: "News unavailable",
  scraping_sources: "Scraping your sources…",
  sources_found: "Sources parsed",
  sources_failed: "Source scraping unavailable",
  research_done: "Research complete",
}

function progressLine(event: string): string {
  if (event.startsWith("github_found:"))
    return `Found ${event.slice("github_found:".length)} on GitHub`
  if (event.startsWith("news_found:")) {
    const n = event.slice("news_found:".length)
    return `${n} news ${n === "1" ? "headline" : "headlines"}`
  }
  if (event.startsWith("sources_found:")) {
    const n = event.slice("sources_found:".length)
    return `${n} source${n === "1" ? "" : "s"} parsed`
  }
  if (event.startsWith("research-failed")) return "Research unavailable — compiling offline"
  if (event.startsWith("research")) return "Researching across the internet…"
  if (event.startsWith("github")) return "Looking on GitHub…"
  if (event.startsWith("news")) return "Scanning the news…"
  if (event.startsWith("hn")) return "Checking Hacker News…"
  if (event.startsWith("readme")) return "Reading the README…"
  if (event.startsWith("source")) return "Parsing your sources…"
  if (event.startsWith("scraping")) return "Scraping your sources…"
  return EVENT_LABELS[event] ?? event.replaceAll("_", " ")
}

function apiBase() {
  if (process.env.NEXT_PUBLIC_API_URL) return process.env.NEXT_PUBLIC_API_URL
  if (typeof window !== "undefined") return `http://${window.location.hostname}:8001`
  return "http://localhost:8001"
}

export function CompileForm() {
  const [topic, setTopic] = useState("zoxide")
  const [format, setFormat] = useState("terminal_trick")
  const [formats, setFormats] = useState<Format[]>(FALLBACK_FORMATS)
  const [sources, setSources] = useState("")
  const [duration, setDuration] = useState(20)
  const [enrich, setEnrich] = useState(true)
  const [job, setJob] = useState<Job | null>(null)
  const [busy, setBusy] = useState(false)
  const [apiError, setApiError] = useState<string | null>(null)
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null)
  const feedRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    fetch(`${apiBase()}/api/compile/formats`)
      .then((r) => (r.ok ? (r.json() as Promise<Format[]>) : null))
      .then((list) => {
        if (list?.length) setFormats(list)
      })
      .catch(() => {
        /* keep fallback formats */
      })
  }, [])

  useEffect(() => {
    return () => {
      if (pollRef.current) clearInterval(pollRef.current)
    }
  }, [])

  // biome-ignore lint/correctness/useExhaustiveDependencies: re-scroll only when a new progress line arrives
  useEffect(() => {
    if (feedRef.current) {
      feedRef.current.scrollTop = feedRef.current.scrollHeight
    }
  }, [job?.progress?.length])

  function clearPoll() {
    if (pollRef.current) {
      clearInterval(pollRef.current)
      pollRef.current = null
    }
  }

  function parseSources(raw: string): string[] {
    return raw
      .split(/[\n,]/)
      .map((s) => s.trim())
      .filter((s) => s.length > 0)
  }

  async function run() {
    clearPoll()
    setJob(null)
    setApiError(null)
    setBusy(true)
    const body = {
      topic,
      format,
      duration,
      enrich,
      sources: parseSources(sources),
    }
    try {
      const res = await fetch(`${apiBase()}/api/compile`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      })
      if (!res.ok) {
        setApiError(`API returned ${res.status} — ${await res.text()}`)
        setBusy(false)
        return
      }
      const created = (await res.json()) as Job
      setJob(created)
      pollRef.current = setInterval(async () => {
        try {
          const next = (await fetch(`${apiBase()}/api/compile/${created.id}`).then((r) =>
            r.json(),
          )) as Job
          setJob(next)
          if (next.status === "done" || next.status === "failed") {
            clearPoll()
            setBusy(false)
          }
        } catch {
          clearPoll()
          setBusy(false)
          setApiError("Lost connection to the API while compiling.")
        }
      }, 1500)
    } catch {
      setBusy(false)
      setApiError(`Cannot reach the Kinetiq API at ${apiBase()}. Is it running?`)
    }
  }

  const stage = job?.stage ?? "queued"
  const done = job?.status === "done"
  const failed = job?.status === "failed"
  const qa = job?.report?.qa
  const feed = job?.progress ?? []
  const researching = !done && !failed && feed.some((e) => e.startsWith("research"))

  return (
    <div className="flex flex-col gap-8">
      <div className="flex flex-col gap-4">
        <label className="flex flex-col gap-2">
          <span className="font-mono text-xs tracking-widest text-zinc-500 uppercase">
            Topic / tool / repo
          </span>
          <input
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            className="rounded-lg border border-zinc-800 bg-zinc-950 px-4 py-3 font-mono text-lg text-zinc-100 outline-none focus:border-cyan-500/60"
            placeholder="e.g. zoxide, ripgrep, ajeetdsouza/zoxide"
          />
        </label>

        <div className="flex flex-col gap-2">
          <span className="font-mono text-xs tracking-widest text-zinc-500 uppercase">Format</span>
          <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
            {formats.map((f) => (
              <button
                key={f.slug}
                type="button"
                onClick={() => setFormat(f.slug)}
                className={`rounded-lg border p-3 text-left transition ${
                  format === f.slug
                    ? "border-cyan-500/60 bg-cyan-500/10"
                    : "border-zinc-800 bg-zinc-950 hover:border-zinc-700"
                }`}
              >
                <div className="text-[10px] font-mono tracking-widest text-zinc-600 uppercase">
                  {f.category}
                </div>
                <div className="text-sm font-semibold text-zinc-100">{f.name}</div>
                <div className="mt-1 text-xs text-zinc-500">{f.tagline}</div>
              </button>
            ))}
          </div>
        </div>

        <label className="flex flex-col gap-2">
          <span className="font-mono text-xs tracking-widest text-zinc-500 uppercase">
            Sources (optional) — GitHub repo, article, or website URLs
          </span>
          <input
            value={sources}
            onChange={(e) => setSources(e.target.value)}
            className="rounded-lg border border-zinc-800 bg-zinc-950 px-4 py-3 font-mono text-sm text-zinc-100 outline-none focus:border-cyan-500/60"
            placeholder="https://github.com/ajeetdsouza/zoxide, https://example.com/blog/why-zoxide"
          />
        </label>

        <label className="flex flex-col gap-2">
          <span className="font-mono text-xs tracking-widest text-zinc-500 uppercase">
            Target duration — {duration}s
          </span>
          <input
            type="range"
            min={10}
            max={60}
            value={duration}
            onChange={(e) => setDuration(Number(e.target.value))}
            className="accent-cyan-400"
          />
        </label>

        <label className="flex items-center gap-3 rounded-lg border border-zinc-800 bg-zinc-950 px-4 py-3">
          <input
            type="checkbox"
            checked={enrich}
            onChange={(e) => setEnrich(e.target.checked)}
            className="h-4 w-4 accent-cyan-400"
          />
          <div className="flex flex-col">
            <span className="text-sm font-semibold text-zinc-100">Enrich with live data</span>
            <span className="text-xs text-zinc-500">
              GitHub stars · repo description · Hacker News · news headlines · verified command ·
              merits &amp; alternatives
            </span>
          </div>
        </label>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={run}
            disabled={busy || !topic.trim()}
            className="rounded-lg bg-cyan-400 px-6 py-3 font-mono font-semibold text-zinc-950 transition hover:bg-cyan-300 disabled:cursor-not-allowed disabled:opacity-40"
          >
            {busy ? "compiling…" : "compile video"}
          </button>
          <span className="font-mono text-xs text-zinc-600">samples:</span>
          {SAMPLES.map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => setTopic(s)}
              className="rounded-full border border-zinc-800 px-3 py-1 font-mono text-xs text-zinc-400 hover:border-cyan-500/50 hover:text-cyan-300"
            >
              {s}
            </button>
          ))}
        </div>
      </div>

      {apiError && (
        <div className="flex flex-col gap-2 rounded-lg border border-red-500/40 bg-red-500/10 p-4">
          <div className="font-mono text-sm text-red-400">{apiError}</div>
          <button
            type="button"
            onClick={() => {
              setApiError(null)
              run()
            }}
            className="self-start rounded border border-red-500/40 px-3 py-1 font-mono text-xs text-red-300 hover:bg-red-500/10"
          >
            retry
          </button>
        </div>
      )}

      {job && (
        <div className="flex flex-col gap-4 rounded-xl border border-zinc-800 bg-zinc-950 p-6">
          <div className="flex items-center justify-between font-mono text-xs text-zinc-500">
            <span>job {job.id.slice(0, 8)}</span>
            <span className={failed ? "text-red-400" : done ? "text-emerald-400" : "text-cyan-300"}>
              {failed ? "failed" : done ? "done" : `running · ${stage}`}
            </span>
          </div>

          {!done && !failed && (
            <div className="h-1 w-full overflow-hidden rounded-full bg-zinc-800">
              <div className="h-full bg-cyan-400 transition-all" style={{ width: "55%" }} />
            </div>
          )}

          {researching && (
            <div
              ref={feedRef}
              className="flex max-h-40 flex-col gap-1 overflow-y-auto rounded-lg border border-cyan-500/20 bg-black/40 p-3 font-mono text-xs"
            >
              <div className="tracking-widest text-zinc-500 uppercase">
                live research · scanning the internet
              </div>
              {feed.map((e) => (
                <div key={e} className="flex items-center gap-2">
                  <span className="text-cyan-400">▸</span>
                  <span className={e === feed[feed.length - 1] ? "text-cyan-200" : "text-zinc-400"}>
                    {progressLine(e)}
                  </span>
                </div>
              ))}
            </div>
          )}

          {failed && (
            <div className="rounded bg-red-500/10 p-3 text-sm text-red-400">{job.error}</div>
          )}

          {done && job.output.video && (
            <div className="flex flex-col gap-4 sm:flex-row">
              <video
                controls
                playsInline
                src={`${apiBase()}${job.output.video}`}
                className="aspect-[9/16] h-[420px] rounded-lg border border-zinc-800 bg-black"
              >
                <track kind="captions" src={`${apiBase()}${job.output.captions}`} srcLang="en" />
              </video>
              <div className="flex flex-1 flex-col justify-between gap-4">
                <div>
                  <h2 className="text-xl font-semibold text-zinc-100">
                    {job.output.duration ? `${job.output.duration.toFixed(1)}s` : ""} · {topic}
                  </h2>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <a
                      href={`${apiBase()}${job.output.video}`}
                      download
                      className="rounded bg-cyan-400 px-4 py-2 font-mono text-sm font-semibold text-zinc-950 hover:bg-cyan-300"
                    >
                      download video
                    </a>
                    <a
                      href={`${apiBase()}${job.output.captions}`}
                      download
                      className="rounded border border-zinc-700 px-4 py-2 font-mono text-sm text-zinc-300 hover:border-cyan-500/50"
                    >
                      captions.srt
                    </a>
                    <a
                      href={`${apiBase()}${job.output.report}`}
                      className="rounded border border-zinc-700 px-4 py-2 font-mono text-sm text-zinc-300 hover:border-cyan-500/50"
                    >
                      report.json
                    </a>
                    <a
                      href={`${apiBase()}${job.output.fact_pack}`}
                      className="rounded border border-zinc-700 px-4 py-2 font-mono text-sm text-zinc-300 hover:border-cyan-500/50"
                    >
                      factpack.json
                    </a>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-2 font-mono text-xs">
                  {qa?.technical?.map((c) => (
                    <div key={c.name} className="flex items-center gap-2 text-zinc-400">
                      <span className={c.passed ? "text-emerald-400" : "text-red-400"}>
                        {c.passed ? "✓" : "✗"}
                      </span>
                      {c.name}
                    </div>
                  ))}
                  <div className="flex items-center gap-2 text-zinc-400">
                    <span className={qa?.voice?.passed ? "text-emerald-400" : "text-red-400"}>
                      {qa?.voice?.passed ? "✓" : "✗"}
                    </span>
                    voice_budget
                  </div>
                </div>

                {job.output.research && (
                  <div className="flex flex-col gap-2 rounded-lg border border-zinc-800 bg-black/40 p-3 font-mono text-xs">
                    <div className="flex items-center justify-between text-zinc-500">
                      <span className="tracking-widest uppercase">live research</span>
                      <span className="text-emerald-400">
                        {job.output.research.enriched ? "enriched" : "offline"}
                      </span>
                    </div>
                    {job.output.research.enriched && (
                      <div className="flex flex-wrap gap-x-4 gap-y-1 text-zinc-300">
                        {job.output.research.repo && (
                          <span>
                            <span className="text-zinc-500">repo</span> {job.output.research.repo}
                          </span>
                        )}
                        {typeof job.output.research.stars === "number" &&
                          job.output.research.stars > 0 && (
                            <span>
                              <span className="text-zinc-500">stars</span>{" "}
                              {job.output.research.stars.toLocaleString()}
                            </span>
                          )}
                        {job.output.research.verified_commands?.map((c) => (
                          <span key={c}>
                            <span className="text-zinc-500">verified</span> {c}
                          </span>
                        ))}
                        {typeof job.output.research.hn_points === "number" &&
                          job.output.research.hn_points > 0 && (
                            <span>
                              <span className="text-zinc-500">hn</span>{" "}
                              {job.output.research.hn_points} pts
                            </span>
                          )}
                        <span>
                          <span className="text-zinc-500">sources</span>{" "}
                          {job.output.research.sources ?? 0}
                        </span>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
