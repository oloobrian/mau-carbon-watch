import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { test } from "node:test";
import { unzipSync, strFromU8 } from "fflate";
import { PDFDocument } from "pdf-lib";
import { requestDemo, syntheticComparison } from "../src/staticDemo.js";
import { makeExcel, makePdf } from "../src/staticReports.js";

const fixture = JSON.parse(await readFile(new URL("../../data/samples/synthetic-comparisons.json", import.meta.url), "utf8"));

test("browser synthetic results match backend-generated fixtures", async () => {
  const levels = new Set();
  for (const { request, expected } of fixture.cases) {
    const result = await syntheticComparison(request);
    for (const [key, value] of Object.entries(expected)) assert.equal(result[key], value, key);
    assert.equal(result.demo, true);
    assert.equal(result.map_tile_url, null);
    levels.add(result.warning);
  }
  assert.deepEqual([...levels].sort(), ["green", "orange", "red", "yellow"]);
});

test("invalid periods and regions fail and public administration stays disabled", async () => {
  const { request } = fixture.cases[0];
  await assert.rejects(syntheticComparison({ ...request, block: "Unknown" }), /supported forest region/);
  await assert.rejects(syntheticComparison({ ...request, current_month: request.previous_month }), /previous period/);
  await assert.rejects(syntheticComparison({ ...request, current_month: { start: "2024-02-30", end: "2024-03-01" } }), /valid calendar dates/);
  assert.equal((await requestDemo("/health")).demo_mode, true);
  assert.equal((await requestDemo("/admin/status")).admin_enabled, false);
  await assert.rejects(requestDemo("/admin/thresholds", { method: "PUT" }), /disabled/);
});

test("browser exports are valid synthetic XLSX and PDF documents", async () => {
  const result = await syntheticComparison(fixture.cases[0].request);
  const archive = unzipSync(makeExcel(result));
  const content = strFromU8(archive["xl/worksheets/sheet1.xml"]);
  assert.match(content, /Synthetic demonstration/);
  assert.match(content, /Previous carbon density/);
  assert.ok(archive["[Content_Types].xml"]);
  const doc = await PDFDocument.load(await makePdf(result));
  assert.equal(doc.getPageCount(), 1);
  assert.match(doc.getTitle(), /Synthetic/);
});
