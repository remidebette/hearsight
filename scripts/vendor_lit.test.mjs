// The pages' copy of Lit (hearsight/webui/vendor/, made by scripts/vendor_lit.mjs) is the Lit installed by npm: built
// again from node_modules/ it gives the same bytes, its licence is Lit's, and it imports nothing (the pages load it as
// it is, through their import map).
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, test } from "vitest";
import { build, licence, OUT, BUNDLE, LICENCE } from "./vendor_lit.mjs";

describe("the vendored Lit", () => {
  const kept = readFileSync(join(OUT, BUNDLE), "utf8");
  test("is the installed Lit, built as scripts/vendor_lit.mjs builds it (else: npm run vendor)", async () => {
    const made = await build();
    expect(kept.split("\n")[0]).toBe(made.split("\n")[0]);   // the versions first, for a readable failure
    expect(kept === made).toBe(true);
  });
  test("carries Lit's licence beside it", () => {
    expect(readFileSync(join(OUT, LICENCE), "utf8")).toBe(licence());
    expect(licence()).toMatch(/BSD 3-Clause|Redistribution and use in source and binary forms/);
  });
  test("is one module with no imports, exporting what the elements use", async () => {
    expect(kept).not.toMatch(/(^|[;}\n])\s*import\s*[{*"'(]/);
    for (const name of ["LitElement", "html", "svg", "css", "render", "nothing", "unsafeCSS"]) expect(kept).toMatch(new RegExp(`\\bas ${name}\\b|\\b${name} as\\b|[{,]${name}[,}]`));
  });
});
