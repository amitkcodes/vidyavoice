// Build the IJERT-style Word version of docs/IJERT_Paper_v4.md
// usage: node build_docx.js IJERT_Paper_v4.md out.docx
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, BorderStyle,
  AlignmentType, ShadingType, SectionType, LevelFormat, Header, Footer, PageNumber, HeadingLevel, VerticalAlign,
} = require("docx");

const [src, out] = process.argv.slice(2);
const dir = path.dirname(path.resolve(src));
const lines = fs.readFileSync(src, "utf8").split(/\r?\n/);

const FONT = "Times New Roman";
const MONO = "Courier New";
const PAGE_W = 11906, MARGIN_LR = 893, GAP = 360;
const TEXT_W = PAGE_W - 2 * MARGIN_LR;              // 10120
const COL_W = Math.floor((TEXT_W - GAP) / 2);        // 4880
const ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"];

// ── inline markdown → TextRuns
function runs(text, base = {}) {
  const out = [];
  text = text.replace(/\\\*/g, "\u0001");
  text = text.replace(/Sections? (\d+)\.(\d+)/g, (m, x, y) => `Section ${ROMAN[+x]}-${String.fromCharCode(64 + +y)}`)
             .replace(/Section (\d+)(?![\d.-])/g, (m, x) => `Section ${ROMAN[+x]}`);
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0, m;
  const push = (t, o) => { if (t) out.push(new TextRun({ text: t.replace(/\u0001/g, "*"), font: FONT, ...base, ...o })); };
  while ((m = re.exec(text))) {
    push(text.slice(last, m.index), {});
    const t = m[0];
    if (t.startsWith("**")) push(t.slice(2, -2), { bold: true });
    else if (t.startsWith("`")) push(t.slice(1, -1), { font: MONO, size: Math.max(14, (base.size || 20) - 3) });
    else push(t.slice(1, -1), { italics: true });
    last = m.index + t.length;
  }
  push(text.slice(last), {});
  return out;
}

// ── document state
const sections = [];
let cur = [];          // children of current section
let curCols = 1;
function flush(nextCols) {
  if (cur.length) sections.push({ cols: curCols, children: cur });
  cur = []; curCols = nextCols;
}
let tableNo = 0, figNo = 0, listInstance = 0;
let inAbstract = false;
const body = (text, opts = {}) => new Paragraph({
  alignment: AlignmentType.JUSTIFIED, spacing: { after: 60, line: 240 }, indent: opts.noIndent ? undefined : { firstLine: 202 },
  children: runs(text, { size: opts.size || 20, bold: opts.bold, italics: opts.italics }),
});

// ── parse
let i = 0;
// title + authors
const title = lines[i++].replace(/^#\s+/, "");
const authors = [];
while (i < lines.length && !lines[i].startsWith("## ")) { if (lines[i].trim()) authors.push(lines[i].trim()); i++; }
cur.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
  children: [new TextRun({ text: title, font: FONT, size: 40, bold: true })] }));
authors.forEach((a, k) => cur.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: k === authors.length - 1 ? 240 : 20 },
  children: runs(a, { size: k === 0 ? 22 : 18, italics: k > 0 }) })));
flush(2);

