// Crea lang/template.json: tutti i testi del programma (chiave = testo italiano,
// valore = testo inglese da tradurre) e i blocchi di aiuto in HTML.
// Uso:  node tools/make_lang_template.js
const fs = require("fs"), path = require("path");
const root = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(root, "web", "index.html"), "utf8");
const js = html.slice(html.lastIndexOf("<script>") + 8, html.lastIndexOf("</script>"));

function objectAfter(marker) {
  const a = js.indexOf(marker);
  if (a < 0) throw new Error("non trovato: " + marker);
  const start = js.indexOf("{", a);
  let depth = 0, inStr = null, esc = false;
  for (let i = start; i < js.length; i++) {
    const c = js[i];
    if (inStr) {
      if (esc) esc = false;
      else if (c === "\\") esc = true;
      else if (c === inStr) inStr = null;
      continue;
    }
    if (c === '"' || c === "'" || c === "`") inStr = c;
    else if (c === "{") depth++;
    else if (c === "}" && --depth === 0) return eval("(" + js.slice(start, i + 1) + ")");
  }
  throw new Error("oggetto non chiuso: " + marker);
}

const EN = objectAfter("const EN = {");
const EN_HTML = objectAfter("const EN_HTML = {");
const out = {
  code: "template",
  name: "Language name (e.g. Español)",
  author: "Your callsign",
  _howto: [
    "1. Copy this file and rename it with the language code, e.g. es.json, de.json, fr.json, ja.json.",
    "2. Set \"code\" to the same code (es, de, fr, ja...) and \"name\" to the language name in that language.",
    "3. Translate only the values on the right (the English text). Never change the keys on the left (Italian text).",
    "4. Keep {0} {1} placeholders and HTML tags like <b>...</b> exactly as they are.",
    "5. Missing or empty strings are shown in English. \"units\" are the names of the contest subdivisions (provinces, districts...).",
    "6. Put the file in the 'lang' folder next to HamContestMap.exe, restart, choose the language in Settings > General.",
    "7. Please share it (GitHub issue or e-mail) so it can be included for everybody."
  ],
  strings: EN,
  html: EN_HTML,
  units: (() => {   // nomi delle suddivisioni dei contest (inglese -> traduzione)
    const P = JSON.parse(fs.readFileSync(path.join(root, "web", "profiles.json"), "utf8"));
    const items = Array.isArray(P) ? P : (P.profiles || Object.values(P));
    const u = {};
    for (const p of items) for (const k of [p.unitEn, p.unitOneEn]) if (k) u[k] = k;
    return Object.fromEntries(Object.keys(u).sort().map(k => [k, k]));
  })(),
};
const dir = path.join(root, "lang");
fs.mkdirSync(dir, { recursive: true });
fs.writeFileSync(path.join(dir, "template.json"), JSON.stringify(out, null, 2) + "\n");
console.log("lang/template.json:", Object.keys(EN).length, "testi,", Object.keys(EN_HTML).length, "blocchi HTML");
