import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
const code = stripTypeScriptTypes(
  readFileSync(
    new URL("../src/database-recovery-state.ts", import.meta.url),
    "utf8",
  ),
);
const {
  recoveryResult,
  recoveryTerminal,
  retainedRequest,
  originalResolved,
  recoveryTransition,
} = await import(
  `data:text/javascript;base64,${Buffer.from(code).toString("base64")}`
);
test("old terminal checkpoint cannot unlock a new uncertain restore request", () => {
  const old = {
    request_id: "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
    phase: "Committed",
  };
  const next = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb";
  assert.equal(originalResolved(old, next), false);
  assert.equal(originalResolved(null, next), false);
  assert.equal(originalResolved(old, old.request_id), true);
  assert.equal(
    originalResolved({ ...old, phase: "RecoveryBlocked" }, old.request_id),
    false,
  );
});
const backend = new URL("../../Rigarus.Backend/", import.meta.url);
const fixture = JSON.parse(
  execFileSync(
    fileURLToPath(new URL(".venv/Scripts/python.exe", backend)),
    ["tests/desktop_database_recovery_fixture.py"],
    {
      cwd: fileURLToPath(backend),
      timeout: 45000,
      maxBuffer: 131072,
      windowsHide: true,
    },
  ).toString("utf8"),
);
test("read-only preview retains exact checkpoint and catalog across Cancel/reopen", () => {
  const previous = {
    ...fixture.context,
    job: { ...fixture.result.job, kind: "Checkpoint" },
  };
  const prepared = {
    ...fixture.prepared,
    job: null,
    targets: [],
    checkpoints: [],
  };
  const next = recoveryTransition(
    prepared,
    previous,
    previous.job.request_id,
    "prepare",
  );
  assert.equal(next.job, previous.job);
  assert.equal(originalResolved(next.job, previous.job.request_id), true);
  assert.equal(next.targets, previous.targets);
  assert.equal(next.checkpoints, previous.checkpoints);
  assert.equal(
    recoveryTransition(prepared, previous, crypto.randomUUID(), "prepare").job,
    null,
  );
  assert.equal(
    recoveryTransition(
      { ...prepared, plan: null },
      previous,
      previous.job.request_id,
      "context",
    ).targets.length,
    0,
  );
});
test("genuine whole-database committed result retains safety and exact original identity", () => {
  assert.equal(recoveryResult(fixture.result, fixture.request), fixture.result);
  assert.equal(recoveryTerminal(fixture.result.job), true);
  assert.notEqual(
    fixture.result.job.target_before_profile_id,
    fixture.result.job.recovered_profile_id,
  );
});
test("unknown or mismatched recovery proof never certifies success", () => {
  for (const key of ["production_restore", "disaster_recovery_complete"])
    assert.throws(() => recoveryResult({ ...fixture.result, [key]: true }));
  assert.throws(() => recoveryResult(fixture.result, crypto.randomUUID()));
  assert.throws(() =>
    recoveryResult({
      ...fixture.result,
      job: { ...fixture.result.job, safety_sha256: null },
    }),
  );
});
test("retained preference contains only version and source-bound original UUID", () => {
  const root = fixture.result.source_root_id;
  const raw = JSON.stringify({
    version: 1,
    source_root_id: root,
    request_id: fixture.request,
  });
  assert.equal(retainedRequest(raw, root), fixture.request);
  for (const bad of [
    "broken",
    "null",
    JSON.stringify({ version: 1, request_id: fixture.request }),
    JSON.stringify({
      version: 1,
      source_root_id: root,
      request_id: fixture.request,
      path: "C:/secret",
    }),
  ])
    assert.equal(retainedRequest(bad, root), null);
  assert.equal(retainedRequest(raw, crypto.randomUUID()), null);
});
test("desktop recovery has no arbitrary path, SQL, production toggle or replacement-ID retry", () => {
  const source = readFileSync(
    new URL("../src/database-recovery.tsx", import.meta.url),
    "utf8",
  );
  assert.match(source, /Restore to isolated synthetic profile/);
  assert.match(source, /original request/);
  assert.doesNotMatch(
    source,
    /invoke\(["'](?:draft_restores|draft_transactions|publish)["']/,
  );
  assert.match(source, /Cannot retain the request before starting/);
});
