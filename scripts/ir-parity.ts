/**
 * Content IR parity — TypeScript side. Validates the shared fixtures with
 * @kinetiq/content-ir. Invoked by scripts/check_ir_parity.py in CI.
 */
import { readdirSync, readFileSync } from "node:fs"
import { resolve } from "node:path"
import { parseContentIR, safeParseContentIR } from "@kinetiq/content-ir"

const fixtures = resolve("tests/fixtures/ir")
let errors = 0

for (const name of readdirSync(resolve(fixtures, "valid"))) {
  const raw = readFileSync(resolve(fixtures, "valid", name), "utf8")
  try {
    parseContentIR(JSON.parse(raw))
    console.log(`[ts ] ok    ${name}`)
  } catch (err) {
    console.error(`[ts ] FAIL  ${name}: ${(err as Error).message}`)
    errors++
  }
}

for (const name of readdirSync(resolve(fixtures, "invalid"))) {
  const raw = readFileSync(resolve(fixtures, "invalid", name), "utf8")
  if (safeParseContentIR(JSON.parse(raw)) !== null) {
    console.error(`[ts ] FAIL  ${name}: expected rejection, but it parsed`)
    errors++
  } else {
    console.log(`[ts ] ok    ${name} (rejected)`)
  }
}

process.exit(errors === 0 ? 0 : 1)
