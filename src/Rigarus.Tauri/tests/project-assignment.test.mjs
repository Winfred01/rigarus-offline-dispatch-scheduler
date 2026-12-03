import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";

const code = stripTypeScriptTypes(
  readFileSync(
    new URL("../src/project-assignment.ts", import.meta.url),
    "utf8",
  ),
);
const { assignmentWorkItem } = await import(
  `data:text/javascript;base64,${Buffer.from(code).toString("base64")}`
);

test("Assign binds both identities and selects a non-first WorkItem without mutating the snapshot", () => {
  const rows = Object.freeze([
    Object.freeze({ id: 1, project_id: 7 }),
    Object.freeze({ id: 22, project_id: 8 }),
  ]);
  assert.equal(assignmentWorkItem(rows, { projectId: 8, workItemId: 22 }), 22);
  assert.deepEqual(rows, [
    { id: 1, project_id: 7 },
    { id: 22, project_id: 8 },
  ]);
});

test("missing or reassigned WorkItems reject rather than assigning the first item or another Project", () => {
  const rows = [{ id: 22, project_id: 8 }];
  assert.throws(
    () => assignmentWorkItem([], { projectId: 8, workItemId: 22 }),
    /no longer available/,
  );
  assert.throws(
    () => assignmentWorkItem(rows, { projectId: 7, workItemId: 22 }),
    /no longer available/,
  );
  assert.throws(
    () => assignmentWorkItem(rows, { projectId: 8, workItemId: 99 }),
    /no longer available/,
  );
});

test("malformed and unsafe IDs fail closed", () => {
  const rows = [{ id: 22, project_id: 8 }];
  for (const invalid of [0, -1, 1.5, NaN, 2 ** 53, "22", null]) {
    assert.throws(() =>
      assignmentWorkItem(rows, { projectId: 8, workItemId: invalid }),
    );
    assert.throws(() =>
      assignmentWorkItem(rows, { projectId: invalid, workItemId: 22 }),
    );
  }
});