let h1 = 0, h2 = 0;
while (i < lines.length) {
  const L = lines[i];
  if (!L.trim()) { i++; continue; }

  if (L.startsWith("## ")) {
    let t = L.slice(3).trim();
    inAbstract = /^abstract$/i.test(t);
    if (inAbstract) { i++; continue; }
    h2 = 0;
    const m = t.match(/^(\d+)\.\s+(.*)$/);
    const label = m ? `${ROMAN[+m[1]]}. ${m[2].toUpperCase()}` : t.toUpperCase();
    cur.push(new Paragraph({ heading: HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER, spacing: { before: 200, after: 100 }, keepNext: true,
      children: [new TextRun({ text: label, font: FONT, size: 20, smallCaps: false, bold: false })] }));
    i++; continue;
  }
  if (L.startsWith("### ")) {
    let t = L.slice(4).trim();
    const m = t.match(/^(\d+)\.(\d+)\s+(.*)$/);
    const label = m ? `${String.fromCharCode(64 + +m[2])}. ${m[3]}` : t;
    cur.push(new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 120, after: 60 }, keepNext: true,
      children: [new TextRun({ text: label, font: FONT, size: 20, italics: true })] }));
    i++; continue;
  }
  if (L.startsWith("**Keywords:**")) {
    cur.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { before: 60, after: 160 },
      children: [new TextRun({ text: "Keywords—", font: FONT, size: 18, bold: true, italics: true }),
        ...runs(L.replace("**Keywords:**", "").trim(), { size: 18, bold: true })] }));
    inAbstract = false; i++; continue;
  }
  // image → full-width figure
  const im = L.match(/^!\[(.*)\]\((.*)\)\s*$/);
  if (im) {
    figNo++;
    const file = path.join(dir, im[2]);
    const buf = fs.readFileSync(file);
    const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
    const W = 660, H = Math.round(h * W / w);
    flush(1);
    cur.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 40 }, keepNext: true,
      children: [new ImageRun({ data: buf, type: "png", transformation: { width: W, height: H },
        altText: { title: `Fig. ${figNo}`, description: im[1], name: `fig${figNo}` } })] }));
    cur.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
      children: [new TextRun({ text: `Fig. ${figNo}. `, font: FONT, size: 16, bold: true }), new TextRun({ text: im[1], font: FONT, size: 16 })] }));
    flush(2);
    i++; continue;
  }
  // code block
  if (L.startsWith("```")) {
    i++;
    const code = [];
    while (i < lines.length && !lines[i].startsWith("```")) code.push(lines[i++]);
    i++;
    code.forEach((c, k) => cur.push(new Paragraph({
      shading: { type: ShadingType.CLEAR, color: "auto", fill: "F2F2F2" }, keepLines: true, keepNext: k < code.length - 1,
      spacing: { before: k === 0 ? 60 : 0, after: k === code.length - 1 ? 100 : 0, line: 220 },
      children: [new TextRun({ text: c.replace(/ /g, " ") || " ", font: MONO, size: 13 })] })));
    continue;
  }
  // table
  if (L.startsWith("|")) {
    const rows = [];
    while (i < lines.length && lines[i].startsWith("|")) {
      const cells = lines[i].trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
      if (!cells.every(c => /^:?-+:?$/.test(c))) rows.push(cells);
      i++;
    }
    while (i < lines.length && !lines[i].trim()) i++;
    let cap = "";
    if (i < lines.length && lines[i].startsWith("Table:")) { cap = lines[i].slice(6).trim(); i++; }
    tableNo++;
    cur.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
      children: [new TextRun({ text: `TABLE ${ROMAN[tableNo]}.  `, font: FONT, size: 16 }),
        new TextRun({ text: cap.toUpperCase(), font: FONT, size: 16 })] }));
    const n = rows[0].length;
    const lens = Array.from({ length: n }, (_, c) => Math.max(...rows.map(r => (r[c] || "").replace(/\*\*/g, "").length)));
    const wts = lens.map(x => Math.max(5, Math.min(x, 45)));
    const sum = wts.reduce((a, b) => a + b, 0);
    let cw = wts.map(x => Math.floor(COL_W * x / sum));
    cw[n - 1] += COL_W - cw.reduce((a, b) => a + b, 0);
    const brd = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
    const borders = { top: brd, bottom: brd, left: brd, right: brd };
    cur.push(new Table({
      width: { size: COL_W, type: WidthType.DXA }, columnWidths: cw,
      rows: rows.map((r, ri) => new TableRow({
        tableHeader: ri === 0, cantSplit: true,
        children: r.map((c, ci) => new TableCell({
          width: { size: cw[ci], type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
          margins: { top: 30, bottom: 30, left: 60, right: 60 },
          shading: ri === 0 ? { type: ShadingType.CLEAR, color: "auto", fill: "E7E6E6" } : undefined,
          children: [new Paragraph({ alignment: ci === 0 ? AlignmentType.LEFT : AlignmentType.CENTER,
            children: runs(c, { size: 15, bold: ri === 0 }) })],
        })),
      })),
    }));
    cur.push(new Paragraph({ spacing: { after: 80 }, children: [] }));
    continue;
  }
  // lists
  if (/^(\s*)(-|\d+\.)\s+/.test(L)) {
    listInstance++;
    const numbered = /^\s*\d+\./.test(L);
    while (i < lines.length && /^(\s*)(-|\d+\.)\s+/.test(lines[i])) {
      const m = lines[i].match(/^(\s*)(-|\d+\.)\s+(.*)$/);
      const lvl = m[1].length >= 2 ? 1 : 0;
      const isNum = /\d+\./.test(m[2]);
      cur.push(new Paragraph({
        numbering: { reference: isNum ? "num" : "bul", level: lvl, instance: isNum ? listInstance : undefined },
        alignment: AlignmentType.JUSTIFIED, spacing: { after: 30 },
        children: runs(m[3], { size: inAbstract ? 18 : 20, bold: inAbstract }),
      }));
      i++;
    }
    continue;
  }
  // references
  if (/^\[\d+\]/.test(L)) {
    cur.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 40 }, indent: { left: 360, hanging: 360 },
      children: runs(L.trim(), { size: 16 }) }));
    i++; continue;
  }
  // paragraph (join wrapped lines)
  let p = L.trim();
  i++;
  while (i < lines.length && lines[i].trim() && !/^(#|\||!\[|```|\s*-\s|\s*\d+\.\s|\[\d+\]|Table:)/.test(lines[i])) p += " " + lines[i++].trim();
  if (inAbstract) {
    const first = !cur.some(x => x.__abs);
    const para = new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 60 },
      children: [...(first ? [new TextRun({ text: "Abstract—", font: FONT, size: 18, bold: true, italics: true })] : []),
        ...runs(p, { size: 18, bold: true })] });
    para.__abs = true;
    cur.push(para);
  } else cur.push(body(p));
}
flush(2);

