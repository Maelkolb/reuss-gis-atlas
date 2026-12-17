#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { spawn } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');
const SITE = path.join(ROOT, 'site');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.geojson': 'application/geo+json; charset=utf-8',
  '.woff2': 'font/woff2',
  '.svg': 'image/svg+xml',
  '.png': 'image/png'
};

function parseArgs(argv) {
  const out = { shotsDir: null };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--shots-dir' && argv[i + 1]) {
      out.shotsDir = path.resolve(argv[++i]);
    }
  }
  return out;
}

function findEdge() {
  const candidates = [
    process.env.EDGE_PATH,
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'
  ].filter(Boolean);
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  throw new Error('Could not find Microsoft Edge or Chrome executable.');
}

function startStaticServer(rootDir) {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const cleanUrl = (req.url || '/').split('?')[0].split('#')[0];
      const rel = cleanUrl === '/' ? 'index.html' : decodeURIComponent(cleanUrl).replace(/^\/+/, '');
      const full = path.resolve(rootDir, rel);
      if (!full.startsWith(rootDir) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
        res.writeHead(404);
        res.end('Not found');
        return;
      }
      const ext = path.extname(full).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(full).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => {
      const { port } = server.address();
      resolve({ server, url: `http://127.0.0.1:${port}` });
    });
  });
}

async function launchCdp(edgePath) {
  const port = 9300 + Math.floor(Math.random() * 400);
  const userDataDir = path.join(process.env.TEMP || ROOT, `reuss-qa-edge-${process.pid}-${Date.now()}`);
  fs.mkdirSync(userDataDir, { recursive: true });
  const proc = spawn(edgePath, [
    '--headless=new',
    '--disable-gpu',
    '--no-first-run',
    '--no-default-browser-check',
    '--allow-file-access-from-files',
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${userDataDir}`,
    'about:blank'
  ], { stdio: 'ignore' });

  let targets = null;
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${port}/json/list`);
      if (r.ok) {
        const list = await r.json();
        const page = list.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
        if (page) {
          targets = page;
          break;
        }
      }
    } catch {}
    await new Promise((r) => setTimeout(r, 150));
  }
  if (!targets) {
    proc.kill();
    throw new Error('Headless Edge did not expose a CDP page target.');
  }

  const ws = new WebSocket(targets.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve, { once: true });
    ws.addEventListener('error', reject, { once: true });
  });

  let seq = 0;
  const pending = new Map();
  const listeners = new Map();

  ws.addEventListener('message', (ev) => {
    const msg = JSON.parse(String(ev.data));
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
      else resolve(msg.result);
    } else if (msg.method && listeners.has(msg.method)) {
      for (const fn of listeners.get(msg.method)) fn(msg.params);
    }
  });

  function send(method, params = {}) {
    const id = ++seq;
    return new Promise((resolve, reject) => {
      pending.set(id, { resolve, reject });
      ws.send(JSON.stringify({ id, method, params }));
    });
  }

  function on(method, fn) {
    if (!listeners.has(method)) listeners.set(method, []);
    listeners.get(method).push(fn);
  }

  async function close() {
    try { ws.close(); } catch {}
    try { proc.kill(); } catch {}
    await new Promise((r) => setTimeout(r, 300));
    try { fs.rmSync(userDataDir, { recursive: true, force: true }); } catch {}
  }

  return { send, on, close };
}

async function evalJs(cdp, expression) {
  const res = await cdp.send('Runtime.evaluate', {
    expression,
    returnByValue: true,
    awaitPromise: true
  });
  if (res.exceptionDetails) {
    throw new Error(`Eval error: ${res.exceptionDetails.text || JSON.stringify(res.exceptionDetails)}`);
  }
  return res.result ? res.result.value : undefined;
}

async function waitFor(cdp, expr, timeoutMs = 10000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    const ok = await evalJs(cdp, expr);
    if (ok) return;
    await new Promise((r) => setTimeout(r, 120));
  }
  throw new Error(`Timed out waiting for: ${expr}`);
}

