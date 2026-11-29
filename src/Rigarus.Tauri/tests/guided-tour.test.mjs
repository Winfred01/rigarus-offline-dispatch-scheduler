import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
const code = stripTypeScriptTypes(
  readFileSync(new URL("../src/guided-tour-state.ts", import.meta.url), "utf8"),
);
const { readTour, saveTour, tourKey, tourSteps, tourStep, stepGate } =
  await import(
    `data:text/javascript;base64,${Buffer.from(code).toString("base64")}`
  );

function store(initial = null) {
  const values = new Map(initial === null ? [] : [[tourKey, initial]]);
  const writes = [];
  return {
    values,
    writes,
    getItem: (key) => values.get(key) ?? null,
    setItem: (key, value) => {
      writes.push(key);
      values.set(key, value);
    },
  };
}

test("nine actual steps follow the owner-approved sequence without wrapping", () => {
  assert.deepEqual(
    tourSteps.map((s) => s.title),
    [
      "Welcome to Rigarus",
      "Project Management",
      "People, Crews & Rigs",
      "Working Calendars & Availability",
      "Schedule & Employee Week",
      "Auto-Recommend",
      "Preview Downstream Impact",
      "Draft History & Recovery",
      "Help, Settings & Next Steps",
    ],
  );
  let current = 0;
  for (let i = 1; i <= 8; i++) {
    current = tourStep(current, 1);
    assert.equal(current, i);
  }
  assert.equal(tourStep(current, 1), 8);
  for (let i = 7; i >= 0; i--) {
    current = tourStep(current, -1);
    assert.equal(current, i);
  }
  assert.equal(tourStep(current, -1), 0);
});

test("fresh empty preferences do not suppress first-use tour or write records", () => {
  const s = store();
  assert.deepEqual(
    readTour(() => s),
    { dismissed: false, unavailable: false },
  );
  assert.equal(s.writes.length, 0);
});

for (const status of ["completed", "skipped", "dismissed"]) {
  test(`${status} persists across simulated application restart without business content`, () => {
    const s = store();
    s.values.set("appearance", "preserved");
    assert.equal(
      saveTour(() => s, status),
      true,
    );
    const reopened = store(s.values.get(tourKey));
    assert.equal(readTour(() => reopened).dismissed, true);
    assert.deepEqual(JSON.parse(s.values.get(tourKey)), {
      format: 1,
      content_version: 1,
      status,
    });
    assert.deepEqual(s.writes, [tourKey]);
    assert.equal(s.values.get("appearance"), "preserved");
  });
}

test("older or newer content revisions do not force another tour", () => {
  for (const content_version of [1, 2, 900]) {
    const s = store(
      JSON.stringify({ format: 1, content_version, status: "completed" }),
    );
    assert.equal(readTour(() => s).dismissed, true);
  }
});

test("corrupt, overlarge, unknown format and unexpected fields remain unseen", () => {
  for (const raw of [
    "broken",
    "null",
    "[]",
    "true",
    '"completed"',
    "{}",
    "x".repeat(257),
    ...[
      { format: 2, content_version: 1, status: "completed" },
      { format: 1, content_version: 0, status: "completed" },
      { format: 1, content_version: "1", status: "completed" },
      { format: 1, content_version: 1, status: "other" },
      { format: 1, content_version: 1, status: ["completed"] },
      {
        format: 1,
        content_version: 1,
        status: "completed",
        project: "must not be retained",
      },
    ].map(JSON.stringify),
  ]) {
    const s = store(raw);
    assert.equal(readTour(() => s).dismissed, false);
    assert.equal(s.writes.length, 0);
  }
});

test("unavailable storage getter and read never throw into application startup", () => {
  for (const access of [
    () => {
      throw Error("denied");
    },
    () => ({
      getItem() {
        throw Error("read");
      },
    }),
  ]) {
    assert.deepEqual(readTour(access), { dismissed: false, unavailable: true });
  }
});

test("quota/write failure reports failure without clearing other preferences", () => {
  const s = store();
  s.values.set("appearance", "keep");
  s.setItem = () => {
    throw Error("quota");
  };
  assert.equal(
    saveTour(() => s, "dismissed"),
    false,
  );
  assert.equal(s.values.get("appearance"), "keep");
  assert.equal(
    saveTour(() => {
      throw Error("unavailable");
    }, "completed"),
    false,
  );
});

test("Help replay can start at step one without deleting a valid exit marker", () => {
  const s = store();
  saveTour(() => s, "completed");
  const original = s.values.get(tourKey);
  let current = 0;
  current = tourStep(current, 1);
  assert.equal(current, 1);
  assert.equal(s.values.get(tourKey), original);
  assert.equal(s.writes.length, 1);
});

test("double click and held-key bursts advance only once; later deliberate clicks work", () => {
  const accept = stepGate();
  let step = 0;
  for (const time of [10, 11, 50, 200])
    if (accept(time)) step = tourStep(step, 1);
  assert.equal(step, 1);
  assert.equal(accept(400, true), false);
  if (accept(500)) step = tourStep(step, 1);
  assert.equal(step, 2);
  assert.equal(accept(NaN), false);
});

test("links stay within existing read-navigation destinations, never recovery or writers", () => {
  const allowed = [
    "projects",
    "employees",
    "crews",
    "rigs",
    "calendars",
    "availability",
    "job-schedule",
    "employee-week",
  ];
  for (const s of tourSteps)
    for (const link of s.links) assert.ok(allowed.includes(link.destination));
  assert.equal(tourSteps[7].links.length, 0);
  assert.equal(tourSteps[6].links[0].destination, "job-schedule");
});

test("instructions disclose pending, synthetic dependencies, legacy identity and future export", () => {
  assert.match(tourSteps[0].safety, /not confirmed dispatch/);
  assert.match(tourSteps[3].safety, /do not prove new Full Day/);
  assert.match(tourSteps[4].safety, /different records/);
  assert.match(tourSteps[6].how, /synthetic review JSON/);
  assert.match(tourSteps[6].safety, /never updates B\/C/);
  assert.match(tourSteps[7].safety, /Production Restore.*remain closed/);
  assert.match(tourSteps[8].safety, /Future Update after the first customer/);
});
