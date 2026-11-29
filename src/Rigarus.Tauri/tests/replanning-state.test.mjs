import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  chainQuery,
  chainFlags,
  ChainReviewState,
  chainDeadline,
} from "../src/replanning-state.ts";
const profile = "994f49a4-f255-498c-986e-9317d9294cd5";
const raw = {
  contract: "rigarus-synthetic-fs-calendar-days-v1",
  nodes: [{ work_item_id: 1, expected_project_id: 1, remaining: null }],
  edges: [],
  replacements: [],
  traversal_order: [1],
  dependency_coverage_complete: false,
};
test("explicit positive effort overrides only source review; no mutation or policy inference", () => {
  const text = JSON.stringify(raw);
  const q = chainQuery(text, 1, 1, "8", true, profile, "EarliestFinish");
  assert.deepEqual(q.nodes[0].remaining, {
    days: 8,
    confirmed_by_operator: true,
  });
  assert.equal(q.expected_database_identity, profile);
  assert.deepEqual(q.changed_work_item_ids, [1]);
  assert.equal(q.dependency_coverage_complete, false);
  assert.equal(JSON.stringify(raw), text);
});
test("both sorts retain explicit scope and no automatic saved operation", () => {
  for (const order of ["EarliestFinish", "EarliestStart"]) {
    const q = chainQuery(JSON.stringify(raw), 1, 1, "2", true, profile, order);
    assert.equal(q.order, order);
    assert.equal(q.max_options, 3);
    assert.ok(!("apply" in q));
  }
});
test("unconfirmed empty zero fractional unknown scope cannot compute", () => {
  for (const days of ["", "0", "-1", "2.5", "9007199254740992"]) {
    assert.throws(() =>
      chainQuery(
        JSON.stringify(raw),
        1,
        1,
        days,
        true,
        profile,
        "EarliestFinish",
      ),
    );
  }
  assert.throws(
    () => chainQuery("", 1, 1, "2", true, profile, "EarliestFinish"),
    /Dependencies not confirmed/,
  );
  assert.throws(() =>
    chainQuery(
      JSON.stringify(raw),
      1,
      1,
      "2",
      false,
      profile,
      "EarliestFinish",
    ),
  );
  assert.throws(() =>
    chainQuery(JSON.stringify(raw), 2, 1, "2", true, profile, "EarliestFinish"),
  );
});
test("another database profile and oversized/incorrect review fail closed", () => {
  for (const r of [
    { ...raw, expected_database_identity: "other" },
    { ...raw, contract: "production" },
    { ...raw, nodes: Array(65).fill(raw.nodes[0]) },
  ]) {
    assert.throws(() =>
      chainQuery(JSON.stringify(r), 1, 1, "2", true, profile, "EarliestFinish"),
    );
  }
  assert.throws(() =>
    chainQuery(" ".repeat(1900001), 1, 1, "2", true, profile, "EarliestFinish"),
  );
});
test("no fabricated Passed/Apply/Publish or wrong response version accepted", () => {
  const r = {
    format: "rigarus-chain-desktop-v2",
    validation_status: "Pending",
    applyable: false,
    publishable: false,
  };
  assert.ok(chainFlags(r));
  for (const patch of [
    { validation_status: "Passed" },
    { applyable: true },
    { publishable: true },
    { format: "wrong" },
  ])
    assert.equal(chainFlags({ ...r, ...patch }), false);
});
test("edits and cancel invalidate late results; Stale stays sticky until recompute", () => {
  const s = new ChainReviewState();
  const ticket = s.recompute();
  assert.ok(s.epoch.current(ticket));
  s.edit();
  assert.equal(s.epoch.current(ticket), false);
  assert.equal(s.observe("Current"), "Stale");
  s.recompute();
  assert.equal(s.observe("Current"), "Current");
  assert.equal(s.observe("Stale"), "Stale");
  assert.throws(() => s.observe("Unknown"));
});
test("bounded timeout rejects; late reply does not turn failure into success", async () => {
  let resolve;
  const p = new Promise((r) => (resolve = r));
  await assert.rejects(chainDeadline(p, 5), /timed out/);
  resolve("late");
  assert.equal(await chainDeadline(Promise.resolve("ok"), 50), "ok");
});
test("real UI integrates beside single impact, complete lists, focus-safe Dialog and no write entry", () => {
  const ui = readFileSync(
    new URL("../src/replanning-preview.tsx", import.meta.url),
    "utf8",
  );
  const parent = readFileSync(
    new URL("../src/day-recommendation-preview.tsx", import.meta.url),
    "utf8",
  );
  assert.match(parent, /Preview Downstream Impact/);
  assert.match(parent, /Preview Impact/);
  for (const phrase of [
    "Read-only preview",
    "Unknown Lock Evidence",
    "Not recorded",
    "No Candidate",
    "aria-live",
    "skipped_dates.map",
    "checks.map",
    "protected_assignments",
  ]) {
    assert.ok(ui.includes(phrase), phrase);
  }
  assert.match(ui, /<Dialog/);
  assert.doesNotMatch(ui, /action:\s*"(?:apply|submit|restore|publish)"/);
  assert.doesNotMatch(ui, /<button[^>]*>\s*(?:Apply|Publish|Chain Save)/);
});

test("JSON syntax identifies line/column and does not submit incomplete input", () => {
  assert.throws(
    () =>
      chainQuery('{\n"nodes": [}', 1, 1, "8", true, profile, "EarliestFinish"),
    /line 2, column/,
  );
  for (const [key, message] of [
    ["nodes", /missing nodes/],
    ["edges", /missing edges/],
    ["replacements", /missing replacements/],
  ]) {
    const q = { ...raw };
    delete q[key];
    assert.throws(
      () =>
        chainQuery(
          JSON.stringify(q),
          1,
          1,
          "8",
          true,
          profile,
          "EarliestFinish",
        ),
      message,
    );
  }
});
test("wrong JSON root and malformed nodes explain scope without weakening server", () => {
  for (const r of [null, [], 2])
    assert.throws(
      () =>
        chainQuery(
          JSON.stringify(r),
          1,
          1,
          "8",
          true,
          profile,
          "EarliestFinish",
        ),
      /JSON object/,
    );
  assert.throws(
    () =>
      chainQuery(
        JSON.stringify({ ...raw, nodes: [null] }),
        1,
        1,
        "8",
        true,
        profile,
        "EarliestFinish",
      ),
    /nodes/,
  );
});
test("old A8 and refresh tickets cannot replace A2 or a closed review", async () => {
  const s = new ChainReviewState();
  const old = s.recompute();
  s.edit();
  const next = s.recompute();
  assert.equal(s.epoch.current(old), false);
  assert.equal(s.epoch.current(next), true);
  s.edit();
  assert.equal(s.epoch.current(next), false);
});
test("duplicate-current observations never revive sticky Stale after input edit", () => {
  const s = new ChainReviewState();
  s.recompute();
  assert.equal(s.observe("Current"), "Current");
  s.edit();
  for (let i = 0; i < 10; i++) assert.equal(s.observe("Current"), "Stale");
});