function runStaticDataChecks(failures, notes) {
  const extAudit = JSON.parse(fs.readFileSync(path.join(ROOT, 'fons_project', 'analysis', 'extraction_audit.json'), 'utf8'));
  const geoAudit = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'audit_summary.json'), 'utf8'));
  const bundle = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'gis_bundle.json'), 'utf8'));
  const bundleJsRaw = fs.readFileSync(path.join(SITE, 'data', 'gis_bundle.js'), 'utf8').trim();
  const prefix = 'window.REUSS_GIS =';
  if (!bundleJsRaw.startsWith(prefix)) {
    failures.push('site/data/gis_bundle.js does not start with window.REUSS_GIS =');
    return null;
  }
  const bundleJs = JSON.parse(bundleJsRaw.slice(prefix.length).trim().replace(/;$/, ''));

  const checks = [
    ['statements count (extraction vs audit)', extAudit.statements, geoAudit.total_statements],
    ['events count (extraction vs audit)', extAudit.events, geoAudit.total_events],
    ['statements count (audit vs bundle.json)', geoAudit.total_statements, bundle.records.length],
    ['events count (audit vs bundle.json)', geoAudit.total_events, bundle.events.length],
    ['statements count (bundle.json vs bundle.js)', bundle.records.length, bundleJs.records.length],
    ['events count (bundle.json vs bundle.js)', bundle.events.length, bundleJs.events.length],
    ['places count (bundle.json vs bundle.js)', bundle.places.length, bundleJs.places.length],
    ['geocoded_statements (audit vs meta)', geoAudit.geocoded_statements, bundle.meta.geocoded_statements],
    ['geocoded_events (audit vs meta)', geoAudit.geocoded_events, bundle.meta.geocoded_events],
    ['exact_quote_rate (audit vs meta)', geoAudit.exact_quote_rate, bundle.meta.exact_quote_rate],
    ['total_units (audit vs meta)', geoAudit.total_units, bundle.meta.total_units]
  ];
  for (const [label, a, b] of checks) {
    if (a !== b) failures.push(`Factual mismatch [${label}]: ${a} !== ${b}`);
  }

  const placeIds = new Set(bundle.places.map((p) => p.id));
  let brokenRefs = 0;
  let unmappedWithId = 0;
  for (const rec of [...bundle.records, ...bundle.events]) {
    if (rec.place_id && !placeIds.has(rec.place_id)) brokenRefs++;
    if (rec.precision === 'exact_place' && !rec.place_id) unmappedWithId++;
  }
  if (brokenRefs > 0) failures.push(`Found ${brokenRefs} broken place_id references in bundle`);
  if (unmappedWithId > 0) failures.push(`Found ${unmappedWithId} exact_place records missing place_id`);

  const layersDir = path.join(SITE, 'data', 'layers');
  const layerFiles = fs.readdirSync(layersDir).filter((f) => f.endsWith('.geojson'));
  if (layerFiles.length !== 18) failures.push(`Expected 18 GeoJSON layer files, found ${layerFiles.length}`);
  for (const l of bundle.layers) {
    const fp = path.join(layersDir, `${l.id}.geojson`);
    if (!fs.existsSync(fp)) {
      failures.push(`Missing layer export: site/data/layers/${l.id}.geojson`);
      continue;
    }
    const gj = JSON.parse(fs.readFileSync(fp, 'utf8'));
    if (gj.type !== 'FeatureCollection' || !Array.isArray(gj.features)) {
      failures.push(`Invalid GeoJSON FeatureCollection: ${l.id}.geojson`);
    }
  }

  const siteFiles = [];
  function walk(dir) {
    for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, ent.name);
      if (ent.isDirectory()) walk(full);
      else siteFiles.push(path.relative(SITE, full).replace(/\\/g, '/'));
    }
  }
  walk(SITE);
  const debugFiles = siteFiles.filter((f) => /(?:^|\/)(?:debug|test|tmp|shot|check|scratch)/i.test(f));
  if (debugFiles.length) failures.push(`Throwaway/debug files in site/: ${debugFiles.join(', ')}`);

  const css = fs.readFileSync(path.join(SITE, 'css', 'atlas.css'), 'utf8');
  const html = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
  if (!/:focus-visible/.test(css)) failures.push('atlas.css missing :focus-visible rule');
  if (!/prefers-reduced-motion/.test(css)) failures.push('atlas.css missing prefers-reduced-motion rule');
  if (!/tabular-nums/.test(css)) failures.push('atlas.css missing tabular-nums rule');
  if (!/color-scheme:\s*dark/.test(css)) failures.push('atlas.css missing color-scheme: dark');
  if (/transition:\s*all\b/.test(css)) failures.push('atlas.css contains forbidden transition: all');
  if (/user-scalable\s*=\s*no|maximum-scale\s*=\s*1\b/.test(html)) failures.push('index.html disables pinch zoom');
  if (/\u00b7/.test(html) || /\u00b7/.test(css)) failures.push('index.html or atlas.css contains forbidden middot');

  notes.push(`Static consistency passed: ${bundle.records.length} statements + ${bundle.events.length} events = ${bundle.records.length + bundle.events.length} records, ${bundle.places.length} places, 18 GeoJSON layers, exact_quote_rate=${(bundle.meta.exact_quote_rate * 100).toFixed(2)}%`);
  return { extAudit, geoAudit, bundle };
}

