// make_docx.js — 把 METHODS-DRAFT.md 转成 Word (.docx)，含表格与嵌入图。
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow,
  TableCell, WidthType, ImageRun, AlignmentType, BorderStyle, ShadingType,
} = require("D:/docxbuild/node_modules/docx");

const MD = process.argv[2] || "D:/evidence-schema/experiments/anchor-hallucination/METHODS-DRAFT.md";
const OUT = process.argv[3] || "D:/evidence-schema/experiments/anchor-hallucination/METHODS-DRAFT.docx";
const dir = path.dirname(MD);
const lines = fs.readFileSync(MD, "utf8").replace(/\r\n/g, "\n").split("\n");

// 读 PNG 真实宽高（IHDR），按比例缩放显示，避免拉伸
function pngSize(buf) {
  return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
}
const TARGET_W = 470; // 显示宽度(px)

// 行内解析：**粗体** `代码` *斜体*
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g;
  let last = 0, m;
  const push = (t, opt) => { if (t) out.push(new TextRun({ text: t, ...base, ...opt })); };
  while ((m = re.exec(text)) !== null) {
    push(text.slice(last, m.index));
    const tok = m[0];
    if (tok.startsWith("**")) push(tok.slice(2, -2), { bold: true });
    else if (tok.startsWith("`")) push(tok.slice(1, -1), { font: "Consolas" });
    else if (tok.startsWith("*")) push(tok.slice(1, -1), { italics: true });
    last = m.index + tok.length;
  }
  push(text.slice(last));
  if (out.length === 0) out.push(new TextRun({ text: "", ...base }));
  return out;
}

function makeTable(rows) {
  const ncol = rows[0].length;
  const total = 9026;
  const cw = Math.floor(total / ncol);
  const columnWidths = Array(ncol).fill(cw);
  const trs = rows.map((cells, ri) => new TableRow({
    tableHeader: ri === 0,
    children: cells.map((c) => new TableCell({
      width: { size: cw, type: WidthType.DXA },
      shading: ri === 0 ? { type: ShadingType.CLEAR, fill: "E8EEF7" } : undefined,
      margins: { top: 40, bottom: 40, left: 80, right: 80 },
      children: [new Paragraph({ children: runs(c, ri === 0 ? { bold: true } : {}), spacing: { after: 0 } })],
    })),
  }));
  return new Table({ columnWidths, width: { size: total, type: WidthType.DXA }, rows: trs });
}

const children = [];
let i = 0;
while (i < lines.length) {
  const line = lines[i];
  const t = line.trim();

  if (t === "" || t === "---") { i++; continue; }

  // 表格块
  if (t.startsWith("|")) {
    const block = [];
    while (i < lines.length && lines[i].trim().startsWith("|")) {
      const raw = lines[i].trim().replace(/^\||\|$/g, "");
      const cells = raw.split("|").map((s) => s.trim());
      if (!/^[-: ]+$/.test(cells.join(""))) block.push(cells);
      i++;
    }
    if (block.length) children.push(makeTable(block));
    children.push(new Paragraph({ text: "", spacing: { after: 60 } }));
    continue;
  }

  // 图片
  let m = t.match(/^!\[(.*?)\]\((.*?)\)/);
  if (m) {
    const p = path.join(dir, m[2]);
    if (fs.existsSync(p)) {
      const buf = fs.readFileSync(p);
      const dim = pngSize(buf);
      const w = TARGET_W, h = Math.round(TARGET_W * dim.h / dim.w);
      children.push(new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 80, after: 40 },
        children: [new ImageRun({ type: "png", data: buf, transformation: { width: w, height: h } })],
      }));
      children.push(new Paragraph({
        alignment: AlignmentType.CENTER, spacing: { after: 120 },
        children: runs(m[1], { italics: true, size: 18, color: "555555" }),
      }));
    } else {
      children.push(new Paragraph({ children: runs("[缺图: " + m[2] + "]") }));
    }
    i++; continue;
  }

  // 标题
  m = t.match(/^(#{1,6})\s+(.*)/);
  if (m) {
    const lvl = m[1].length;
    const map = { 1: HeadingLevel.HEADING_1, 2: HeadingLevel.HEADING_2, 3: HeadingLevel.HEADING_3, 4: HeadingLevel.HEADING_4 };
    children.push(new Paragraph({ heading: map[lvl] || HeadingLevel.HEADING_4, spacing: { before: 120, after: 60 }, children: runs(m[2]) }));
    i++; continue;
  }

  // 引用块
  if (t.startsWith(">")) {
    children.push(new Paragraph({
      indent: { left: 360 }, spacing: { after: 40 },
      border: { left: { style: BorderStyle.SINGLE, size: 12, color: "9AA7B8", space: 8 } },
      children: runs(t.replace(/^>\s?/, ""), { italics: true, color: "444444" }),
    }));
    i++; continue;
  }

  // 无序列表
  m = t.match(/^[-*]\s+(.*)/);
  if (m) { children.push(new Paragraph({ bullet: { level: 0 }, spacing: { after: 30 }, children: runs(m[1]) })); i++; continue; }

  // 有序列表
  m = t.match(/^(\d+)\.\s+(.*)/);
  if (m) { children.push(new Paragraph({ spacing: { after: 30 }, children: runs(m[1] + ". " + m[2]) })); i++; continue; }

  // 普通段落
  children.push(new Paragraph({ spacing: { after: 60 }, children: runs(t) }));
  i++;
}

const doc = new Document({
  styles: { default: { document: { run: { font: "Microsoft YaHei", size: 22 } } } },
  sections: [{ properties: { page: { margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 } } }, children }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("DOCX_WRITTEN", OUT, buf.length, "bytes"); });
