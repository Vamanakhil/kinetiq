import { z } from "zod"

/** Content IR schema v1.0 — the compiler contract. Mirror of packages/py/kinetiq-sdk. */

export const audiences = [
  "linux-developers",
  "dev-tools-users",
  "backend-engineers",
  "general",
] as const
export const sectionTypes = [
  "cover",
  "terminal_demo",
  "explanation",
  "project_card",
  "browser_shot",
  "diagram",
  "stat",
  "callout",
  "cta",
  "merits",
  "alternatives",
] as const
export const voiceProviders = ["auto", "kokoro", "miso", "fish", "elevenlabs"] as const
export const platformProfiles = ["master", "youtube", "instagram", "tiktok"] as const

export const hookSchema = z.object({
  text: z.string().min(1),
  style: z.enum(["question", "stat", "paradox", "command", "stakes"]),
})

export const deliverySchema = z.object({
  energy: z.number().min(0).max(1),
  pause_after: z.number().min(0).default(0),
  emphasis: z.array(z.string()).default([]),
})

export const lineSchema = z.object({
  text: z.string().min(1),
  delivery: deliverySchema.optional(),
})

export const sectionSchema = z.object({
  type: z.enum(sectionTypes),
  duration: z.number().positive(),
  command: z.string().optional(),
  text: z.string().optional(),
  repository: z.string().optional(),
  url: z.string().optional(),
  action: z.string().optional(),
  kind: z.string().optional(),
  value: z.string().optional(),
  label: z.string().optional(),
  tone: z.string().optional(),
  target: z.string().optional(),
  options: z.record(z.unknown()).optional(),
  bullets: z.array(z.string()).optional(),
  unverified: z.boolean().default(false),
  voice: z.array(lineSchema).optional(),
})

export const voiceDirectiveSchema = z.object({
  style: z.enum(["confident_technical", "curious", "calm", "story"]),
  pace: z.number().min(0.8).max(1.3).default(1),
  provider: z.enum(voiceProviders).default("auto"),
  voice_id: z.string().optional(),
})

export const visualDirectiveSchema = z.object({
  theme: z.string().default("kinetiq_terminal_v1"),
  caption_style: z.string().default("kinetiq_captions_v1"),
  change_cadence: z.number().positive().default(2.6),
  transitions: z.enum(["cut", "fade", "slide"]).default("cut"),
  platform_profile: z.enum(platformProfiles).default("master"),
})

export const contentIRSchema = z.object({
  schema_version: z.literal("1.0"),
  id: z.string().min(1),
  topic: z.string().min(1),
  audience: z.enum(audiences),
  duration: z.number().positive(),
  hook: hookSchema,
  sections: z.array(sectionSchema).min(1),
  voice: voiceDirectiveSchema.default({ style: "confident_technical" }),
  visual: visualDirectiveSchema.default({}),
  fact_refs: z.array(z.string()).default([]),
  meta: z.record(z.unknown()).default({}),
})

export type ContentIR = z.infer<typeof contentIRSchema>
export type Hook = z.infer<typeof hookSchema>
export type Line = z.infer<typeof lineSchema>
export type Section = z.infer<typeof sectionSchema>
export type VoiceDirective = z.infer<typeof voiceDirectiveSchema>
export type VisualDirective = z.infer<typeof visualDirectiveSchema>

export function parseContentIR(input: unknown): ContentIR {
  return contentIRSchema.parse(input)
}

export function safeParseContentIR(input: unknown): ContentIR | null {
  const result = contentIRSchema.safeParse(input)
  return result.success ? result.data : null
}
