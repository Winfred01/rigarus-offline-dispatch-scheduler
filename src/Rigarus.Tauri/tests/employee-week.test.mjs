import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import test from "node:test";
const code = stripTypeScriptTypes(
  readFileSync(
    new URL("../src/employee-week-data.ts", import.meta.url),
    "utf8",
  ),
);
const { employeeVisits, readEmployeeWeek, employeeSlot, employeeRig } =
  await import(
    `data:text/javascript;base64,${Buffer.from(code).toString("base64")}`
  );
const days = ["2026-12-31", "2027-01-01"];
const visit = (id, kind = "FullDayDraft", workers = [1], patch = {}) => ({
  record_kind: kind,
  id,
  revision: 2,
  project_id: 1,
  work_item_id: 3,
  crew_id: 99,
  crew_name: "Synthetic borrowed Crew",
  local_date: days[0],
  slot: kind === "FullDayDraft" ? null : "AM",
  notes: "Synthetic note",
  job_number: "0001",
  site_id: "0002",
  site_name: "Synthetic site",
  work_type: "Civil",
  staffing_configured: true,
  workers: workers.map((id) => ({
    id,
    name: `Synthetic worker ${id}`,
    home_crew_id: 2,
    active: true,
  })),
  actual_rig_id: null,
  rig_context_stale: false,
  compatibility_status: "Needs Review",
  validation_status: "Pending",
  applyable: false,
  publishable: false,
  checks: [
    {
      check: "PersonnelConflicts",
      state: "Pending",
      reasons: ["MISSING_EVIDENCE"],
    },
  ],
  ...patch,
});

