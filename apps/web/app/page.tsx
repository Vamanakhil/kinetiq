export default function Home() {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col justify-center gap-6 px-6">
      <p className="font-mono text-sm tracking-widest text-cyan-400 uppercase">Kinetiq</p>
      <h1 className="text-4xl font-semibold tracking-tight">
        An AI-native technical media engine.
      </h1>
      <p className="text-zinc-400">
        Research once. Demonstrate automatically. Explain beautifully. Publish everywhere. Learn
        from the audience.
      </p>
      <div className="flex gap-2 font-mono text-xs text-zinc-500">
        <span className="rounded border border-zinc-800 px-2 py-1">Phase 0 — Brand</span>
        <span className="rounded border border-cyan-500/40 px-2 py-1 text-cyan-300">
          Phase 1 — Video compiler (north star)
        </span>
        <span className="rounded border border-zinc-800 px-2 py-1">Phase 2+ — Content brain</span>
      </div>
    </main>
  )
}
