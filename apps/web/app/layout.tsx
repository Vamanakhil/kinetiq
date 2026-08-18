import type { Metadata } from "next"
import "./globals.css"

export const metadata: Metadata = {
  title: "Kinetiq",
  description:
    "An AI-native technical media engine. Research once. Demonstrate automatically. Explain beautifully. Publish everywhere. Learn from the audience.",
}

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
