/*
 * Build the Aavishkar podium deck (16:9) for Pocket CA.
 *
 *   NODE_PATH=<dir with pptxgenjs and sharp in node_modules> node docs/aavishkar/deck/build_deck.js
 *
 * Output: docs/aavishkar/out/deck.pptx (gitignored).
 * Numbers: research/results.json and facts.md; estimates are labelled on the slide.
 * First slide follows Annexure-2. No names, college or links anywhere.
 */
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const sharp = require("sharp");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "out", "deck.pptx");
const IMG = path.join(ROOT, "poster", "img");
const SKILL_THEME = process.env.APPLY_THEME; // path to the pptx skill's apply_theme.js

const THEME = {
  name: "Pocket CA",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "14213D", lt1: "FFFFFF", dk2: "0B2545", lt2: "F5F8FC",
    accent1: "0B6B5F", accent2: "6ED3B9", accent3: "13315C", accent4: "8A5E00",
    accent5: "A1291B", accent6: "23663A", hlink: "0B6B5F", folHlink: "13315C",
  },
};
const HEX = { ink: "14213D", ink2: "3A4A63", mute: "5F6E84", line: "DCE3ED", soft: "EAF0F7",
  teal: "0B6B5F", tealSoft: "DFF1EC", mint: "6ED3B9", navy: "0B2545", navyText: "D6E4F5",
  okBg: "E3F1E6", okFg: "23663A", noBg: "FBE4E1", noFg: "A1291B", waitBg: "FBF0D9", waitFg: "7A5200",
  warnBg: "FFF7E6", warn: "8A5E00", grey: "8C9AAE" };

