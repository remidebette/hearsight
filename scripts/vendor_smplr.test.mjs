// The pages' copy of smplr (hearsight/webui/vendor/smplr.min.js, made by scripts/vendor_smplr.mjs) is the smplr installed
// by npm: built again from node_modules/ it gives the same bytes, its licence notice is there, and it imports nothing
// (the player imports it as it is, for engine "smplr" only).
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { describe, expect, test } from "vitest";
import { build, licence, OUT, BUNDLE, LICENCE, NAMES } from "./vendor_smplr.mjs";

describe("the vendored smplr", () => {
  const kept = readFileSync(join(OUT, BUNDLE), "utf8");
  test("is the installed smplr, built as scripts/vendor_smplr.mjs builds it (else: npm run vendor)", async () => {
    const made = await build();
    expect(kept.split("\n")[0]).toBe(made.split("\n")[0]);
    expect(kept === made).toBe(true);
  });
  test("carries its licence notice beside it", () => {
    expect(readFileSync(join(OUT, LICENCE), "utf8")).toBe(licence());
    expect(licence()).toMatch(/"license": "MIT"/);
  });
  test("is one module with no imports, exporting what the player uses", async () => {
    expect(kept).not.toMatch(/(^|[;}\n])\s*import\s*[{*"'(]/);
    const m = await import(pathToFileURL(join(OUT, BUNDLE)).href);
    expect(Object.keys(m).sort()).toEqual([...NAMES].sort());
  });
});
