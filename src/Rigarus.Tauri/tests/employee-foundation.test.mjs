import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import test from "node:test";

const source = stripTypeScriptTypes(
  readFileSync(
    new URL("../src/employee-foundation.ts", import.meta.url),
    "utf8",
  ),
);
const rules = await import(
  `data:text/javascript;base64,${Buffer.from(source).toString("base64")}`
);
const status = () => ({
  format: "employee-foundation-preview-v1",
  status: "UpgradeRequired",
  nullable_home_crew: false,
  employee_numbers: false,
  skill_tags: false,
  skill_presets: false,
  tags: [],
  presets: [],
  reason: "Synthetic upgrade required",
  migration_allowed: false,
  preparation_allowed: false,
  verified_quiescent: false,
});
const draft = (patch = {}) => ({
  ...rules.emptyEmployee(),
  name: "Synthetic Employee",
  skill_level: 2,
  ...patch,
});
const tags = [
  { id: 1, name: "Tower", active: true },
  { id: 2, name: "Café", active: true },
  { id: 3, name: "Inactive", active: false },
];

test("zero crew starts genuinely Unassigned, not Crew0", () => {
  assert.equal(rules.emptyEmployee().home_crew_id, null);
  assert.equal(rules.emptyEmployee().skill_level, 0);
  assert.deepEqual(rules.employeeErrors(draft()), []);
  assert.equal(rules.homeCrewLabel(null, []), "Unassigned");
});
test("unassigned and extended fields cannot enter legacy persistence", () => {
  const foundation = rules.readFoundation(status());
  for (const value of [
    draft(),
    draft({ home_crew_id: 1, employee_number: "0001" }),
    draft({ home_crew_id: 1, tag_ids: [1] }),
    draft({ home_crew_id: 1, new_tag_names: ["Tower"] }),
  ]) {
    assert.match(rules.storageBlock(value, foundation), /upgrade/);
    assert.throws(() => rules.legacyEmployeeInput(value, foundation));
  }
});
test("legacy payload is exact scalar data and cannot drop selected skills", () => {
  const input = rules.legacyEmployeeInput(
    draft({ home_crew_id: 7 }),
    rules.readFoundation(status()),
  );
  assert.deepEqual(input, {
    name: "Synthetic Employee",
    home_crew_id: 7,
    skill_level: 2,
    foreman_eligible: false,
    active: true,
  });
  assert.equal("tag_ids" in input, false);
});
test("missing storage observation is blocked", () => {
  assert.match(
    rules.storageBlock(draft({ home_crew_id: 1 })),
    /must be loaded/,
  );
  assert.throws(() => rules.readFoundation(null));
});
test("unknown or positive authority cannot masquerade as supported storage", () => {
  for (const patch of [
    { migration_allowed: true },
    { skill_tags: true },
    { tags: tags },
    { status: "Ready" },
    { presets: [1] },
    { reason: "" },
  ]) {
    assert.throws(() => rules.readFoundation({ ...status(), ...patch }));
  }
});
test("invalid names crew and level are repairable form errors", () => {
  for (const patch of [
    { name: "  " },
    { home_crew_id: 0 },
    { home_crew_id: -1 },
    { skill_level: 0 },
    { skill_level: 4 },
    { skill_level: 2.5 },
    { name: "A\0B" },
  ]) {
    assert.ok(rules.employeeErrors(draft(patch)).length);
  }
});
test("empty drafts do not share mutable skill selections", () => {
  const a = rules.emptyEmployee(),
    b = rules.emptyEmployee();
  a.tag_ids.push(1);
  a.new_tag_names.push("Tower");
  assert.deepEqual(b.tag_ids, []);
  assert.deepEqual(b.new_tag_names, []);
});
test("preset copies union, keeps manual selections and later edits independent", () => {
  const preset = {
    id: 8,
    name: "Synthetic preset",
    revision: 1,
    tag_ids: [1, 2],
  };
  const manual = [2];
  const selected = rules.applySkillPreset(manual, preset, tags);
  assert.deepEqual(selected, [2, 1]);
  preset.tag_ids.splice(0, 2);
  assert.deepEqual(selected, [2, 1]);
  assert.deepEqual(manual, [2]);
});
test("inactive missing or stale preset data refuses", () => {
  for (const preset of [
    { id: 8, revision: 1, tag_ids: [3] },
    { id: 8, revision: 1, tag_ids: [99] },
    { id: 8, revision: 0, tag_ids: [1] },
  ]) {
    assert.throws(() => rules.applySkillPreset([], preset, tags));
  }
});

test("preset rejects raw zero skill IDs even in an active catalogue", () => {
  const catalogue = [
    { id: 0, name: "Synthetic invalid zero", active: true },
    ...tags,
  ];
  for (const [selected, members] of [
    [[], [0]],
    [[0], []],
    [[1], [-0]],
  ]) {
    assert.throws(() =>
      rules.applySkillPreset(
        selected,
        { id: 8, name: "Synthetic", revision: 1, tag_ids: members },
        catalogue,
      ),
    );
  }
});

test("preset rejects raw negative skill IDs even in an active catalogue", () => {
  for (const bad of [-1, -17, -Number.MAX_SAFE_INTEGER]) {
    const catalogue = [
      { id: bad, name: "Synthetic invalid negative", active: true },
      ...tags,
    ];
    for (const [selected, members] of [
      [[], [bad]],
      [[bad], []],
      [[1], [bad]],
    ]) {
      assert.throws(() =>
        rules.applySkillPreset(
          selected,
          { id: 8, name: "Synthetic", revision: 1, tag_ids: members },
          catalogue,
        ),
      );
    }
  }
});

