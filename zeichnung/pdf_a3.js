// Rendert zeichnung_a3.html als PDF (A3 quer, 1:1) und prueft die Beschriftung:
//  - Texte, die sich gegenseitig ueberdecken
//  - Linien (Bauteile, Masslinien, Achsen, Hinweislinien), die durch einen Text laufen
//  - Texte ausserhalb des Zeichnungsrahmens
const { chromium } = require('playwright');
const path = require('path');

const VARIANTEN = [['zeichnung_a3.html', 'Zeichnung_Holzbau_B3_A3.pdf'],
                  ['zeichnung_a3_papiermasse.html', 'Zeichnung_Holzbau_B3_A3_Papiermasse.pdf']];

(async () => {
  const browser = await chromium.launch();
  for (const [quelle, pdfname] of VARIANTEN) {
  console.log('== ' + pdfname);
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(__dirname, quelle));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(200);

  const bericht = await page.evaluate(() => {
    const svg = document.querySelector('svg');
    const sr = svg.getBoundingClientRect();
    const k = 420 / sr.width;                       // px -> mm
    const box = (el) => {
      const b = el.getBoundingClientRect();
      return { x1: (b.left - sr.left) * k, y1: (b.top - sr.top) * k, x2: (b.right - sr.left) * k, y2: (b.bottom - sr.top) * k };
    };
    // Glyphenhoehe statt Zeilenhoehe: Box oben/unten etwas einziehen
    const texte = [...svg.querySelectorAll('text')].map((t) => {
      const b = box(t);
      const fs = parseFloat(t.getAttribute('font-size'));
      const rot = t.hasAttribute('transform');
      const ein = 0.17 * fs;
      if (rot) { b.x1 += ein; b.x2 -= ein; } else { b.y1 += ein; b.y2 -= 0.12 * fs; }
      return { t: t.textContent, b };
    });
    const out = { text: [], linie: [], rahmen: [] };
    const schnitt = (a, b, tol) => a.x1 < b.x2 - tol && b.x1 < a.x2 - tol && a.y1 < b.y2 - tol && b.y1 < a.y2 - tol;
    for (let i = 0; i < texte.length; i++) {
      for (let j = i + 1; j < texte.length; j++) {
        if (schnitt(texte[i].b, texte[j].b, 0.05)) out.text.push(`"${texte[i].t}" <-> "${texte[j].t}"`);
      }
      const b = texte[i].b;
      if (b.x1 < 20.5 || b.x2 > 409.5 || b.y1 < 10.5 || b.y2 > 286.5) out.rahmen.push(texte[i].t);
    }
    // Liniensegmente sammeln (line, polyline, polygon); Kreise und gefuellte Symbole ausgenommen
    const seg = [];
    svg.querySelectorAll('line').forEach((l) => seg.push([+l.getAttribute('x1'), +l.getAttribute('y1'), +l.getAttribute('x2'), +l.getAttribute('y2'), l]));
    svg.querySelectorAll('polyline, polygon').forEach((p) => {
      if (p.getAttribute('fill') === '#000') return;
      const pts = p.getAttribute('points').trim().split(/\s+/).map((s) => s.split(',').map(Number));
      if (p.tagName === 'polygon') pts.push(pts[0]);
      for (let i = 0; i + 1 < pts.length; i++) seg.push([pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], p]);
    });
    // Segment-Rechteck-Schnitt (Liang-Barsky)
    const trifft = (s, r) => {
      let [x1, y1, x2, y2] = s; let t0 = 0, t1 = 1; const dx = x2 - x1, dy = y2 - y1;
      const p = [-dx, dx, -dy, dy], q = [x1 - r.x1, r.x2 - x1, y1 - r.y1, r.y2 - y1];
      for (let i = 0; i < 4; i++) {
        if (p[i] === 0) { if (q[i] < 0) return false; }
        else { const t = q[i] / p[i]; if (p[i] < 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t); }
      }
      return t0 < t1;
    };
    texte.forEach((tx) => {
      const r = { x1: tx.b.x1 + 0.1, y1: tx.b.y1 + 0.1, x2: tx.b.x2 - 0.1, y2: tx.b.y2 - 0.1 };
      seg.forEach((s) => {
        if (trifft(s, r)) out.linie.push(`"${tx.t}" von Linie (${s[0].toFixed(1)},${s[1].toFixed(1)})-(${s[2].toFixed(1)},${s[3].toFixed(1)}) gekreuzt`);
      });
    });
    out.linie = [...new Set(out.linie)];
    return out;
  });
  console.log('Text/Text-Ueberdeckung: ' + (bericht.text.length ? '\n  ' + bericht.text.join('\n  ') : 'keine'));
  console.log('Linie durch Text: ' + (bericht.linie.length ? '\n  ' + bericht.linie.join('\n  ') : 'keine'));
  console.log('Text ausserhalb Rahmen: ' + (bericht.rahmen.length ? bericht.rahmen.join(' | ') : 'keiner'));

  const ziel = path.resolve(__dirname, '..', pdfname);
  await page.pdf({ path: ziel, width: '420mm', height: '297mm', printBackground: true, margin: { top: 0, bottom: 0, left: 0, right: 0 } });
  await page.close();
  console.log('PDF erzeugt: ' + pdfname);
  }
  await browser.close();
})();
