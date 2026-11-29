import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
const state = stripTypeScriptTypes(
  readFileSync(new URL("../src/safe-backup-state.ts", import.meta.url), "utf8"),
);
const { backupResult, backupMessage, backupActive } = await import(
  `data:text/javascript;base64,${Buffer.from(state).toString("base64")}`
);
const backend = new URL("../../Rigarus.Backend/", import.meta.url);
const fixture = JSON.parse(
  execFileSync(
    fileURLToPath(new URL(".venv/Scripts/python.exe", backend)),
    ["tests/desktop_backup_fixture.py"],
    {
      cwd: fileURLToPath(backend),
      timeout: 45000,
      maxBuffer: 262144,
      windowsHide: true,
    },
  ).toString("utf8"),
);
const original = {
  id: fixture.input.request_id,
  profile: fixture.input.profile_id,
};
test("actual backend complete verified contract is bound to original operation", () => {
  assert.equal(backupResult(fixture.job, original), fixture.job);
  assert.equal(fixture.job.job.inspection.manifest.database.schema_version, 21);
  assert.equal(
    fixture.job.job.inspection.manifest.members[0].path,
    "data/rigarus.db",
  );
  assert.equal(
    fixture.job.job.inspection.manifest.database.migration_ids.length,
    21,
  );
  assert.equal(fixture.job.job.inspection.archive_sha256.length, 64);
});
test("late response from another job or profile is rejected", () => {
  for (const field of ["id", "profile"])
    assert.throws(
      () =>
        backupResult(fixture.job, {
          ...original,
          [field]: "00000000-0000-0000-0000-000000000000",
        }),
      /identity changed/,
    );
});
test("inspection is metadata only; catalogue never inherits verification", () => {
  assert.equal(fixture.inspect.inspection.validation_status, "MetadataOnly");
  assert.equal(fixture.inspect.inspection.archive_sha256, null);
  assert.equal(fixture.context.backups[0].validation_status, "Unverified");
});
test("unsupported completeness cannot be advertised as disaster recovery", () => {
  const bad = structuredClone(fixture.context);
  bad.coverage.disaster_recovery_complete = true;
  assert.throws(() => backupResult(bad), /coverage/);
  assert.match(
    backupMessage(fixture.job.job),
    /not a complete disaster-recovery/,
  );
});
test("known failures, cancellation and pending work remain distinct", () => {
  assert.equal(backupActive({ ...fixture.job.job, state: "Running" }), true);
  assert.equal(backupActive(fixture.job.job), false);
  assert.match(
    backupMessage({
      ...fixture.job.job,
      state: "Failed",
      error: "INSUFFICIENT_SPACE",
    }),
    /failed.*INSUFFICIENT_SPACE.*No success/,
  );
  assert.match(
    backupMessage({ ...fixture.job.job, state: "Cancelled" }),
    /cancelled.*retained/,
  );
});
