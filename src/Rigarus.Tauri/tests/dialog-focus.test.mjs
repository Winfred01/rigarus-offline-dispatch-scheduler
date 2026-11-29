import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
const code = stripTypeScriptTypes(
  readFileSync(new URL("../src/dialog-focus.ts", import.meta.url), "utf8"),
);
const { modalTabTarget } = await import(
  `data:text/javascript;base64,${Buffer.from(code).toString("base64")}`
);
test("a heading or lost focus enters the correct modal boundary", () => {
  for (const active of [-1, 7]) {
    assert.equal(modalTabTarget(active, 4, false), 0);
    assert.equal(modalTabTarget(active, 4, true), 3);
  }
});
test("Tab and reverse Tab wrap without an intermediate body focus", () => {
  assert.equal(modalTabTarget(3, 4, false), 0);
  assert.equal(modalTabTarget(0, 4, true), 3);
  assert.equal(modalTabTarget(0, 1, false), 0);
  assert.equal(modalTabTarget(0, 1, true), 0);
});
test("interior controls retain native ordering in both directions", () => {
  for (const active of [1, 2])
    for (const backwards of [true, false])
      assert.equal(modalTabTarget(active, 4, backwards), undefined);
});
test("no available controls cannot produce an invalid focus index", () => {
  assert.equal(modalTabTarget(-1, 0, true), undefined);
  assert.equal(modalTabTarget(-1, 0, false), undefined);
});
