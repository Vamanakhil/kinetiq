/** BrandProfile — consumed by every renderer so all output shares one grammar. */

export interface BrandProfile {
  name: string
  logo: string
  primaryFont: string
  colors: string[]
  terminalTheme: string
  captionStyle: string
  watermark: {
    position: "bottom-right" | "bottom-left" | "top-right"
    platformExclusions: string[] // e.g. ["tiktok"]
  }
  voice: string // canonical narrator id
  soundSignature: string
  outroStyle: "compact_logo" | "full"
}

export type PlatformProfile = "master" | "youtube" | "instagram" | "tiktok"

/** Platform-specific render treatment (watermark/logo/safe zones). */
export interface RenderProfile {
  platform: PlatformProfile
  width: number
  height: number
  watermarkOverlay: boolean
  safeZoneInsets: { x: number; y: number }
}

export const DEFAULT_KINETIQ_BRAND: BrandProfile = {
  name: "Kinetiq",
  logo: "assets/logo.svg",
  primaryFont: "JetBrains Mono / Inter",
  colors: ["#0f1117", "#22d3ee", "#f472b6", "#f8fafc"],
  terminalTheme: "kinetiq_terminal_v1",
  captionStyle: "kinetiq_captions_v1",
  watermark: { position: "bottom-right", platformExclusions: ["tiktok"] },
  voice: "kinetiq-narrator",
  soundSignature: "assets/intro-stinger.wav",
  outroStyle: "compact_logo",
}

export const RENDER_PROFILES: Record<PlatformProfile, RenderProfile> = {
  master: {
    platform: "master",
    width: 1080,
    height: 1920,
    watermarkOverlay: true,
    safeZoneInsets: { x: 40, y: 120 },
  },
  youtube: {
    platform: "youtube",
    width: 1080,
    height: 1920,
    watermarkOverlay: true,
    safeZoneInsets: { x: 40, y: 140 },
  },
  instagram: {
    platform: "instagram",
    width: 1080,
    height: 1920,
    watermarkOverlay: true,
    safeZoneInsets: { x: 48, y: 160 },
  },
  tiktok: {
    platform: "tiktok",
    width: 1080,
    height: 1920,
    watermarkOverlay: false,
    safeZoneInsets: { x: 48, y: 220 },
  },
}

/** Apply watermark policy from brand + platform profile. */
export function shouldOverlayWatermark(brand: BrandProfile, profile: PlatformProfile): boolean {
  if (RENDER_PROFILES[profile].watermarkOverlay === false) return false
  return !brand.watermark.platformExclusions.includes(profile)
}
