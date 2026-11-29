// Read-only check of the real policy pages: one plain GET each (no JavaScript, cookies or key),
// the same HTML-to-text step as the contract, then every sentence that contains each clause's hint.
// No model, no chain, no transactions.
//
//   node scripts/check-sources.mjs > docs/check-sources-YYYY-MM-DD.txt

import { WATCHES } from "./sources.mjs";

const decode = (t) => t
  .replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">")
  .replace(/&quot;/g, '"').replace(/&#39;|&#x27;|&apos;|&rsquo;|&lsquo;/g, "'")
  .replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
  .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(Number(d)));

function toText(raw) {
  let t = raw.replace(/<(script|style|noscript|template|svg)[^>]*>[\s\S]*?<\/\1>/gi, " ");
  t = t.replace(/<!--[\s\S]*?-->/g, " ").replace(/<[^>]+>/g, " ");
  t = decode(t).replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').replace(/[\u2013\u2014]/g, "-");
  return t.split(/\s+/).join(" ").trim();
}

function windows(page, hint) {
  const low = page.toLowerCase(), h = hint.toLowerCase(), out = [];
  for (let pos = low.indexOf(h); pos >= 0; pos = low.indexOf(h, pos + 1)) {
    const lo = Math.max(0, pos - 300);
    let start = lo;
    const re = /[.!?;](?=\s|$)/g;
    re.lastIndex = lo;
    for (let m; (m = re.exec(page)) && m.index < pos;) start = m.index + 1;
    const hi = Math.min(page.length, pos + h.length + 300);
    re.lastIndex = pos + h.length;
    const m = re.exec(page);
    const end = m && m.index < hi ? m.index + 1 : hi;
    out.push(page.slice(start, end).trim());
  }
  return out;
}

console.log(`check-sources ${new Date().toISOString()}`);
for (const w of WATCHES) {
  try {
    const res = await fetch(w.url, { headers: { "User-Agent": "Mozilla/5.0 (genlayer-terms-watch)", Accept: "text/html" } });
    const body = await res.text();
    const page = toText(body);
    console.log(`\n== ${w.name}  ${w.url}\n   HTTP ${res.status}, ${body.length} bytes, ${page.length} chars of text`);
    for (const c of w.clauses) {
      const ws = windows(page, c.hint);
      console.log(`   - ${c.name} (${c.type}${c.material ? ", material" : ""}) hint "${c.hint}": ${ws.length} sentence(s)`);
      ws.slice(0, 3).forEach((s) => console.log(`       > ${s.slice(0, 220)}`));
    }
  } catch (e) {
    console.log(`\n== ${w.name}  ${w.url}\n   ERROR ${e.message}`);
  }
}
