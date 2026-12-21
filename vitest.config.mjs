// Vitest for the browser code's tests (scripts/*.test.mjs; `npm test`, part of scripts/npm_test.py). Only scripts/
// is searched: out/ holds copies of the tree (scripts/mutation_test.py) whose tests are not ours to run. The cache goes
// to out/ too, so copies that share one node_modules do not write to the same place.
import { defineConfig } from "vitest/config";

export default defineConfig({
  cacheDir: "out/vite",
  test: {
    include: ["scripts/**/*.test.mjs"],
    passWithNoTests: true,
    // A test's time limit: Vitest's 5 s is too short for the guide pages' tests while the other quick checks run
    // beside them on a small machine (a cloud copy of 4 cores timed out on moves_variations)
    testTimeout: 60000,
    // The same for a test's setup (beforeEach: a guide page loaded in happy-dom; Vitest's 10 s was passed on
    // GitHub's runner with the other checks beside it)
    hookTimeout: 60000,
  },
});
