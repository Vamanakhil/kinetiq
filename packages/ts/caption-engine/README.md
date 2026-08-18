# @kinetiq/caption-engine

Word-timed **kinetic** captions (not a dump of an SRT). Words appear in sync with speech
timestamps from faster-whisper / Groq `whisper-large-v3`. Provides line grouping, active
line lookup, and SRT export. Platform-safe-zone layout is applied by the renderer per
`platform_profile`.