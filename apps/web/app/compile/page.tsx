import { CompileForm } from "./CompileForm"

export const metadata = {
  title: "Compile — Kinetiq",
}

export default function CompilePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-4xl flex-col gap-8 px-6 py-12">
      <div>
        <p className="font-mono text-sm tracking-widest text-cyan-400 uppercase">
          Kinetiq · Video Compiler
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-zinc-100">
          Pick a topic. Get a video.
        </h1>
        <p className="mt-2 text-zinc-400">
          Deterministic pipeline, fully offline: script → Content IR → terminal demo (vhs) →
          narration (macOS TTS) → captions → 1080x1920 MP4. Then the technical QA reports what it
          verified.
        </p>
      </div>
      <CompileForm />
    </main>
  )
}
