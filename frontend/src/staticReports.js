import { strToU8, zipSync } from "fflate";
import { PDFDocument, StandardFonts, rgb } from "pdf-lib";

function reportRows(result) {
  const period = ({ start, end }) => `${start} to ${end}`;
  return [
    ["Selected area", result.area_label],
    ["Data mode", "Synthetic demonstration"],
    ["Previous period", period(result.previous_period)],
    ["Current period", period(result.current_period)],
    ["Previous carbon density (t C/ha)", result.previous_carbon],
    ["Current carbon density (t C/ha)", result.current_carbon],
    ["Change in modeled density (t C/ha)", result.carbon_change],
    ["Percentage change (%)", result.percentage_change],
    ["Status", result.status],
    ["Warning", result.warning.toUpperCase()],
    ["Recommended action", result.recommended_action],
    ["Summary", result.message],
    ["Interpretation", "Use for exploratory demonstration. Field verification is recommended before acting."],
  ];
}

const escapeXml = (value) => String(value).replace(/[&<>"']/g, (character) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&apos;",
})[character]);

// Minimal standards-based XLSX workbook. Text is explicitly stored as inline strings,
// including action text, so spreadsheet programs never interpret it as a formula.
export function makeExcel(result) {
  const rows = [["Mau Carbon Watch - Monitoring Report"], ["Field", "Value"], ...reportRows(result)];
  const sheetRows = rows.map((row, index) => {
    const cells = row.map((value, column) => {
      const ref = `${column === 0 ? "A" : "B"}${index + 1}`;
      if (typeof value === "number" && Number.isFinite(value)) return `<c r="${ref}"><v>${value}</v></c>`;
      return `<c r="${ref}" t="inlineStr"><is><t xml:space="preserve">${escapeXml(value)}</t></is></c>`;
    }).join("");
    return `<row r="${index + 1}">${cells}</row>`;
  }).join("");
  const spreadsheet = "http://schemas.openxmlformats.org/spreadsheetml/2006/main";
  const relationship = "http://schemas.openxmlformats.org/officeDocument/2006/relationships";
  const packageRelationship = "http://schemas.openxmlformats.org/package/2006/relationships";
  const xml = (content) => strToU8('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + content);
  return zipSync({
    "[Content_Types].xml": xml('<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>'),
    "_rels/.rels": xml(`<Relationships xmlns="${packageRelationship}"><Relationship Id="rId1" Type="${relationship}/officeDocument" Target="xl/workbook.xml"/></Relationships>`),
    "xl/workbook.xml": xml(`<workbook xmlns="${spreadsheet}" xmlns:r="${relationship}"><sheets><sheet name="Carbon Report" sheetId="1" r:id="rId1"/></sheets></workbook>`),
    "xl/_rels/workbook.xml.rels": xml(`<Relationships xmlns="${packageRelationship}"><Relationship Id="rId1" Type="${relationship}/worksheet" Target="worksheets/sheet1.xml"/></Relationships>`),
    "xl/worksheets/sheet1.xml": xml(`<worksheet xmlns="${spreadsheet}"><cols><col min="1" max="1" width="42" customWidth="1"/><col min="2" max="2" width="80" customWidth="1"/></cols><sheetData>${sheetRows}</sheetData></worksheet>`),
  });
}

function wrap(text, font, size, width) {
  const lines = [];
  let line = "";
  for (const word of String(text).split(/\s+/)) {
    const candidate = line ? line + " " + word : word;
    if (line && font.widthOfTextAtSize(candidate, size) > width) {
      lines.push(line);
      line = word;
    } else {
      line = candidate;
    }
  }
  if (line) lines.push(line);
  return lines;
}

export async function makePdf(result) {
  const doc = await PDFDocument.create();
  const page = doc.addPage([595.28, 841.89]);
  const font = await doc.embedFont(StandardFonts.Helvetica);
  const bold = await doc.embedFont(StandardFonts.HelveticaBold);
  const green = rgb(0.09, 0.40, 0.20);
  const slate = rgb(0.15, 0.20, 0.26);
  page.drawText("Mau Carbon Watch", { x: 40, y: 792, size: 22, font: bold, color: green });
  page.drawText("Monitoring report - Synthetic demonstration", { x: 40, y: 766, size: 13, font, color: slate });
  let y = 733;
  for (const [label, value] of reportRows(result)) {
    const lines = wrap(value, font, 10, 290);
    page.drawText(label, { x: 40, y, size: 10, font: bold, color: slate });
    for (const line of lines) {
      page.drawText(line, { x: 260, y, size: 10, font, color: slate });
      y -= 14;
    }
    y -= 12;
  }
  doc.setTitle("Mau Carbon Watch - Synthetic Monitoring Report");
  return doc.save();
}

export async function downloadSyntheticReport(result, format) {
  if (!result.demo) throw new Error("A synthetic comparison is required.");
  const isPdf = format === "pdf";
  const bytes = isPdf ? await makePdf(result) : makeExcel(result);
  const type = isPdf ? "application/pdf" : "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
  const url = URL.createObjectURL(new Blob([bytes], { type }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `mau_carbon_synthetic.${format}`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 3000);
}