// ---------- icons: Lucide symbols (same set as the poster) rasterised to PNG ----------
const SPRITE = fs.readFileSync(path.join(__dirname, "icons.svg"), "utf8");
async function icon(name, color) {
  const m = SPRITE.match(new RegExp(`<symbol id="i-${name}" viewBox="0 0 24 24">(.*?)</symbol>`));
  if (!m) throw new Error("icon " + name);
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="256" height="256" fill="none"
    stroke="#${color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${m[1]}</svg>`;
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// ---------- phone mock-ups from real screenshots ----------
async function phone(file) {
  const W = 1170, H = 2400, B = 40, R = 150;
  const shot = await sharp(path.join(IMG, file)).extract({ left: 0, top: 0, width: W, height: H }).toBuffer();
  const mask = Buffer.from(`<svg width="${W}" height="${H}"><rect width="${W}" height="${H}" rx="${R - B}" fill="#fff"/></svg>`);
  const rounded = await sharp(shot).composite([{ input: mask, blend: "dest-in" }]).png().toBuffer();
  const frame = Buffer.from(`<svg width="${W + 2 * B}" height="${H + 2 * B}"><rect width="${W + 2 * B}" height="${H + 2 * B}" rx="${R}" fill="#1B1715"/></svg>`);
  const buf = await sharp(frame).composite([{ input: rounded, left: B, top: B }]).png().toBuffer();
  return { data: "image/png;base64," + buf.toString("base64"), ratio: (W + 2 * B) / (H + 2 * B) };
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
  pres.title = "Pocket CA";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  // ---------- layouts ----------
  pres.defineSlideMaster({
    title: "ANNEXURE", background: { color: "FFFFFF" }, objects: [],
  });
  pres.defineSlideMaster({
    title: "CONTENT", background: { color: "F5F8FC" },
    margin: [0.5, 0.6, 0.5, 0.6],
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9,
        fontSize: 32, bold: true, color: C.text1, valign: "middle", margin: 0 }, text: "" } },
      { text: { text: "Pocket CA", options: { x: 0.6, y: 7.05, w: 3, h: 0.3, fontSize: 10, color: HEX.mute, margin: 0 } } },
    ],
    slideNumber: { x: 12.3, y: 7.05, w: 0.45, h: 0.3, fontSize: 10, color: HEX.mute, align: "right" },
  });
  pres.defineSlideMaster({
    title: "DARK", background: { color: HEX.navy },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.4,
        fontSize: 44, bold: true, color: C.background1, valign: "middle", margin: 0 }, text: "" } },
    ],
    slideNumber: { x: 12.3, y: 7.05, w: 0.45, h: 0.3, fontSize: 10, color: HEX.navyText, align: "right" },
  });

  const T = (s, t) => s.addText(t, { placeholder: "title" });
  const text = (s, t, o) => s.addText(t, Object.assign({ isTextBox: true, margin: 0, fontSize: 16, color: HEX.ink2, valign: "top" }, o));
  const card = (s, x, y, w, h, o = {}) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, Object.assign({ x, y, w, h,
    fill: { color: "FFFFFF" }, line: { color: HEX.line, width: 0.75 }, rectRadius: 0.12 }, o));
  async function iconRow(s, x, y, name, head, body, w = 5.4) {
    s.addShape(pres.shapes.OVAL, { x, y, w: 0.62, h: 0.62, fill: { color: HEX.tealSoft }, line: { type: "none" } });
    s.addImage({ data: await icon(name, HEX.teal), x: x + 0.13, y: y + 0.13, w: 0.36, h: 0.36 });
    text(s, [{ text: head, options: { bold: true, color: HEX.ink, breakLine: true } }, { text: body }],
      { x: x + 0.85, y: y - 0.02, w, h: 0.9, fontSize: 16 });
  }

  // ======================= 1. Annexure-2 first slide =======================
  pres.addSection({ title: "Talk" });
  let s = pres.addSlide({ masterName: "ANNEXURE", sectionTitle: "Talk" });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.35, y: 0.3, w: 12.63, h: 6.9, fill: { type: "none" }, line: { color: "000000", width: 1 } });
  const tnr = { fontFace: "Times New Roman", bold: true, color: "000000", isTextBox: true, margin: 0 };
  s.addText("Aavishkar", Object.assign({ x: 0.5, y: 0.5, w: 12.33, h: 0.7, fontSize: 36, align: "center" }, tnr));
  s.addText("Inter-Collegiate / Institute / Department Research Convention",
    Object.assign({ x: 0.5, y: 1.2, w: 12.33, h: 0.45, fontSize: 20, align: "center" }, tnr));
  s.addText([{ text: "Category: " }, { text: "Commerce, Management and Law", options: { bold: false } }],
    Object.assign({ x: 0.7, y: 1.95, w: 7, h: 0.4, fontSize: 18 }, tnr));
  s.addText([{ text: "Level: " }, { text: "UG", options: { bold: false } }],
    Object.assign({ x: 9.6, y: 1.95, w: 3, h: 0.4, fontSize: 18, align: "right" }, tnr));
  s.addText("Pocket CA: Reading GST Invoices on a Phone to Protect the Input Tax Credit of Small Businesses",
    Object.assign({ x: 1.2, y: 2.75, w: 10.93, h: 2.4, fontSize: 40, align: "center", valign: "middle" }, tnr));
  s.addText("Slot No.: ________", Object.assign({ x: 0.5, y: 6.1, w: 12.33, h: 0.6, fontSize: 28, align: "center" }, tnr));
  s.addNotes("Introduce by slot number only. One line: we built and tested an app that reads a GST invoice from a phone photo and tells a small business whether its tax credit is safe, and what to do about it.");

  // ======================= 2. Problem =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Small businesses lose tax credit they never knew was at risk");
  card(s, 0.6, 1.5, 5.6, 4.3);
  text(s, "Every month, every invoice", { x: 0.9, y: 1.7, w: 5, h: 0.4, fontSize: 18, bold: true, color: HEX.ink });
  for (const [i, lab, ic] of [[0, "Supplier invoice", "receipt"], [1, "GSTR-2B", "landmark"]]) {
    const x = 0.9 + i * 3.05;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 2.3, w: 1.95, h: 1.55, fill: { color: HEX.soft }, line: { type: "none" }, rectRadius: 0.1 });
    s.addImage({ data: await icon(ic, "13315C"), x: x + 0.7, y: 2.45, w: 0.55, h: 0.55 });
    text(s, lab, { x, y: 3.15, w: 1.95, h: 0.5, fontSize: 15, bold: true, color: HEX.ink, align: "center" });
  }
  text(s, [{ text: "≠", options: { fontSize: 34, bold: true, breakLine: true } }, { text: "must match", options: { fontSize: 12, bold: true } }],
    { x: 2.85, y: 2.45, w: 1.1, h: 1.2, color: HEX.teal, align: "center" });
  [["Accept", HEX.okBg, HEX.okFg], ["Reject", HEX.noBg, HEX.noFg], ["Pending", HEX.waitBg, HEX.waitFg]].forEach(([l, bg, fg], i) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.9 + i * 1.72, y: 4.1, w: 1.6, h: 0.45, fill: { color: bg }, line: { type: "none" }, rectRadius: 0.22 });
    text(s, l, { x: 0.9 + i * 1.72, y: 4.1, w: 1.6, h: 0.45, fontSize: 14, bold: true, color: fg, align: "center", valign: "middle" });
  });
  text(s, "The owner must compare each invoice with the supplier’s filing and choose an action on the portal.",
    { x: 0.9, y: 4.75, w: 5.1, h: 0.9, fontSize: 14, color: HEX.ink2 });
  await iconRow(s, 6.75, 1.55, "scale", "Credit depends on the supplier", "Only invoices that appear in GSTR-2B count, since 2022");
  await iconRow(s, 6.75, 2.75, "landmark", "A decision on every invoice", "The Invoice Management System, since October 2024");
  await iconRow(s, 6.75, 3.95, "clock", "The window closes", "Credit missed by the November deadline is lost for good");
  await iconRow(s, 6.75, 5.15, "indian-rupee", "Help is costly", "An accountant charges ₹500 to ₹5,000 a month");
  text(s, "CGST Act sections 16(2)(aa) and 16(4); GSTN IMS advisory, 2024; published accountant fees, 2026",
    { x: 0.6, y: 6.55, w: 12, h: 0.3, fontSize: 10, color: HEX.mute });
  s.addNotes("The law changed in two steps. Since 2022 credit is allowed only if the supplier has reported the invoice. Since October 2024 the buyer has to act on every invoice in the Invoice Management System. Miss the November deadline and the credit is gone. An accountant costs five hundred to five thousand rupees a month, so many small owners simply do not check.");

  // ======================= 3. Question, hypothesis, objectives =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Research question");
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.5, w: 12.1, h: 1.6, fill: { color: HEX.navy }, line: { type: "none" }, rectRadius: 0.12 });
  text(s, "Can a phone photo of a GST invoice be read and matched against GSTR-2B well enough for an owner to take the right action without an accountant?",
    { x: 1.0, y: 1.65, w: 11.3, h: 1.3, fontSize: 22, color: "FFFFFF", italic: true, valign: "middle" });
  text(s, "Objectives", { x: 0.6, y: 3.45, w: 5, h: 0.4, fontSize: 20, bold: true, color: HEX.ink });
  await iconRow(s, 0.6, 4.0, "scan-text", "Read", "the fields of a GST invoice from a phone photo", 4.6);
  await iconRow(s, 0.6, 4.95, "git-compare", "Detect", "every GSTR-2B mismatch that puts credit at risk", 4.6);
  await iconRow(s, 0.6, 5.9, "languages", "Explain", "the right action in the owner’s own language", 4.6);
  card(s, 6.9, 3.45, 5.8, 3.0, { fill: { color: HEX.tealSoft }, line: { type: "none" } });
  text(s, "HYPOTHESIS", { x: 7.3, y: 3.75, w: 5, h: 0.35, fontSize: 13, bold: true, color: HEX.teal, charSpacing: 2 });
  text(s, "A phone photo is enough for an owner to take the right action without an accountant.",
    { x: 7.3, y: 4.2, w: 5.1, h: 1.6, fontSize: 22, color: HEX.ink, bold: true });
  s.addNotes("Our research question, three objectives, and one hypothesis we set out to test, not just a product we wanted to build.");

  // ======================= 4. Solution =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Photograph an invoice. Know what is at risk, and what to do");
  const pA = await phone("en_results.png"), pB = await phone("mr_hsn_card.png");
  const ph = 5.15, pw = ph * pA.ratio;
  s.addImage({ data: pA.data, x: 0.8, y: 1.45, w: pw, h: ph, altText: "Results screen in English" });
  s.addImage({ data: pB.data, x: 0.8 + pw + 0.45, y: 1.45, w: pw, h: ph, altText: "A mismatch explained in Marathi" });
  text(s, "English", { x: 0.8, y: 6.65, w: pw, h: 0.3, fontSize: 13, bold: true, color: HEX.ink, align: "center" });
  text(s, "मराठी", { x: 0.8 + pw + 0.45, y: 6.65, w: pw, h: 0.3, fontSize: 13, bold: true, color: HEX.ink, align: "center" });
  const cx = 0.8 + 2 * pw + 1.1;
  await iconRow(s, cx, 1.6, "target", "The credit at risk", "in rupees, invoice by invoice", 5.2);
  await iconRow(s, cx, 2.6, "lightbulb", "The reason in plain words", "read aloud on request", 5.2);
  await iconRow(s, cx, 3.6, "badge-check", "The action for the portal", "accept, reject or keep pending", 5.2);
  await iconRow(s, cx, 4.6, "message-circle", "A message to the supplier", "drafted in one tap for WhatsApp", 5.2);
  await iconRow(s, cx, 5.6, "languages", "English, हिंदी and मराठी", "every label, reason and message", 5.2);
  s.addNotes("These are real screens from the working app on our test invoices. On the left, the month at a glance. On the right, the same engine explaining a wrong HSN code in Marathi.");

  // ======================= 5. How it works =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "How it works");
  const steps = [["camera", "Capture", "photo, PDF or WhatsApp image"], ["scan-text", "Read", "fields and every HSN line"],
    ["shield-check", "Validate", "tax ID checksum and formats"], ["git-compare", "Match", "line by line against GSTR-2B"],
    ["circle-check", "Recommend", "accept, reject or pending"], ["message-circle", "Explain", "in the owner’s language"]];
  for (let i = 0; i < steps.length; i++) {
    const x = 0.6 + i * 2.05;
    s.addShape(pres.shapes.OVAL, { x: x + 0.5, y: 1.6, w: 1.0, h: 1.0, fill: { color: HEX.tealSoft }, line: { type: "none" } });
    s.addImage({ data: await icon(steps[i][0], HEX.teal), x: x + 0.75, y: 1.85, w: 0.5, h: 0.5 });
    text(s, steps[i][1], { x, y: 2.8, w: 2.0, h: 0.4, fontSize: 18, bold: true, color: HEX.ink, align: "center" });
    text(s, steps[i][2], { x: x + 0.1, y: 3.2, w: 1.8, h: 0.8, fontSize: 14, align: "center" });
    if (i < steps.length - 1) s.addImage({ data: await icon("arrow-right", "B7C4D6"), x: x + 1.83, y: 1.92, w: 0.38, h: 0.38 });
  }
  card(s, 0.6, 4.4, 5.9, 2.1);
  text(s, [{ text: "Two reading engines", options: { bold: true, color: HEX.ink, fontSize: 18, breakLine: true } },
    { text: "PaddleOCR runs offline on our own server. Gemini Vision reads in the cloud, and it is the engine in today’s live demo." }],
    { x: 0.95, y: 4.65, w: 5.3, h: 1.7, fontSize: 15 });
  card(s, 6.8, 4.4, 5.9, 2.1);
  text(s, [{ text: "One engine, two doors", options: { bold: true, color: HEX.ink, fontSize: 18, breakLine: true } },
    { text: "The same matching engine answers in the app and in a WhatsApp bot. Send a photo, get the verdict back in the chat." }],
    { x: 7.15, y: 4.65, w: 5.3, h: 1.7, fontSize: 15 });
  s.addNotes("Six steps. Capture, read, validate the tax ID, match each line against GSTR-2B, recommend the portal action, and explain it. Two reading engines: PaddleOCR offline, and Gemini Vision, which is what you will see live. The same engine sits behind the app and a WhatsApp bot.");

  // ======================= 6. Live demo =======================
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Talk" });
  T(s, "Live demo");
  ["Load a GSTR-2B file and eight invoices", "See the credit at risk for the month", "Open one mismatch and switch to मराठी",
    "Send the supplier a WhatsApp message", "Follow the portal guide to act"].forEach((t, i) => {
    s.addShape(pres.shapes.OVAL, { x: 0.8, y: 3.85 + i * 0.6, w: 0.42, h: 0.42, fill: { color: HEX.teal }, line: { type: "none" } });
    text(s, String(i + 1), { x: 0.8, y: 3.85 + i * 0.6, w: 0.42, h: 0.42, fontSize: 14, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
    text(s, t, { x: 1.45, y: 3.87 + i * 0.6, w: 8, h: 0.4, fontSize: 18, color: HEX.navyText, valign: "middle" });
  });
  s.addNotes("About ninety seconds on the phone. If the network fails, play the backup demo video from the out folder instead. Do not say PaddleOCR is running: the live demo uses Gemini Vision.");

  // ======================= 7. Results =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Results: the hypothesis holds on our test set");
  [["168 / 168", "invoice fields read correctly"], ["1.73 s", "median time to read one invoice"],
    ["3 / 3", "planted losses found to the rupee"], ["0", "false alarms on a clean GSTR-2B"]].forEach(([n, l], i) => {
    const x = 0.6 + i * 3.06;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.5, w: 2.88, h: 1.55, fill: { color: HEX.navy }, line: { type: "none" }, rectRadius: 0.1 });
    text(s, n, { x: x + 0.25, y: 1.65, w: 2.5, h: 0.75, fontSize: 36, bold: true, color: HEX.mint });
    text(s, l, { x: x + 0.25, y: 2.4, w: 2.5, h: 0.6, fontSize: 13, color: HEX.navyText });
  });
  card(s, 0.6, 3.3, 7.4, 3.35);
  s.addChart(pres.charts.BAR, [
    { name: "Planted", labels: ["Supplier never filed", "Wrong HSN code", "Wrong tax rate"], values: [2700, 2400, 720] },
    { name: "Found by the app", labels: ["Supplier never filed", "Wrong HSN code", "Wrong tax rate"], values: [2700, 2400, 720] },
  ], { x: 0.8, y: 3.4, w: 7.0, h: 3.15, barDir: "bar", barGrouping: "clustered", barGapWidthPct: 60,
    chartColors: [HEX.grey, HEX.teal], showTitle: true, title: "Credit planted and credit found, in rupees",
    titleFontSize: 14, titleColor: HEX.ink, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: HEX.ink, dataLabelFontFace: "+mn-lt",
    dataLabelFormatCode: "₹#,##0", catAxisLabelColor: HEX.ink2, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt",
    catAxisOrientation: "maxMin", valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 11, legendColor: HEX.ink2, legendFontFace: "+mn-lt" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.3, y: 3.3, w: 4.4, h: 3.35, fill: { color: HEX.warnBg }, line: { type: "none" }, rectRadius: 0.1 });
  s.addImage({ data: await icon("triangle-alert", HEX.warn), x: 8.6, y: 3.6, w: 0.45, h: 0.45 });
  text(s, [{ text: "One gap the study found", options: { bold: true, color: HEX.ink, fontSize: 17, breakLine: true } },
    { text: "A supplier reported tax under a different head for the same total, and the engine passed it. A tax head check is the next rule to add." }],
    { x: 8.6, y: 4.2, w: 3.85, h: 2.3, fontSize: 15 });
  s.addNotes("Eight invoices, each read three times: every one of the 168 fields correct, about one point seven seconds per read. Six GSTR-2B files: three with a planted loss, all three found to the rupee, and no false alarm on the clean file. We also report what it missed: IGST against CGST plus SGST for the same total. Limits: clean images, small sample, synthetic files.");

  // ======================= 8. Market: TAM, SAM, SOM =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Market: TAM, SAM and SOM");
  const rings = [ // x, y, d, fill, transparency, tag, value, label, label y offset, text colour
    [0.9, 1.45, 5.0, HEX.tealSoft, 0, "TAM", "1.49 crore", "regular GST businesses that claim credit", 0.35, HEX.ink],
    [1.65, 2.95, 3.5, HEX.teal, 55, "SAM", "1.14 crore", "sole proprietors among them", 0.3, HEX.ink],
    [2.6, 4.85, 1.6, HEX.teal, 0, "SOM", "57,000", "in three years", 0.3, "FFFFFF"]];
  for (const [x, y, d, fill, tr, tag, val, lab, off, col] of rings) {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill, transparency: tr }, line: { color: "FFFFFF", width: 1.5 } });
    const tw = Math.min(d - 0.3, 3.2);
    text(s, [{ text: tag + "  ", options: { bold: true, fontSize: 13, charSpacing: 1 } }, { text: val, options: { bold: true, fontSize: d > 2 ? 22 : 17, breakLine: true } },
      { text: lab, options: { fontSize: d > 2 ? 13 : 11 } }],
      { x: x + (d - tw) / 2, y: y + off, w: tw, h: d > 2 ? 0.95 : 0.85, align: "center", color: col });
  }
  text(s, "Rings are not to scale", { x: 0.9, y: 6.55, w: 5, h: 0.3, fontSize: 10, color: HEX.mute });
  card(s, 6.6, 1.5, 6.1, 2.25);
  text(s, [{ text: "How we sized it", options: { bold: true, color: HEX.ink, fontSize: 17, breakLine: true } },
    { text: "TAM  ", options: { bold: true, color: HEX.teal } }, { text: "the GSTN count of regular taxpayers, who claim credit", options: { breakLine: true } },
    { text: "SAM  ", options: { bold: true, color: HEX.teal } }, { text: "TAM times the proprietorship share of 76.9%, our estimate", options: { breakLine: true } },
    { text: "SOM  ", options: { bold: true, color: HEX.teal } }, { text: "half a percent of SAM in three years, our estimate" }],
    { x: 6.9, y: 1.7, w: 5.6, h: 1.95, fontSize: 14, paraSpaceAfter: 4 });
  await iconRow(s, 6.6, 4.1, "map-pin", "Home market first", "Maharashtra has 20.6 lakh active GST taxpayers, and Marathi is built in", 4.9);
  await iconRow(s, 6.6, 5.3, "trending-up", "Why now", "the new portal workflow made matching a monthly task for every buyer", 4.9);
  text(s, "Source GSTN, GST Statistics: Nine Years Report, 2026", { x: 6.6, y: 6.55, w: 6, h: 0.3, fontSize: 10, color: HEX.mute });
  s.addNotes("Total addressable market: one point four nine crore regular GST businesses, the ones who claim this credit. Serviceable: about one point one four crore sole proprietors, using the GSTN proprietorship share, which is our estimate. Obtainable: half a percent of that in three years, about fifty seven thousand. We start in Maharashtra, where the app already speaks Marathi.");

  // ======================= 9. Business model =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Business model");
  card(s, 0.6, 1.5, 6.4, 4.9);
  s.addChart(pres.charts.BAR, [{ name: "Monthly cost", labels: ["Pocket CA, after free scans", "Accountant, lowest fee", "Accountant, highest fee"],
    values: [199, 500, 5000] }], { x: 0.8, y: 1.65, w: 6.0, h: 3.2, barDir: "bar", barGapWidthPct: 55,
    chartColors: [HEX.teal, HEX.grey, HEX.grey], showTitle: true, title: "Monthly cost to the owner, in rupees",
    titleFontSize: 14, titleColor: HEX.ink, titleFontFace: "+mn-lt", showValue: true, dataLabelPosition: "outEnd",
    dataLabelFontSize: 12, dataLabelColor: HEX.ink, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "₹#,##0",
    catAxisLabelColor: HEX.ink2, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin",
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false });
  text(s, "≈ ₹13.6 crore", { x: 0.95, y: 5.0, w: 3.6, h: 0.6, fontSize: 30, bold: true, color: HEX.teal });
  text(s, "a year at the three year goal", { x: 4.3, y: 5.12, w: 2.6, h: 0.5, fontSize: 14 });
  text(s, "Price and revenue are our estimates. Fees are published vendor prices.", { x: 0.95, y: 5.85, w: 5.9, h: 0.35, fontSize: 11, color: HEX.mute });
  await iconRow(s, 7.5, 1.6, "smartphone", "Free to start, then ₹199 a month", "a few free scans every month, then unlimited checks", 4.3);
  await iconRow(s, 7.5, 3.0, "users", "A partner plan for accountants", "one dashboard for many small clients, growing their practice", 4.3);
  await iconRow(s, 7.5, 4.4, "message-circle", "WhatsApp as the front door", "no install needed to try it with one photo", 4.3);
  await iconRow(s, 7.5, 5.8, "indian-rupee", "About ₹0.20 to read an invoice", "so a month of fifty invoices costs about ₹10 to serve, our estimate", 4.3);
  s.addNotes("Freemium. A few free scans a month, then a hundred and ninety nine rupees, well under the cheapest accountant. A partner plan lets accountants serve many small clients. WhatsApp is the low friction way in. Reading one invoice in the cloud costs about twenty paise at Google's listed price, so the margin is healthy, and the offline engine lowers it further. At the goal that is about thirteen point six crore a year; these are our estimates.");

  // ======================= 9b. Competitors =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Competitors");
  const hd = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HEX.navy }, fontSize: 13 } });
  const yes = { text: "✓", options: { color: HEX.okFg, bold: true, align: "center", fontSize: 16 } };
  const no = { text: "—", options: { color: HEX.mute, align: "center" } };
  const rowsC = [
    ["Pocket CA", "a photo of the paper invoice", yes, yes, "₹199 a month, our estimate"],
    ["A chartered accountant", "the owner’s papers", yes, yes, "₹500 to ₹5,000 a month"],
    ["TallyPrime", "entries in its own books", yes, no, "from ₹750 a month"],
    ["Zoho Books", "entries in its own books", yes, no, "₹749 a month"],
    ["myBillBook", "its own purchase bills", yes, no, "₹3,490 a year"],
    ["ClearTax", "an uploaded purchase register", yes, no, "on request"]];
  s.addTable([[hd("Who"), hd("Starts from"), Object.assign(hd("Matches GSTR-2B"), {}), hd("Reason and action in Hindi or Marathi"), hd("Price")],
    ...rowsC.map((r, i) => r.map((c, j) => {
      const base = { fontSize: 14, color: j === 0 ? HEX.ink : HEX.ink2, bold: j === 0, fill: { color: i === 0 ? HEX.tealSoft : "FFFFFF" } };
      return typeof c === "string" ? { text: c, options: base } : { text: c.text, options: Object.assign({}, base, c.options) };
    }))],
    { x: 0.6, y: 1.5, w: 12.1, colW: [2.4, 3.1, 1.9, 2.5, 2.2], rowH: 0.55, border: { type: "solid", pt: 0.75, color: HEX.line },
      valign: "middle", margin: 0.1, fontFace: "+mn-lt" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.55, w: 12.1, h: 0.85, fill: { color: HEX.soft }, line: { type: "none" }, rectRadius: 0.08 });
  text(s, [{ text: "Where we fit  ", options: { bold: true, color: HEX.ink } },
    { text: "Software is built for the person who keeps the books. Pocket CA is built for the owner holding the invoice, and it works alongside the accountant." }],
    { x: 0.85, y: 5.62, w: 11.6, h: 0.7, fontSize: 15, valign: "middle" });
  text(s, "— means not found on their product pages. Vendor prices before GST, checked December 2026; plan with reconciliation not always stated.",
    { x: 0.6, y: 6.55, w: 12, h: 0.3, fontSize: 10, color: HEX.mute });
  s.addNotes("Every serious GST tool can match GSTR-2B. The difference is where they start and who they are for. Tally, Zoho Books, myBillBook and ClearTax start from records someone has typed in, and are built for the bookkeeper. We start from the paper invoice and explain the answer in the owner's language. We do not say they cannot do this, only that we did not find it on their product pages.");

  // ======================= 10. Different =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "What makes it different");
  const diff = [["receipt", "Starts from paper", "the invoice in hand, not a typed register"], ["git-compare", "Matches line by line", "HSN code and rate, not just totals"],
    ["badge-check", "Ends in an action", "every result maps to a portal button"], ["languages", "Speaks the owner’s language", "English, Hindi and Marathi"],
    ["message-circle", "Works inside WhatsApp", "send a photo, get the verdict"], ["wifi-off", "Low running cost", "an offline engine brings each scan near zero"]];
  for (let i = 0; i < diff.length; i++) {
    const x = 0.6 + (i % 3) * 4.07, y = 1.5 + Math.floor(i / 3) * 2.55;
    card(s, x, y, 3.85, 2.3);
    s.addShape(pres.shapes.OVAL, { x: x + 0.35, y: y + 0.35, w: 0.7, h: 0.7, fill: { color: HEX.tealSoft }, line: { type: "none" } });
    s.addImage({ data: await icon(diff[i][0], HEX.teal), x: x + 0.5, y: y + 0.5, w: 0.4, h: 0.4 });
    text(s, diff[i][1], { x: x + 0.35, y: y + 1.2, w: 3.2, h: 0.4, fontSize: 18, bold: true, color: HEX.ink });
    text(s, diff[i][2], { x: x + 0.35, y: y + 1.62, w: 3.2, h: 0.6, fontSize: 14 });
  }
  s.addNotes("Most GST software starts from a purchase register someone has already typed. We start from the paper invoice, match at the HSN line, end in a portal action, explain it in Hindi or Marathi, work inside WhatsApp, and can run offline at almost no cost per scan.");

  // ======================= 10b. Benefits and impact =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Benefits and impact");
  const ben = [["store", "The owner", ["keeps credit already paid for", "checks a month in minutes", "pays less than an accountant"]],
    ["users", "The accountant", ["serves more small clients", "gets clean, matched invoices", "spends time on advice"]],
    ["landmark", "The tax system", ["suppliers correct filings sooner", "fewer wrong credit claims", "the IMS used as intended"]],
    ["heart-handshake", "Society", ["cash stays with small firms", "compliance in the owner’s language", "no expertise to pay for"]]];
  for (let i = 0; i < ben.length; i++) {
    const x = 0.6 + i * 3.06;
    card(s, x, 1.5, 2.88, 3.9);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.8, w: 0.75, h: 0.75, fill: { color: HEX.tealSoft }, line: { type: "none" } });
    s.addImage({ data: await icon(ben[i][0], HEX.teal), x: x + 0.47, y: 1.97, w: 0.41, h: 0.41 });
    text(s, ben[i][1], { x: x + 0.3, y: 2.75, w: 2.4, h: 0.45, fontSize: 19, bold: true, color: HEX.ink });
    text(s, ben[i][2].map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < 2 } })),
      { x: x + 0.3, y: 3.3, w: 2.45, h: 1.9, fontSize: 14, paraSpaceAfter: 6 });
  }
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.65, w: 12.1, h: 0.8, fill: { color: HEX.navy }, line: { type: "none" }, rectRadius: 0.08 });
  text(s, [{ text: "₹5,820  ", options: { bold: true, color: HEX.mint, fontSize: 22 } },
    { text: "of credit at risk caught in one realistic test month, against ₹199 for the month", options: { color: HEX.navyText } }],
    { x: 0.95, y: 5.7, w: 11.5, h: 0.7, fontSize: 16, valign: "middle" });
  s.addNotes("Who gains. The owner keeps credit already paid and spends minutes, not a fee. The accountant serves more clients. Suppliers fix filings sooner, so the system gets cleaner data. And working capital stays with the smallest firms. In our realistic test month the app caught five thousand eight hundred and twenty rupees at risk.");

  // ======================= 10c. Go to market and SWOT =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Go to market, strengths and risks");
  text(s, "Go to market", { x: 0.6, y: 1.5, w: 5, h: 0.4, fontSize: 18, bold: true, color: HEX.ink });
  const gtm = [["Maharashtra first", "Marathi is built in"], ["WhatsApp trial", "one photo, no install"],
    ["Accountant partners", "many clients per partner"], ["Hindi speaking states", "the next ring"]];
  for (let i = 0; i < gtm.length; i++) {
    const y = 2.05 + i * 1.08;
    s.addShape(pres.shapes.OVAL, { x: 0.6, y, w: 0.55, h: 0.55, fill: { color: i === 0 ? HEX.teal : "FFFFFF" }, line: { color: HEX.teal, width: 2 } });
    text(s, String(i + 1), { x: 0.6, y, w: 0.55, h: 0.55, fontSize: 15, bold: true, color: i === 0 ? "FFFFFF" : HEX.teal, align: "center", valign: "middle" });
    if (i < gtm.length - 1) s.addShape(pres.shapes.LINE, { x: 0.875, y: y + 0.58, w: 0, h: 0.47, line: { color: HEX.line, width: 2 } });
    text(s, [{ text: gtm[i][0], options: { bold: true, color: HEX.ink, breakLine: true } }, { text: gtm[i][1] }], { x: 1.35, y: y - 0.02, w: 3.6, h: 0.8, fontSize: 15 });
  }
  const swot = [["Strengths", HEX.okBg, HEX.okFg, ["starts from the paper invoice", "line by line matching", "Hindi and Marathi", "works end to end today"]],
    ["Weaknesses", HEX.noBg, HEX.noFg, ["tested on clean images", "a small test set", "cloud reader for now"]],
    ["Opportunities", HEX.tealSoft, HEX.teal, ["the IMS made matching monthly", "WhatsApp is everywhere", "accountants as partners"]],
    ["Threats", HEX.waitBg, HEX.waitFg, ["large players add photo capture", "portal rules change", "owners wary of sharing data"]]];
  for (let i = 0; i < 4; i++) {
    const x = 5.4 + (i % 2) * 3.7, y = 1.5 + Math.floor(i / 2) * 2.55;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.55, h: 2.4, fill: { color: swot[i][1] }, line: { type: "none" }, rectRadius: 0.1 });
    text(s, swot[i][0], { x: x + 0.25, y: y + 0.18, w: 3.1, h: 0.4, fontSize: 17, bold: true, color: swot[i][2] });
    text(s, swot[i][3].map((t, k, a) => ({ text: t, options: { bullet: true, breakLine: k < a.length - 1 } })),
      { x: x + 0.25, y: y + 0.65, w: 3.1, h: 1.65, fontSize: 14, color: HEX.ink, paraSpaceAfter: 3 });
  }
  s.addNotes("We start where the app already speaks the language, let owners try it on WhatsApp with one photo, and grow through accountants, who bring many clients each. Our strengths are where we start and how we explain. Our weaknesses are honest: clean images, a small test set, and a cloud reader for now. The biggest threat is a large player adding photo capture, which is why the language and the portal action matter.");

  // ======================= 11. Conclusion and roadmap =======================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Talk" });
  T(s, "Conclusion");
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.5, w: 12.1, h: 1.75, fill: { color: HEX.teal }, line: { type: "none" }, rectRadius: 0.12 });
  s.addImage({ data: await icon("badge-check", "FFFFFF"), x: 0.95, y: 1.9, w: 0.9, h: 0.9 });
  text(s, [{ text: "Hypothesis supported", options: { bold: true, fontSize: 22, breakLine: true } },
    { text: "On our test set a phone photo was enough to find the credit at risk and name the action that protects it." }],
    { x: 2.15, y: 1.7, w: 10.3, h: 1.4, fontSize: 17, color: "FFFFFF", valign: "middle" });
  text(s, "Limits", { x: 0.6, y: 3.55, w: 4, h: 0.4, fontSize: 18, bold: true, color: HEX.ink });
  text(s, [{ text: "Clean invoice images, not shop photos", options: { bullet: true, breakLine: true } },
    { text: "Eight invoices, one state", options: { bullet: true, breakLine: true } },
    { text: "GSTR-2B files built for the test", options: { bullet: true } }],
    { x: 0.6, y: 4.0, w: 4.4, h: 1.5, fontSize: 15, paraSpaceAfter: 6 });
  text(s, "Next", { x: 5.4, y: 3.55, w: 4, h: 0.4, fontSize: 18, bold: true, color: HEX.ink });
  const road = ["Tax head check", "Real photo study", "Offline engine first", "Direct GSTR-2B import", "CA dashboard"];
  s.addShape(pres.shapes.LINE, { x: 5.75, y: 4.35, w: 6.6, h: 0, line: { color: HEX.line, width: 2 } });
  road.forEach((r, i) => {
    const x = 5.4 + i * 1.47;
    s.addShape(pres.shapes.OVAL, { x: x + 0.5, y: 4.17, w: 0.36, h: 0.36, fill: { color: i === 0 ? HEX.teal : "FFFFFF" }, line: { color: HEX.teal, width: 2 } });
    text(s, r, { x, y: 4.7, w: 1.36, h: 0.8, fontSize: 13, bold: true, color: HEX.ink, align: "center" });
  });
  s.addNotes("The hypothesis holds within its limits. Next we add the tax head check our own study surfaced, test on real shop photos, make the offline engine the default, and build a dashboard for accountants.");

  // ======================= 12. Thank you =======================
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Talk" });
  T(s, "Thank you");
  text(s, "Questions are welcome", { x: 0.8, y: 3.6, w: 11, h: 0.6, fontSize: 24, color: HEX.navyText });
  text(s, "Slot No. ________", { x: 0.8, y: 4.5, w: 11, h: 0.5, fontSize: 18, color: HEX.navyText });
  s.addNotes("Stop here. Appendix slides follow for questions.");

  // ======================= Appendix =======================
  pres.addSection({ title: "Appendix" });
  const hdr = (t) => ({ text: t, options: { bold: true, color: HEX.mute, fontSize: 12, fill: { color: "FFFFFF" } } });
  const cell = (t, o = {}) => ({ text: t, options: Object.assign({ fontSize: 14, color: HEX.ink2 }, o) });

  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Appendix" });
  T(s, "Appendix: reading accuracy by field");
  const fields = ["Supplier tax ID (GSTIN)", "Supplier name", "Invoice number", "Invoice date", "Taxable value", "Total tax", "HSN codes"];
  s.addTable([[hdr("Field"), hdr("Correct"), hdr("Accuracy")]].concat(fields.map(f => [cell(f), cell("24 / 24", { align: "right" }), cell("100%", { align: "right" })]),
    [[cell("All fields", { bold: true, color: HEX.ink }), cell("168 / 168", { bold: true, color: HEX.ink, align: "right" }), cell("100%", { bold: true, color: HEX.ink, align: "right" })]]),
    { x: 0.6, y: 1.5, w: 7.2, colW: [3.8, 1.7, 1.7], border: { type: "solid", color: HEX.line, pt: 0.75 }, fill: { color: "FFFFFF" }, rowH: 0.42 });
  text(s, "Eight invoices, each read three times by Gemini Vision with the production prompt. Median 1.73 s, fastest 0.97 s, slowest 9.93 s. No failed calls; the primary model hit the free tier rate limit on some calls and the automatic fallback answered them.",
    { x: 8.2, y: 1.5, w: 4.5, h: 3, fontSize: 15 });
  s.addNotes("If asked about variance: three reads per invoice, all identical after normalisation.");

  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Appendix" });
  T(s, "Appendix: all six GSTR-2B scenarios");
  const scen = [["Supplier never filed", "1 of 8", "₹2,700", "exact"], ["Wrong HSN code", "1 of 8", "₹2,400", "exact"], ["Wrong tax rate", "1 of 8", "₹720", "exact"],
    ["Everything correct", "0 of 8", "₹0", "no false alarm"], ["A realistic month", "3 of 8", "₹5,820", ""], ["Most suppliers missing", "7 of 8", "₹12,810", "one miss"]];
  s.addTable([[hdr("Scenario"), hdr("Flagged"), hdr("Credit at risk"), hdr("Result")]].concat(scen.map(r => [cell(r[0]), cell(r[1], { align: "right" }), cell(r[2], { align: "right" }), cell(r[3], { color: HEX.okFg, bold: true })])),
    { x: 0.6, y: 1.5, w: 8.2, colW: [3.4, 1.4, 1.8, 1.6], border: { type: "solid", color: HEX.line, pt: 0.75 }, fill: { color: "FFFFFF" }, rowH: 0.45 });
  text(s, "The miss: Delhi Spice Co. is reported as IGST in GSTR-2B while the invoice charges CGST and SGST for the same total. The engine compares total tax, not the tax head.",
    { x: 9.1, y: 1.5, w: 3.6, h: 3.2, fontSize: 15 });

  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Appendix" });
  T(s, "Appendix: the two reading engines");
  card(s, 0.6, 1.5, 5.9, 4.6);
  text(s, [{ text: "PaddleOCR, offline", options: { bold: true, color: HEX.ink, fontSize: 20, breakLine: true } },
    { text: "Implemented in the backend reading module. Runs on our own server with no cloud call, so data stays with us and each scan costs close to nothing.", options: { breakLine: true } },
    { text: " ", options: { breakLine: true } },
    { text: "Downscaling images cut a read from about 40 s to 24 s on a CPU, an internal measurement. It was not part of the accuracy study." }],
    { x: 0.95, y: 1.8, w: 5.3, h: 4.1, fontSize: 15 });
  card(s, 6.8, 1.5, 5.9, 4.6);
  text(s, [{ text: "Gemini Vision, cloud", options: { bold: true, color: HEX.ink, fontSize: 20, breakLine: true } },
    { text: "The engine in today’s live demo and in our accuracy study, chosen for speed: a median of 1.73 s per invoice.", options: { breakLine: true } },
    { text: " ", options: { breakLine: true } },
    { text: "A fallback model answers automatically when the primary one is rate limited." }],
    { x: 7.15, y: 1.8, w: 5.3, h: 4.1, fontSize: 15 });
  s.addNotes("Be exact: the live demo runs Gemini Vision. PaddleOCR is implemented and works offline, but we have no accuracy figure for it yet.");

  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Appendix" });
  T(s, "Appendix: sources");
  text(s, [
    { text: "Law. ", options: { bold: true, color: HEX.ink } }, { text: "CGST Act 2017, sections 16(2)(aa), 16(4) and 17(5), CBIC. GSTN advisory on the Invoice Management System, 2024.", options: { breakLine: true } },
    { text: "Market. ", options: { bold: true, color: HEX.ink } }, { text: "GSTN, GST Statistics: Nine Years Report, as on 30 June 2026. Accountant fees from IndiaFilings and GoNukkad price lists, 2026.", options: { breakLine: true } },
    { text: "Literature. ", options: { bold: true, color: HEX.ink } }, { text: "Deloitte India, GST@9 Survey, 2026. Journal of Tax Reform, volume 10, 2024. Madras School of Economics, Working Paper 229.", options: { breakLine: true } },
    { text: "Our estimates. ", options: { bold: true, color: HEX.ink } }, { text: "Proprietor share applied to regular taxpayers; three year goal of half a percent; ₹199 a month; revenue at goal.", options: { breakLine: true } },
    { text: "Our measurements. ", options: { bold: true, color: HEX.ink } }, { text: "Study on eight invoices and six GSTR-2B files, December 2026." },
  ], { x: 0.6, y: 1.5, w: 12.1, h: 5, fontSize: 16, paraSpaceAfter: 10 });

  await pres.writeFile({ fileName: OUT });
  if (SKILL_THEME) await require(SKILL_THEME).applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