test("preset preserves rejection of noninteger unknown and inactive raw IDs", () => {
  for (const bad of [
    true,
    false,
    null,
    undefined,
    NaN,
    Infinity,
    -Infinity,
    1.5,
    Number.MAX_SAFE_INTEGER + 1,
    1n,
    "1",
    {},
    [],
    new Number(1),
    3,
    99,
  ]) {
    for (const [selected, members] of [
      [[bad], [1]],
      [[1], [bad]],
    ]) {
      assert.throws(() =>
        rules.applySkillPreset(
          selected,
          { id: 8, name: "Synthetic", revision: 1, tag_ids: members },
          tags,
        ),
      );
    }
  }
  for (const bad of [0, -1, true, 1.5, Number.MAX_SAFE_INTEGER + 1]) {
    for (const patch of [{ id: bad }, { revision: bad }]) {
      assert.throws(() =>
        rules.applySkillPreset(
          [],
          {
            id: 8,
            name: "Synthetic",
            revision: 1,
            tag_ids: [1],
            ...patch,
          },
          tags,
        ),
      );
    }
  }
});

test("preset accepts safe positive boundaries and counts unique skills only", () => {
  const maximum = Number.MAX_SAFE_INTEGER;
  const catalogue = [
    { id: 1, name: "Synthetic first", active: true },
    { id: maximum, name: "Synthetic maximum", active: true },
  ];
  const preset = { id: maximum, revision: maximum, tag_ids: [maximum] };
  assert.deepEqual(rules.applySkillPreset([1], preset, catalogue), [
    1,
    maximum,
  ]);
  assert.deepEqual(
    rules.applySkillPreset(
      Array(100).fill(1),
      { ...preset, tag_ids: Array(100).fill(maximum) },
      catalogue,
    ),
    [1, maximum],
  );
  const all = Array.from({ length: 51 }, (_, i) => ({
    id: i + 1,
    name: `Synthetic ${i + 1}`,
    active: true,
  }));
  for (const count of [49, 50]) {
    const ids = all.slice(0, count).map((t) => t.id);
    assert.deepEqual(
      rules.applySkillPreset(
        ids.slice(0, 20),
        { id: 8, revision: 1, tag_ids: ids.slice(20) },
        all,
      ),
      ids,
    );
  }
  assert.throws(() =>
    rules.applySkillPreset(
      all.slice(0, 50).map((t) => t.id),
      { id: 8, revision: 1, tag_ids: [51] },
      all,
    ),
  );
});

test("seeded preset union matches independent oracle and preserves frozen inputs", () => {
  const catalogue = Object.freeze(
    Array.from({ length: 50 }, (_, i) =>
      Object.freeze({
        id: i + 1,
        name: `Synthetic ${i + 1}`,
        active: true,
      }),
    ),
  );
  for (let seed = 1; seed <= 256; seed++) {
    let state = seed;
    const next = () => {
      state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
      return state;
    };
    const selected = Object.freeze(
      Array.from({ length: next() % 40 }, () => (next() % 50) + 1),
    );
    const members = Object.freeze(
      Array.from({ length: next() % 40 }, () => (next() % 50) + 1),
    );
    const preset = Object.freeze({ id: 8, revision: 1, tag_ids: members });
    const before = JSON.stringify({ selected, preset, catalogue });
    const expected = [];
    for (const id of selected) if (!expected.includes(id)) expected.push(id);
    for (const id of members) if (!expected.includes(id)) expected.push(id);
    const actual = rules.applySkillPreset(selected, preset, catalogue);
    assert.deepEqual(actual, expected, `seed=${seed}`);
    assert.deepEqual(
      rules.applySkillPreset(actual, preset, catalogue),
      actual,
      `seed=${seed}`,
    );
    assert.notEqual(actual, selected);
    assert.notEqual(actual, members);
    assert.equal(
      JSON.stringify({ selected, preset, catalogue }),
      before,
      `seed=${seed}`,
    );
  }
});
test("skills search is literal, NFC/case aware and excludes inactive entries", () => {
  assert.deepEqual(
    rules.searchSkills("CAFE\u0301", tags).map((t) => t.id),
    [2],
  );
  assert.deepEqual(
    rules.searchSkills("tower", tags).map((t) => t.id),
    [1],
  );
  assert.deepEqual(rules.searchSkills("Inactive", tags), []);
});
test("skill tags do not imply Foreman or Driver approval", () => {
  const value = draft({ new_tag_names: ["Driver", "Foreman"] });
  assert.equal(value.foreman_eligible, false);
  assert.equal("driver_status" in value, false);
});
test("saved response requires exact record identity and scalar contents", () => {
  const input = rules.legacyEmployeeInput(
    draft({ home_crew_id: 7 }),
    rules.readFoundation(status()),
  );
  const result = { ...input, id: 4, driver_status: "Unverified" };
  assert.equal(rules.readSavedEmployee(result, input, null).id, 4);
  assert.equal(rules.readSavedEmployee(result, input, 4).id, 4);
  for (const patch of [
    { id: 5 },
    { home_crew_id: null },
    { driver_status: "Approved" },
    { name: "Other" },
    { skill_level: 3 },
  ]) {
    assert.throws(() =>
      rules.readSavedEmployee({ ...result, ...patch }, input, 4),
    );
  }
});
