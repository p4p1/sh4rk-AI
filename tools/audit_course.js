#!/usr/bin/env node
/*
 * Schema audit for skool courses (pre-ship check).
 *
 * usage: node audit_course.js course-data.js
 *
 * Checks: unique hash-friendly ids, section labels, word budget per module,
 * allowed classes only, every callout has a c-label, every checklist li has
 * a checkbox, no literal backticks or closing-script sequences in content,
 * theme shape, id/label/title present.
 */
const fs = require("fs");

const ALLOWED = /^(section-head|callout|callout (warn|info|tip)|c-label|checklist|expand-wrap|expand-trigger|expand-body|arrow|tag|tag (red|amber|blue|green))$/;

const src = fs.readFileSync(process.argv[2], "utf8");
if (!process.argv[2]) {
  console.error("usage: node audit_course.js course-data.js");
  process.exit(2);
}

const COURSE = new Function(src + "; return COURSE;")();
const mods = COURSE.modules;

let fail = 0;
const bad = (...m) => { console.log("FAIL " + m.join(" ")); fail++; };
const info = (...m) => console.log("     " + m.join(" "));

console.log(`course: ${COURSE.id} | label: ${COURSE.label} | title: ${COURSE.title}`);
if (!COURSE.id || !COURSE.label || !COURSE.title) bad("id/label/title missing");
info("theme:", COURSE.theme ? JSON.stringify(COURSE.theme).slice(0, 120) : "(default)");

const ids = mods.map((m) => m.id);
const dupes = ids.filter((x, i) => ids.indexOf(x) !== i);
if (dupes.length) bad("duplicate ids:", dupes.join(", "));
ids.forEach((id, i) => {
  if (!/^[a-z0-9-]+$/.test(id)) bad(`id not slug-safe: ${id}`);
  if (!mods[i].section) bad(`${id}: empty section`);
});

console.log(`modules: ${mods.length} | sections: ${[...new Set(mods.map((m) => m.section))].join(" | ")}`);

mods.forEach((m) => {
  const words = m.content.split(/\s+/).length;
  const tag = words > 900 ? "OVER" : words < 200 ? "THIN" : "ok";
  info(`[${m.section}] ${m.id} — ${words} words (${tag})`);

  [...m.content.matchAll(/class="([^"]+)"/g)].forEach((x) => {
    if (!ALLOWED.test(x[1])) bad(`${m.id}: disallowed class "${x[1]}"`);
  });
  const callouts = (m.content.match(/class="callout/g) || []).length;
  const labels = (m.content.match(/class="c-label"/g) || []).length;
  if (callouts !== labels) bad(`${m.id}: ${callouts} callouts vs ${labels} c-labels`);

  const checklistBlocks = [...m.content.matchAll(/<ul class="checklist">([\s\S]*?)<\/ul>/g)];
  checklistBlocks.forEach((b, i) => {
    [...b[1].matchAll(/<li>([\s\S]*?)<\/li>/g)].forEach((li) => {
      if (!li[1].includes("<input type=\"checkbox\">")) bad(`${m.id}: checklist block ${i + 1} li without checkbox`);
    });
  });

  if (m.content.includes("`")) bad(`${m.id}: literal backtick in content`);
  if (m.content.includes("</scr" + "ipt")) bad(`${m.id}: closing-script sequence in content`);

  [...m.content.matchAll(/onclick="([^"]+)"/g)].forEach((x) => {
    if (x[1] !== "toggleExpand(this)") bad(`${m.id}: unknown onclick handler "${x[1]}"`);
  });
});

const boxes = mods.reduce((n, m) => n + (m.content.match(/<input type="checkbox">/g) || []).length, 0);
info("checkboxes total:", boxes);
console.log(fail ? `\n${fail} problem(s)` : "\nAUDIT CLEAN");
process.exit(fail ? 1 : 0);