// Actual TSX component SSR contracts, no browser/native/IPC or persistence mock.
import assert from "node:assert/strict";
import test, { after } from "node:test";
import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { createServer } from "vite";

const server = await createServer({
  configFile: false,
  appType: "custom",
  server: { middlewareMode: true, watch: null, hmr: false },
  optimizeDeps: { noDiscovery: true, include: [] },
  logLevel: "silent",
});
after(() => server.close());
const { EmployeeForm } = await server.ssrLoadModule("/src/employee-form.tsx");
const { emptyEmployee } = await server.ssrLoadModule(
  "/src/employee-foundation.ts",
);
function render(patch = {}) {
  const { draft: changes, ...props } = patch;
  return renderToStaticMarkup(
    React.createElement(EmployeeForm, {
      draft: {
        ...emptyEmployee(),
        name: "Synthetic Employee",
        skill_level: 2,
        ...changes,
      },
      crews: [],
      foundation: {
        reason: "Synthetic storage upgrade required",
        tags: [],
        presets: [],
      },
      busy: false,
      uncertain: false,
      duplicates: [],
      duplicateReviewed: false,
      onDuplicateReview() {},
      onChange() {},
      onCancel() {},
      onSubmit() {},
      ...props,
    }),
  );
}
test("zero-Crew form is available with optional Unassigned selection and honest save block", () => {
  const html = render();
  assert.match(
    html,
    /<select id="employee-home-crew"><option value="" selected="">Unassigned/,
  );
  assert.match(html, /<button disabled=""[^>]*>Save employee/);
  assert.match(html, /storage upgrade required/);
  assert.match(html, /No crews exist yet/);
});
test("existing crew scalar form can save without pretending extended storage is ready", () => {
  const html = render({
    draft: { home_crew_id: 7 },
    crews: [{ id: 7, name: "Synthetic Civil", active: true }],
  });
  assert.match(html, /<button>Save employee<\/button>/);
  assert.match(html, /Saved presets require the employee storage upgrade/);
});
test("draft skill chips are explicitly unsaved and escaped", () => {
  const html = render({ draft: { new_tag_names: ["<img src=x>"] } });
  assert.match(html, /&lt;img src=x&gt;/);
  assert.doesNotMatch(html, /<img src=x>/);
  assert.match(html, /New · not saved/);
  assert.match(html, /Nothing|Nothing is added/);
});
test("unknown outcome disables fields and does not offer Retry Save", () => {
  const html = render({ uncertain: true });
  assert.match(html, /<fieldset disabled="">/);
  assert.match(html, /Save outcome is unknown/);
  assert.doesNotMatch(html, /Retry Save/);
});
test("missing source observation is not rendered as an empty crew catalogue", () => {
  const html = render({ foundation: undefined });
  assert.doesNotMatch(html, /No crews exist yet/);
  assert.match(html, /storage status must be loaded/);
});
