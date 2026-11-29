import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
const code = stripTypeScriptTypes(
  readFileSync(
    new URL("../src/daily-evidence-fields.ts", import.meta.url),
    "utf8",
  ),
);
const { evidenceFor, evidenceText } = await import(
  `data:text/javascript;base64,${Buffer.from(code).toString("base64")}`
);
const days = ["2026-12-31", "2027-01-01", "2027-01-02"];
let real;
test("actual Python projection binds dates, source UUID and daily/legacy revisions", () => {
  const backend = new URL("../../Rigarus.Backend/", import.meta.url);
  real = JSON.parse(
    execFileSync(
      fileURLToPath(new URL(".venv/Scripts/python.exe", backend)),
      ["tests/desktop_daily_fixture.py"],
      {
        cwd: fileURLToPath(backend),
        timeout: 45000,
        maxBuffer: 131072,
        windowsHide: true,
      },
    ).toString("utf8"),
  ).value;
  assert.equal(evidenceFor(real, "Crew", real.entity_id, days), real);
  assert.equal(real.entries[0].state, "Working");
  assert.equal(real.entries[0].revision, 1);
  assert.equal(real.entries[0].legacy_am.state, "Working");
  assert.equal(real.entries[0].legacy_pm.state, "Working");
  assert.equal(real.entries[1].state, "Unknown");
});
test("invalid context, source identity, flags or incomplete dates fail closed", () => {
  for (const patch of [
    { database_identity: "bad" },
    { scope: "Employee" },
    { entity_id: 0 },
    { start_date: days[1] },
    { readonly: false },
    { publishable: true },
    { applyable: true },
    { validation_status: "Passed" },
    { entries: [] },
    { entries: [real.entries[0], real.entries[0], real.entries[2]] },
  ])
    assert.throws(() =>
      evidenceFor({ ...real, ...patch }, "Crew", real.entity_id, days),
    );
});
test("two positive half-days cannot certify a missing or stale daily assertion", () => {
  for (const patch of [
    { source: "NoDailyEvidence" },
    { review_status: "Stale" },
    { recorded_state: null },
  ]) {
    const value = structuredClone(real);
    Object.assign(value.entries[0], patch);
    assert.throws(() => evidenceFor(value, "Crew", real.entity_id, days));
  }
});
test("known negatives and unknowns remain labelled; missing evidence is never available", () => {
  assert.equal(evidenceText(null), "Not recorded / Unknown");
  assert.equal(evidenceText("Unknown"), "Not recorded / Unknown");
  assert.equal(evidenceText("NotWorking"), "Not Working");
  assert.equal(evidenceText("Unavailable"), "Unavailable");
  const value = structuredClone(real);
  value.entries[0].state = "NotWorking";
  value.entries[0].recorded_state = "NotWorking";
  value.entries[0].known_blocked = true;
  assert.equal(
    evidenceFor(value, "Crew", value.entity_id, days).entries[0].known_blocked,
    true,
  );
  value.entries[0].known_blocked = false;
  assert.throws(() => evidenceFor(value, "Crew", value.entity_id, days));
});
test("read-only projection does not modify source fields when switching scope/date checks", () => {
  const before = structuredClone(real);
  evidenceFor(real, "Crew", real.entity_id, days);
  assert.throws(() => evidenceFor(real, "Project", real.entity_id, days));
  assert.throws(() => evidenceFor(real, "Crew", real.entity_id, [days[1]]));
  assert.deepEqual(real, before);
});
