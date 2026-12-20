// Build: node build.mjs
// Reads site.config.json, fills the {{TOKENS}} in src/, inlines CSS + JS into the HTML
// (one request for the whole page), and writes a deploy-ready folder to dist/.
import { readFileSync, writeFileSync, mkdirSync, rmSync, cpSync, readdirSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const src = join(root, "src");
const dist = join(root, "dist");
const cfg = JSON.parse(readFileSync(join(root, "site.config.json"), "utf8"));

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const siteUrl = cfg.siteUrl.replace(/\/+$/, "");
const sameAs = [cfg.instagramUrl, cfg.facebookUrl, cfg.googleReviewsUrl].filter(Boolean);

const tokens = {
  SITE_URL: esc(siteUrl),
  PHONE_DISPLAY: esc(cfg.phoneDisplay),
  PHONE_E164: esc(cfg.phoneE164),
  WEBHOOK_URL: esc(cfg.webhookUrl),
  META_PIXEL_ID: esc(cfg.metaPixelId),
  HOURS_WEEKDAY: esc(cfg.hoursWeekday),
  HOURS_WEEKEND: esc(cfg.hoursWeekend),
  HOURS_SCHEMA: JSON.stringify(cfg.hoursSchema),
  SAME_AS: JSON.stringify(sameAs),
  INSTAGRAM_URL: esc(cfg.instagramUrl),
  INSTAGRAM_HANDLE: esc(cfg.instagramHandle),
  TODAY: new Date().toISOString().slice(0, 10),
};
const fill = (text) =>
  text.replace(/\{\{([A-Z0-9_]+)\}\}/g, (m, k) => {
    if (!(k in tokens)) throw new Error(`Unknown token ${m}`);
    return tokens[k];
  });

const minCss = (css) =>
  css.replace(/\/\*[\s\S]*?\*\//g, "").replace(/\s+/g, " ").replace(/\s*([{}:;,>])\s*/g, "$1").replace(/;}/g, "}").trim();

rmSync(dist, { recursive: true, force: true });
mkdirSync(dist, { recursive: true });
cpSync(join(src, "assets"), join(dist, "assets"), { recursive: true });

const css = minCss(readFileSync(join(src, "styles.css"), "utf8"));
const js = readFileSync(join(src, "script.js"), "utf8");
let html = fill(readFileSync(join(src, "index.html"), "utf8"));
html = html.replace("<!--CSS-->", () => `<style>${css}</style>`).replace("<!--JS-->", () => `<script>${js}</script>`);
if (/\{\{[A-Z0-9_]+\}\}/.test(html)) throw new Error("Unfilled {{TOKEN}} left in index.html");
writeFileSync(join(dist, "index.html"), html);

for (const f of ["privacy.html", "robots.txt", "sitemap.xml", "_headers"]) {
  writeFileSync(join(dist, f), fill(readFileSync(join(src, f), "utf8")));
}

// Size report
const walk = (d) => readdirSync(d).flatMap((f) => (statSync(join(d, f)).isDirectory() ? walk(join(d, f)) : [join(d, f)]));
const files = walk(dist);
const total = files.reduce((n, f) => n + statSync(f).size, 0);
console.log(`Built ${files.length} files into dist/ (${(total / 1024).toFixed(0)} KB total, index.html ${(statSync(join(dist, "index.html")).size / 1024).toFixed(1)} KB)`);

// Launch warnings: never ship placeholders to paid traffic
const warn = [];
if (/example\.com/.test(siteUrl)) warn.push("siteUrl is still example.com (canonical, og:image, schema, sitemap)");
if (/555/.test(cfg.phoneE164)) warn.push("phone number is a 555 placeholder");
if (!cfg.webhookUrl) warn.push("webhookUrl is empty: the form will show the call-us fallback instead of sending leads");
if (!cfg.metaPixelId) warn.push("metaPixelId is empty: no Meta Pixel events (Lead, Contact) will fire");
if (warn.length) console.warn("\nBefore running ads, fix:\n - " + warn.join("\n - "));