const numbering = { config: [
  { reference: "bul", levels: [
    { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 300, hanging: 200 } } } },
    { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 600, hanging: 200 } } } } ] },
  { reference: "num", levels: [
    { level: 0, format: LevelFormat.DECIMAL, text: "%1)", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 340, hanging: 260 } } } },
    { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 640, hanging: 200 } } } } ] },
] };

const header = new Header({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
  border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "808080", space: 2 } },
  children: [new TextRun({ text: "International Journal of Engineering Research & Technology (IJERT)  ·  ISSN: 2278-0181", font: FONT, size: 16, italics: true })] })] });
const footer = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
  children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16 })] })] });

const doc = new Document({
  creator: "VidyaVoice", title: title, description: "IJERT manuscript",
  styles: {
    default: { document: { run: { font: FONT, size: 20 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 20 }, paragraph: { outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 20, italics: true }, paragraph: { outlineLevel: 1 } },
    ],
  },
  numbering,
  sections: sections.map((s, k) => ({
    properties: {
      type: k === 0 ? undefined : SectionType.CONTINUOUS,
      page: { size: { width: PAGE_W, height: 16838 }, margin: { top: 1080, bottom: 1300, left: MARGIN_LR, right: MARGIN_LR, header: 500, footer: 600 } },
      column: s.cols === 2 ? { count: 2, space: GAP, equalWidth: true } : { count: 1 },
    },
    headers: { default: header }, footers: { default: footer },
    children: s.children,
  })),
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(out, b); console.log("wrote", out, sections.length, "sections,", tableNo, "tables,", figNo, "figures"); });
