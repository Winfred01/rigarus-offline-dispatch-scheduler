import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import {
  scheduleRecords,
  searchTarget,
  searchType,
  latestSearch,
} from "../src/search-records.ts";
const backend = new URL("../../Rigarus.Backend/", import.meta.url);
const wire = JSON.parse(
  execFileSync(
    fileURLToPath(new URL(".venv/Scripts/python.exe", backend)),
    ["tests/search_fixture.py"],
    {
      cwd: fileURLToPath(backend),
      timeout: 45000,
      maxBuffer: 1048576,
      windowsHide: true,
    },
  ).toString("utf8"),
);

test("real SQLite equal integers keep type, date, revision and notes in search/Locate", () => {
  const rows = scheduleRecords(wire, "");
  assert.equal(rows.length, 2);
  assert.notEqual(rows[0].key, rows[1].key);
  assert.deepEqual(
    rows.map((r) => searchTarget(r)),
    [
      { id: 1, record_kind: "FullDayDraft", date: "2026-11-23", revision: 1 },
      { id: 1, record_kind: "LegacyHalfDay", date: "2026-11-24", revision: 1 },
    ],
  );
  assert.match(rows[0].title, /Full Day/);
  assert.match(rows[1].title, /PM/);
  assert.match(rows[0].summary, /Synthetic daily note/);
  assert.ok(
    rows.every((r) => !r.summary.includes("Actual staffing not assigned")),
  );
});
test("combined and per-kind filters retain master and typed namespaces", () => {
  const rows = scheduleRecords(wire, "");
  assert.equal(rows.filter((r) => searchType(r, "Schedule")).length, 2);
  assert.equal(
    rows.filter((r) => searchType(r, "Full Day Schedule"))[0].recordKind,
    "FullDayDraft",
  );
  assert.equal(
    rows.filter((r) => searchType(r, "Legacy AM/PM Schedule"))[0].recordKind,
    "LegacyHalfDay",
  );
  assert.equal(searchType({ type: "Person" }, "Person"), true);
  assert.equal(rows.filter((r) => searchType(r, "Person")).length, 0);
});
test("wrong query/profile/flags, duplicate IDs and missing revisions fail closed", () => {
  for (const patch of [
    { term: "old" },
    { database_identity: "wrong" },
    { publishable: true },
    { readonly: false },
    { validation_status: "Passed" },
    { records: [wire.records[0], wire.records[0]] },
    { records: [{ ...wire.records[0], revision: 0 }] },
  ])
    assert.throws(() => scheduleRecords({ ...wire, ...patch }, ""));
  for (const patch of [
    { recordKind: undefined },
    { revision: 0 },
    { date: undefined },
    { recordKind: "Proposal" },
  ])
    assert.throws(() =>
      searchTarget({ ...scheduleRecords(wire, "")[0], ...patch }),
    );
});
const tick = () => new Promise((resolve) => setImmediate(resolve));
function harness() {
  let next = 0;
  const tasks = new Map(),
    calls = [],
    states = [];
  const reader = latestSearch(
    (term) =>
      new Promise((resolve, reject) => calls.push({ term, resolve, reject })),
    (s) => states.push(s),
    {
      schedule: (run) => {
        tasks.set(++next, run);
        return next;
      },
      cancel: (id) => tasks.delete(id),
    },
  );
  return {
    reader,
    calls,
    states,
    fire() {
      const work = [...tasks.values()];
      tasks.clear();
      for (const run of work) run();
    },
  };
}
test("query debounce, single physical read and latest-only queue reject late results", async () => {
  const h = harness();
  h.reader.search("A");
  h.reader.search("AB");
  h.fire();
  await tick();
  assert.deepEqual(
    h.calls.map((c) => c.term),
    ["AB"],
  );
  h.reader.search("old");
  h.fire();
  h.reader.search("new");
  h.fire();
  await tick();
  assert.equal(h.calls.length, 1);
  h.calls[0].resolve("old-response");
  await tick();
  assert.deepEqual(
    h.calls.map((c) => c.term),
    ["AB", "new"],
  );
  assert.ok(!h.states.some((s) => s.value === "old-response"));
  h.calls[1].resolve("right-response");
  await tick();
  assert.equal(h.states.at(-1).value, "right-response");
});
test("close and reopen cannot publish a previous success/error", async () => {
  const h = harness();
  h.reader.search("first");
  h.fire();
  await tick();
  h.reader.close();
  h.reader.search("second");
  h.fire();
  h.calls[0].reject(Error("late error"));
  await tick();
  assert.equal(h.calls[1].term, "second");
  assert.ok(!h.states.some((s) => s.error));
  h.reader.close();
  h.calls[1].resolve("late success");
  await tick();
  assert.ok(!h.states.some((s) => s.value));
});
test("current error is visible and same-query retry remains possible", async () => {
  const h = harness();
  h.reader.search("query");
  h.fire();
  await tick();
  h.calls[0].reject(Error("busy"));
  await tick();
  assert.match(h.states.at(-1).error, /busy/);
  h.reader.search("query");
  h.fire();
  await tick();
  h.calls[1].resolve(wire);
  await tick();
  assert.equal(h.states.at(-1).value, wire);
});
