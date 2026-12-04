import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const moduleUrl = (text) =>
  `data:text/javascript;base64,${Buffer.from(stripTypeScriptTypes(text)).toString("base64")}`;
const source = (name) =>
  readFileSync(new URL(`../src/${name}`, import.meta.url), "utf8");
const fields = moduleUrl(source("assignment-fields.ts"));
const editor = moduleUrl(
  source("day-editor-state.ts").replace(
    'from "./assignment-fields"',
    `from "${fields}"`,
  ),
);
const { observeMaintenance } = await import(
  moduleUrl(
    source("maintenance-observation.ts").replace(
      'from "./day-editor-state.ts"',
      `from "${editor}"`,
    ),
  )
);
const profile = "11111111-1111-4111-8111-111111111111";
const foreign = "33333333-3333-4333-8333-333333333333";
const request = "22222222-2222-4222-8222-222222222222";
const key = (id = profile) => `rigarus.day-editor.pending.v1.${id}`;
const pending = (id = profile) =>
  JSON.stringify({
    profile_id: id,
    request_id: request,
    action: "Cancel",
    id: 1,
    expected_revision: 1,
  });
function storage(entries = []) {
  const data = new Map(entries);
  return {
    data,
    reader: {
      get length() {
        return data.size;
      },
      key: (i) => [...data.keys()][i] ?? null,
      getItem: (k) => data.get(k) ?? null,
    },
  };
}
const observe = (s, id = profile) =>
  observeMaintenance(() => s.reader, id, "http://tauri.localhost");

test("empty and claimed paired storage remain known-key observations, never clean authority", () => {
  const result = observeMaintenance(
    () => storage().reader,
    profile,
    "http://tauri.localhost",
    foreign,
  );
  assert.equal(result.coverage, "KnownKeysOnly");
  assert.equal(result.claimed_store_id, foreign);
  assert.equal(result.read_status, "Observed");
  assert.deepEqual(result.pending, []);
  assert.equal(result.migration_allowed, undefined);
});
test("pending and foreign-profile IDs survive read-only observation", () => {
  const s = storage([
    [key(), pending()],
    [key(foreign), pending(foreign)],
  ]);
  const before = [...s.data];
  const result = observe(s);
  assert.equal(result.pending.length, 2);
  assert.equal(result.pending[0].request_id, request);
  assert.deepEqual(
    new Set(result.pending.map((p) => p.profile_id)),
    new Set([profile, foreign]),
  );
  assert.deepEqual([...s.data], before);
});
test("damaged pending is invalid and original bytes are not removed", () => {
  const s = storage([[key(), "{broken"]]);
  assert.equal(observe(s).read_status, "Invalid");
  assert.equal(s.data.get(key()), "{broken");
});
test("storage access failure is unreadable, not an empty successful read", () => {
  const result = observeMaintenance(
    () => {
      throw Error("denied");
    },
    profile,
    "http://tauri.localhost",
  );
  assert.equal(result.read_status, "Unreadable");
});
test("changed keys or pending bytes mark observation changed", () => {
  let calls = 0;
  const s = storage([[key(), pending()]]);
  s.reader.getItem = () => (++calls === 1 ? pending() : "{changed");
  assert.equal(observe(s).read_status, "Changed");
});
test("unknown keys and unknown origin are not treated as supported coverage", () => {
  const s = storage([["unregistered.pending", "retain"]]);
  const r = observeMaintenance(
    () => s.reader,
    profile,
    "https://other-origin.example",
  );
  assert.equal(r.unknown_keys, true);
  assert.equal(r.origin, "Unknown");
  assert.equal(s.data.get("unregistered.pending"), "retain");
});
test("tour and appearance preferences are not request journals", () => {
  const r = observe(
    storage([
      ["rigarus.guided-tour.v1", "{}"],
      ["rigarus.appearance.v1", "{}"],
    ]),
  );
  assert.equal(r.unknown_keys, false);
  assert.deepEqual(r.pending, []);
  assert.equal(r.coverage, "KnownKeysOnly");
});
test("database recovery original-request hint remains blocking negative evidence", () => {
  const r = observe(
    storage([
      [
        "rigarus.synthetic-database-recovery.v1",
        JSON.stringify({
          version: 1,
          source_root_id: foreign,
          request_id: request,
        }),
      ],
    ]),
  );
  assert.deepEqual(r.pending, [
    { kind: "DatabaseRecoveryHint", profile_id: null, request_id: request },
  ]);
});
test("key and value budgets fail closed without clearing data", () => {
  const many = storage(
    Array.from({ length: 129 }, (_, i) => [`key-${i}`, "retain"]),
  );
  assert.equal(observe(many).read_status, "Unreadable");
  assert.equal(many.data.size, 129);
  assert.equal(
    observe(storage([[key(), "x".repeat(64001)]])).read_status,
    "Unreadable",
  );
});
test("invalid caller identities are rejected before reading storage", () => {
  let read = false;
  assert.throws(() =>
    observeMaintenance(
      () => {
        read = true;
        return storage().reader;
      },
      "wrong",
      "Unknown",
    ),
  );
  assert.equal(read, false);
});
test("same synthetic read repeats without erasing pending or asserting completion", () => {
  const s = storage([[key(), pending()]]);
  assert.deepEqual(observe(s), observe(s));
  assert.equal(s.data.get(key()), pending());
});
test("real TypeScript observation passes the strict Python wire reader", () => {
  const r = observe(storage([[key(), pending()]]));
  const backend = new URL("../../Rigarus.Backend/", import.meta.url);
  const output = execFileSync(
    fileURLToPath(new URL(".venv/Scripts/python.exe", backend)),
    [
      "-c",
      "import json,sys; from rigarus_backend.maintenance_attestation import parse; print(json.dumps(parse(sys.stdin.read()).model_dump()))",
    ],
    {
      cwd: fileURLToPath(backend),
      input: JSON.stringify(r),
      encoding: "utf8",
      timeout: 10000,
      windowsHide: true,
    },
  );
  assert.deepEqual(JSON.parse(output), r);
});
