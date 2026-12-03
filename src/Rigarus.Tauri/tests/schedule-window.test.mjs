import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
function source(name, imports = {}) {
  let code = stripTypeScriptTypes(
    readFileSync(new URL(`../src/${name}.ts`, import.meta.url), "utf8"),
  );
  for (const [name, url] of Object.entries(imports))
    code = code.replaceAll(`"./${name}"`, JSON.stringify(url));
  return `data:text/javascript;base64,${Buffer.from(code).toString("base64")}`;
}
const fields = source("assignment-fields"),
  week = source("week");
const state = source("workbench-state", { "assignment-fields": fields, week });
const { scheduleWindow, visibleVisits, calendarMonth, adjacentMonth } =
  await import(
    source("schedule-window", {
      "assignment-fields": fields,
      week,
      "workbench-state": state,
    })
  );

test("monthly cells align weekdays and handle leap years and year limits", () => {
  const leap = calendarMonth("2028-02-29");
  assert.equal(leap.days.length, 29);
  assert.equal(leap.end, "2028-02-29");
  assert.equal(leap.cells.indexOf("2028-02-01"), 2);
  assert.equal(calendarMonth("2027-02-01").days.length, 28);
  assert.equal(adjacentMonth("2026-12-31", 1), "2027-01-01");
  assert.equal(adjacentMonth("0001-01-01", -1), undefined);
  assert.equal(adjacentMonth("9999-12-31", 1), undefined);
});

test("four and fifty-two week windows preserve continuous Sunday dates across a year", () => {
  const four = scheduleWindow("2026-12-31", 4);
  assert.equal(four.start, "2026-12-27");
  assert.equal(four.end, "2027-01-23");
  assert.equal(four.days.length, 28);
  assert.equal(four.weeks.length, 4);
  const long = scheduleWindow("2028-02-29", 52);
  assert.equal(long.days.length, 364);
  assert.equal(long.weeks.length, 52);
  for (let i = 1; i < long.days.length; i++)
    assert.equal(
      Date.parse(long.days[i]) - Date.parse(long.days[i - 1]),
      86400000,
    );
});
test("supported date boundaries truncate without wrapping or overflowing", () => {
  assert.equal(scheduleWindow("0001-01-01", 1).start, "0001-01-01");
  assert.equal(scheduleWindow("9999-12-31", 52).end, "9999-12-31");
  for (const n of [0, 53, 1.5, NaN])
    assert.throws(() => scheduleWindow("2026-12-01", n));
  assert.throws(() => scheduleWindow("2027-02-29", 4));
});
test("filters use actual Rig and known blockers without changing or merging typed records", () => {
  const day = {
    id: 1,
    record_kind: "FullDayDraft",
    crew_id: 2,
    project_id: 3,
    actual_rig_id: null,
    checks: [{ state: "Pending" }],
  };
  const old = {
    ...day,
    record_kind: "LegacyHalfDay",
    actual_rig_id: 5,
    checks: [{ state: "Blocked" }],
  };
  const rows = [day, old],
    before = structuredClone(rows);
  const all = { crew: "", project: "", rig: "", status: "" };
  assert.deepEqual(visibleVisits(rows, all), rows);
  assert.deepEqual(visibleVisits(rows, { ...all, rig: "unassigned" }), [day]);
  assert.deepEqual(
    visibleVisits(rows, { ...all, rig: "5", status: "blocked" }),
    [old],
  );
  assert.deepEqual(visibleVisits(rows, { ...all, status: "pending" }), [day]);
  assert.deepEqual(visibleVisits(rows, { ...all, crew: "4" }), []);
  assert.deepEqual(rows, before);
});