const week = (records, patch = {}) => ({
  start_date: days[0],
  end_date: days[1],
  records,
  readonly: true,
  validation_status: "Pending",
  applyable: false,
  publishable: false,
  view_fingerprint: "a".repeat(64),
  ...patch,
});
test("only explicit configured worker membership; no Home Crew inference", () => {
  const rows = [
    visit(1),
    visit(2, "FullDayDraft", [2]),
    visit(3, "FullDayDraft", []),
    visit(4, "FullDayDraft", [1], { staffing_configured: false }),
  ];
  assert.deepEqual(
    employeeVisits(rows, 1, days).map((r) => r.id),
    [1],
  );
  assert.deepEqual(
    employeeVisits(rows, 2, days).map((r) => r.id),
    [2],
  );
  assert.deepEqual(employeeVisits(rows, 3, days), []);
  assert.equal(employeeVisits(rows, 1, days)[0].crew_id, 99);
});
test("same numeric Full Day and legacy IDs remain separate, cross-year and AM/PM deterministic", () => {
  const rows = [
    visit(1, "LegacyHalfDay", [1], { slot: "PM" }),
    visit(2, "FullDayDraft", [1], { local_date: days[1] }),
    visit(1),
    visit(3, "LegacyHalfDay"),
    visit(4, "FullDayDraft", [1], { local_date: "2027-01-02" }),
  ];
  const result = employeeVisits(
    readEmployeeWeek(week(rows.slice(0, 4)), ...days),
    1,
    days,
  );
  assert.deepEqual(
    result.map((r) => [r.record_kind, r.id]),
    [
      ["FullDayDraft", 1],
      ["LegacyHalfDay", 3],
      ["LegacyHalfDay", 1],
      ["FullDayDraft", 2],
    ],
  );
  assert.equal(employeeSlot(result[0]), "Full Day");
  assert.equal(employeeSlot(result[2]), "Legacy PM");
  assert.equal(employeeVisits(rows, 1, days).length, 4);
});
test("projection preserves notes, staffing, actual Rig, checks, input order and all source fields", () => {
  const rows = [
    visit(9, "FullDayDraft", [1], {
      actual_rig_id: 7,
      rig_context_stale: true,
    }),
    visit(2),
  ];
  const before = structuredClone(rows);
  const selected = employeeVisits(rows, 1, days);
  assert.equal(selected[0].id, 2);
  assert.deepEqual(rows, before);
  assert.match(employeeRig(selected[1]), /#7.*stale/);
  assert.equal(employeeRig(selected[0]), "Not assigned");
  assert.equal(selected[1].notes, "Synthetic note");
  assert.equal(selected[1].checks[0].state, "Pending");
});
test("another employee, invalid selection and out-of-week results never yield cards", () => {
  const rows = [
    visit(1),
    visit(2, "FullDayDraft", [2], { local_date: days[1] }),
  ];
  assert.deepEqual(employeeVisits(rows, 2, [days[0]]), []);
  assert.deepEqual(employeeVisits(rows, 0, days), []);
  assert.deepEqual(
    employeeVisits(rows, 2, [days[1]]).map((r) => r.id),
    [2],
  );
});
test("wrong weekly context, flags, malformed root or fingerprint fail closed", () => {
  for (const value of [
    null,
    [],
    {},
    week([visit(1)], { start_date: "2026-12-30" }),
    week([visit(1)], { publishable: true }),
    week([visit(1)], { applyable: true }),
    week([visit(1)], { readonly: false }),
    week([visit(1)], { validation_status: "Passed" }),
    week([visit(1)], { view_fingerprint: "bad" }),
    week(null),
  ])
    assert.throws(() => readEmployeeWeek(value, ...days));
  assert.deepEqual(readEmployeeWeek(week([]), ...days), []);
  assert.throws(() => readEmployeeWeek(week([]), "2026-02-30", days[1]));
  assert.throws(() => readEmployeeWeek(week([]), "2026-12-01", days[1]));
});
test("malformed unrelated row rejects entire week rather than pretending selected employee is clear", () => {
  for (const patch of [
    { record_kind: "Proposal" },
    { id: 0 },
    { revision: 0 },
    { slot: "AM" },
    { actual_rig_id: -1 },
    { rig_context_stale: null },
    { staffing_configured: null },
    { notes: undefined },
    { workers: [{ id: 1 }] },
    { workers: [...visit(1).workers, ...visit(1).workers] },
    { checks: [{ check: "A", state: "Pending", reasons: null }] },
    { publishable: true },
    { local_date: "2027-01-03" },
  ])
    assert.throws(() =>
      readEmployeeWeek(
        week([visit(1), visit(2, "FullDayDraft", [2], patch)]),
        ...days,
      ),
    );
  assert.throws(() =>
    readEmployeeWeek(
      week([visit(1, "LegacyHalfDay", [1], { slot: null })]),
      ...days,
    ),
  );
});
test("typed duplicate IDs reject, distinct types with same ID accepted", () => {
  assert.throws(() => readEmployeeWeek(week([visit(1), visit(1)]), ...days));
  assert.equal(
    readEmployeeWeek(week([visit(1), visit(1, "LegacyHalfDay")]), ...days)
      .length,
    2,
  );
});
test("unknown staffing/Rig stays unknown, blocked evidence is not upgraded", () => {
  const row = visit(1, "FullDayDraft", [], {
    staffing_configured: false,
    checks: [
      {
        check: "PersonnelConflicts",
        state: "Blocked",
        reasons: ["EXPLICIT_CONFLICT"],
      },
    ],
  });
  const result = readEmployeeWeek(week([row]), ...days);
  assert.equal(result[0].checks[0].state, "Blocked");
  assert.deepEqual(employeeVisits(result, 1, days), []);
  assert.equal(employeeRig(result[0]), "Not assigned");
});

test("nullable Home Crew retains explicit actual attendance and does not become Crew0", () => {
  const row = visit(901);
  row.workers[0].home_crew_id = null;
  const records = readEmployeeWeek(week([row]), ...days);
  assert.equal(records[0].workers[0].home_crew_id, null);
  assert.equal(employeeVisits(records, 1, days)[0].crew_id, 99);
});
test("zero invalid or omitted Home Crew remains a malformed source", () => {
  for (const invalid of [0, -1, false, undefined, "1"]) {
    const row = visit(902);
    row.workers[0].home_crew_id = invalid;
    assert.throws(() => readEmployeeWeek(week([row]), ...days));
  }
});