async function runBrowserAudit(cdp, url, modeLabel, bundle, failures, notes, shotsDir) {
  const consoleErrors = [];
  const pageErrors = [];

  cdp.on('Runtime.consoleAPICalled', (p) => {
    if (p.type === 'error') {
      const text = (p.args || []).map((a) => a.value || a.description || '').join(' ');
      consoleErrors.push(text);
    }
  });
  cdp.on('Runtime.exceptionThrown', (p) => {
    pageErrors.push(p.exceptionDetails?.text || JSON.stringify(p.exceptionDetails));
  });

  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: 1400,
    height: 900,
    deviceScaleFactor: 1,
    mobile: false
  });
  await cdp.send('Page.navigate', { url });
  await waitFor(cdp, 'Boolean(window.REUSS_GIS && document.querySelectorAll(".preset-btn").length === 6 && document.querySelectorAll(".gis-marker-btn").length > 10)');
  await new Promise((r) => setTimeout(r, 500));

  const domAudit = await evalJs(cdp, `(() => {
    const presets = document.querySelectorAll('.preset-btn').length;
    const realms = document.querySelectorAll('.realm-group').length;
    const layers = document.querySelectorAll('input[data-layer]').length;
    const markers = document.querySelectorAll('.gis-marker-btn').length;
    const summary = document.getElementById('active-summary')?.textContent?.trim() || '';
    const legendItems = Array.from(document.querySelectorAll('.legend-item')).map(el => el.textContent.trim());
    const iconBtnsMissingAria = Array.from(document.querySelectorAll('button')).filter(b => {
      const txt = b.textContent.replace(/[\\s×−+]/g, '');
      return !txt && !b.getAttribute('aria-label') && !b.getAttribute('title');
    }).map(b => b.id || b.className);
    const inputsMissingLabel = Array.from(document.querySelectorAll('input, select')).filter(el => {
      if (el.closest('label')) return false;
      if (el.id && document.querySelector('label[for="' + el.id + '"]')) return false;
      if (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby')) return false;
      return true;
    }).map(el => el.id || el.tagName);
    const hasSkipLink = Boolean(document.querySelector('a.skip-link[href="#map"]'));
    const hasMiddot = document.body.innerText.includes('\\u00b7');
    const overflowX = document.documentElement.scrollWidth - window.innerWidth;
    return { presets, realms, layers, markers, summary, legendItems, iconBtnsMissingAria, inputsMissingLabel, hasSkipLink, hasMiddot, overflowX };
  })()`);

  if (domAudit.presets !== 6) failures.push(`[${modeLabel}] Expected 6 presets, got ${domAudit.presets}`);
  if (domAudit.realms !== 5) failures.push(`[${modeLabel}] Expected 5 realms, got ${domAudit.realms}`);
  if (domAudit.layers !== 18) failures.push(`[${modeLabel}] Expected 18 layers, got ${domAudit.layers}`);
  if (domAudit.markers < 50) failures.push(`[${modeLabel}] Too few rendered markers: ${domAudit.markers}`);
  if (!domAudit.hasSkipLink) failures.push(`[${modeLabel}] Missing skip link to #map`);
  if (domAudit.hasMiddot) failures.push(`[${modeLabel}] Rendered UI contains forbidden middot character`);
  if (domAudit.iconBtnsMissingAria.length) failures.push(`[${modeLabel}] Icon buttons missing aria-label: ${domAudit.iconBtnsMissingAria.join(', ')}`);
  if (domAudit.inputsMissingLabel.length) failures.push(`[${modeLabel}] Inputs missing label/aria-label: ${domAudit.inputsMissingLabel.join(', ')}`);
  if (domAudit.overflowX > 0) failures.push(`[${modeLabel}] Desktop 1400px horizontal overflow: ${domAudit.overflowX}px`);

  // Test Compare & Audit modal + factual consistency
  await evalJs(cdp, 'document.getElementById("btn-compare").click()');
  await waitFor(cdp, '!document.getElementById("modal-overlay").hidden && document.querySelectorAll("#modal-body table tbody tr").length === 3');

  const compareCheck = await evalJs(cdp, `(() => {
    const ths = Array.from(document.querySelectorAll('#modal-body thead th')).map(t => t.textContent.trim());
    const rows = Array.from(document.querySelectorAll('#modal-body tbody tr')).map(tr =>
      Array.from(tr.querySelectorAll('td')).map(td => td.textContent.trim())
    );
    const svgs = document.querySelectorAll('#modal-body svg.svg-chart').length;
    return { ths, rows, svgs };
  })()`);

  if (!compareCheck.ths.some((t) => /Wüstungen \(kartiert\)|Deserted \(mapped\)/.test(t))) {
    failures.push(`[${modeLabel}] Compare table header missing mapped Wüstungen qualifier: ${compareCheck.ths.join(' | ')}`);
  }
  if (compareCheck.svgs !== 2) failures.push(`[${modeLabel}] Expected 2 SVG charts in Compare tab, got ${compareCheck.svgs}`);

  // Switch to Audit tab and verify rendered numbers match bundle/audit
  await evalJs(cdp, 'document.querySelector("[data-tab=audit]").click()');
  await waitFor(cdp, 'document.querySelectorAll("#modal-body .download-link").length >= 19');
  const auditCheck = await evalJs(cdp, `(() => {
    const tables = Array.from(document.querySelectorAll('#modal-body table')).map(tbl =>
      Array.from(tbl.querySelectorAll('tr')).map(tr => Array.from(tr.querySelectorAll('td')).map(td => td.textContent.trim()))
    );
    const dlCount = document.querySelectorAll('#modal-body .download-grid .download-link').length;
    return { tables, dlCount };
  })()`);
  const metricsText = auditCheck.tables[0].map((r) => r.join(': ')).join(' | ');
  if (!metricsText.includes('856') || !metricsText.includes('49')) {
    failures.push(`[${modeLabel}] Audit tab missing expected pages/units: ${metricsText}`);
  }
  if (!/3[.,\s\u00a0]525/.test(metricsText) || !metricsText.includes('685')) {
    failures.push(`[${modeLabel}] Audit tab missing expected statements/events: ${metricsText}`);
  }
  if (!/3[.,\s\u00a0]208/.test(metricsText)) {
    failures.push(`[${modeLabel}] Audit tab missing expected 3,208 geocoded count: ${metricsText}`);
  }
  if (auditCheck.dlCount !== 18) failures.push(`[${modeLabel}] Audit tab expected 18 GeoJSON download links, got ${auditCheck.dlCount}`);

  // Close modal
  await evalJs(cdp, 'document.getElementById("btn-close-modal").click()');
  await waitFor(cdp, 'document.getElementById("modal-overlay").hidden');

  // Test URL hash deep-linking + Land Use preset + Schleiz inspector + German attributes + metric conversion
  const baseNoHash = url.split('#')[0];
  await cdp.send('Page.navigate', { url: `${baseNoHash}#preset=landuse_agriculture&place=schleiz` });
  await waitFor(cdp, '!document.getElementById("inspector").hidden && document.querySelector(".place-name")?.textContent?.includes("Schleiz")');
  await new Promise((r) => setTimeout(r, 450));

  const inspCheck = await evalJs(cdp, `(() => {
    const summary = document.getElementById('active-summary')?.textContent?.trim() || '';
    const legend = Array.from(document.querySelectorAll('.legend-item-count')).map(e => e.textContent.trim());
    const placeName = document.querySelector('.place-name')?.textContent?.trim() || '';
    const bodyText = document.getElementById('inspector-body')?.innerText || '';
    const quotes = document.querySelectorAll('#inspector-body blockquote.rec-quote').length;
    const links = Array.from(document.querySelectorAll('#inspector-body .rec-cite a')).map(a => a.getAttribute('href'));
    const allBtn = document.querySelector('[data-insp-scope="all"]');
    return { summary, legend, placeName, bodyText, quotes, links, hasAllBtn: Boolean(allBtn) };
  })()`);

  if (!inspCheck.summary.includes('/')) {
    failures.push(`[${modeLabel}] Active summary should show mapped / total counts for landuse preset, got: ${inspCheck.summary}`);
  }
  if (!inspCheck.legend.some((c) => c.includes('/'))) {
    failures.push(`[${modeLabel}] Legend counts should show mapped / total counts for landuse preset, got: ${inspCheck.legend.join(', ')}`);
  }
  if (inspCheck.quotes < 1) failures.push(`[${modeLabel}] Schleiz inspector has no rendered quotes`);
  if (!inspCheck.links.every((href) => /^https:\/\/maelkolb\.github\.io\/Thuringia-digital-edition\/seite\/.+\.html$/.test(href))) {
    failures.push(`[${modeLabel}] Unexpected edition link format in inspector`);
  }

  // Capture 1400px light screenshot (HTTP mode only)
  if (shotsDir && modeLabel === 'http') {
    fs.mkdirSync(shotsDir, { recursive: true });
    const shot1 = await cdp.send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(shotsDir, 'qa_1400_light.png'), Buffer.from(shot1.data, 'base64'));
  }

  // Toggle EN language and verify British English + Wüstungen header in EN
  await evalJs(cdp, 'document.getElementById("btn-lang").click()');
  await waitFor(cdp, 'document.documentElement.getAttribute("lang") === "en"');
  const enTitle = await evalJs(cdp, 'document.querySelector(".brand-sub")?.textContent?.trim() || ""');
  if (!/Thematic Atlas/i.test(enTitle)) {
    failures.push(`[${modeLabel}] Language toggle to EN did not update UI subtitle: ${enTitle}`);
  }
  // Toggle back to DE
  await evalJs(cdp, 'document.getElementById("btn-lang").click()');
  await waitFor(cdp, 'document.documentElement.getAttribute("lang") === "de"');

  // Toggle dark theme + switch to ecology preset + Gera inspector (check metric conversion & dark mode)
  await evalJs(cdp, 'document.getElementById("btn-theme").click()');
  await waitFor(cdp, 'document.documentElement.getAttribute("data-theme") === "dark"');
  await evalJs(cdp, 'document.querySelector("[data-preset=ecology_altitude]").click()');
  await new Promise((r) => setTimeout(r, 350));
  await evalJs(cdp, 'location.hash = "#preset=ecology_altitude&place=gera"');
  await waitFor(cdp, 'document.querySelector(".place-name")?.textContent?.includes("Gera")');
  await new Promise((r) => setTimeout(r, 450));

  const darkCheck = await evalJs(cdp, `(() => {
    const theme = document.documentElement.getAttribute('data-theme');
    const bg = getComputedStyle(document.body).backgroundColor;
    const bodyText = document.getElementById('inspector-body')?.innerText || '';
    const hasRawEnAttr = /\\b(elevation|livestock inventory|paving material)\\s*:/i.test(bodyText);
    return { theme, bg, hasRawEnAttr };
  })()`);
  if (darkCheck.theme !== 'dark') failures.push(`[${modeLabel}] Dark theme toggle failed`);
  if (darkCheck.hasRawEnAttr) failures.push(`[${modeLabel}] Raw English attribute label appeared in DE inspector`);

  if (shotsDir && modeLabel === 'http') {
    const shot2 = await cdp.send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(shotsDir, 'qa_1400_dark.png'), Buffer.from(shot2.data, 'base64'));
  }

  // Toggle back to light, close inspector, test 390px mobile viewport
  await evalJs(cdp, 'document.getElementById("btn-theme").click()');
  await waitFor(cdp, 'document.documentElement.getAttribute("data-theme") === "light"');
  await evalJs(cdp, 'document.getElementById("btn-close-inspector").click()');
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: 390,
    height: 844,
    deviceScaleFactor: 2,
    mobile: true
  });
  await new Promise((r) => setTimeout(r, 250));
  await evalJs(cdp, 'window.dispatchEvent(new Event("resize")); document.getElementById("btn-reset-extent").click();');
  await new Promise((r) => setTimeout(r, 500));

  const mobileCheck = await evalJs(cdp, `(() => {
    const overflowX = document.documentElement.scrollWidth - window.innerWidth;
    const topbarH = document.querySelector('.topbar')?.getBoundingClientRect().height || 0;
    const mapRect = document.getElementById('map')?.getBoundingClientRect();
    return { overflowX, topbarH, mapW: mapRect?.width || 0, mapH: mapRect?.height || 0 };
  })()`);

  if (mobileCheck.overflowX > 0) failures.push(`[${modeLabel}] Mobile 390px horizontal overflow: ${mobileCheck.overflowX}px`);
  if (mobileCheck.topbarH > 50) failures.push(`[${modeLabel}] Mobile topbar height too tall: ${mobileCheck.topbarH}px`);
  if (mobileCheck.mapW < 380 || mobileCheck.mapH < 700) failures.push(`[${modeLabel}] Mobile map canvas too small: ${mobileCheck.mapW}x${mobileCheck.mapH}`);

  if (shotsDir && modeLabel === 'http') {
    const shot3 = await cdp.send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(shotsDir, 'qa_390_light.png'), Buffer.from(shot3.data, 'base64'));
  }

  if (consoleErrors.length) failures.push(`[${modeLabel}] Console errors (${consoleErrors.length}): ${consoleErrors.join(' | ')}`);
  if (pageErrors.length) failures.push(`[${modeLabel}] Page exceptions (${pageErrors.length}): ${pageErrors.join(' | ')}`);

  notes.push(`[${modeLabel}] PASS: 0 console errors, 0 page errors, ${domAudit.markers} markers, 1400px overflow=${domAudit.overflowX}px, 390px overflow=${mobileCheck.overflowX}px, summary="${inspCheck.summary}"`);
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const failures = [];
  const notes = [];

  const staticRes = runStaticDataChecks(failures, notes);
  const edgePath = findEdge();
  const { server, url } = await startStaticServer(SITE);

  try {
    // 1. HTTP localhost mode
    const cdpHttp = await launchCdp(edgePath);
    try {
      await cdpHttp.send('Page.enable');
      await cdpHttp.send('Runtime.enable');
      await runBrowserAudit(cdpHttp, `${url}/index.html`, 'http', staticRes?.bundle, failures, notes, args.shotsDir);
    } finally {
      await cdpHttp.close();
    }

    // 2. file:// offline mode
    const cdpFile = await launchCdp(edgePath);
    try {
      await cdpFile.send('Page.enable');
      await cdpFile.send('Runtime.enable');
      const fileUrl = pathToFileURL(path.join(SITE, 'index.html')).href;
      await runBrowserAudit(cdpFile, fileUrl, 'file', staticRes?.bundle, failures, notes, null);
    } finally {
      await cdpFile.close();
    }
  } finally {
    server.close();
  }

  for (const n of notes) console.log(n);
  if (failures.length) {
    console.error('\nQA FAILURES:');
    for (const f of failures) console.error(' - ' + f);
    process.exit(1);
  }
  console.log('\nALL QA CHECKS PASSED.');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
