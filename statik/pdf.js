// Rendert statische_berechnung.html (KaTeX) als PDF und prüft Formelfehler, Seiten- und Breitenüberlauf
// sowie SVG-Beschriftungen, die aus ihrer Skizze ragen.   node pdf.js [eingabe.html] [ausgabe.pdf]
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const eingabe = path.resolve(process.argv[2] || path.join(__dirname, 'statische_berechnung.html'));
  const ausgabe = path.resolve(process.argv[3] || path.join(__dirname, '..', 'Hausarbeit_Holzbau_B3.pdf'));
  await page.goto('file://' + eingabe);
  await page.waitForFunction(() => window.__mathDone === true, null, { timeout: 30000 });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);

  const bericht = await page.evaluate(() => {
    const out = { fehler: [], ueberlauf: [], breite: [], fuellung: [] };
    document.querySelectorAll('.katex-error').forEach(e => out.fehler.push(e.getAttribute('title') || e.textContent));
    document.querySelectorAll('.page').forEach((p, i) => {
      const name = i === 0 ? 'Deckblatt' : `S${i}`;
      const inh = p.querySelector('.inhalt') || p.querySelector('.db');
      if (inh.scrollHeight > inh.clientHeight + 1) {
        out.ueberlauf.push(`${name}: Inhalt ${inh.scrollHeight}px > ${inh.clientHeight}px`);
      }
      const r = inh.getBoundingClientRect();
      let unten = 0;
      inh.querySelectorAll(':scope > *').forEach(el => { unten = Math.max(unten, el.getBoundingClientRect().bottom - r.top); });
      out.fuellung.push(`${name} ${Math.round(100 * unten / inh.clientHeight)}%`);
      inh.querySelectorAll('.katex-html, table, .nw, .hinweis, .erg, .f, p, li, svg').forEach(el => {
        const b = el.getBoundingClientRect();
        if (b.width > 0 && b.right > r.right + 1.5) {
          const cls = el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className;
          out.breite.push(`${name}: ${el.tagName.toLowerCase()}.${cls} ragt ${Math.round(b.right - r.right)}px heraus: "${(el.textContent || '').trim().slice(0, 50)}"`);
        }
      });
      // Formeln: rechter Rand jedes Formelteils gegen den Inhaltsbereich (Displayformeln sind Blöcke)
      inh.querySelectorAll('.katex .base').forEach(el => {
        const b = el.getBoundingClientRect();
        if (b.width > 0 && b.right > r.right + 1.5) {
          const f = el.closest('.katex');
          out.breite.push(`${name}: Formel ragt ${Math.round(b.right - r.right)}px heraus: "${(f.textContent || '').trim().slice(0, 50)}"`);
        }
      });
      inh.querySelectorAll('svg').forEach(svg => {
        const s = svg.getBoundingClientRect();
        svg.querySelectorAll('text').forEach(t => {
          const b = t.getBoundingClientRect();
          const raus = Math.max(s.left - b.left, b.right - s.right, s.top - b.top, b.bottom - s.bottom);
          if (b.width > 0 && raus > 1.0) {
            out.breite.push(`${name}: SVG-Text "${t.textContent.slice(0, 40)}" ragt ${Math.round(raus)}px aus der Skizze`);
          }
        });
      });
    });
    out.breite = [...new Set(out.breite)].slice(0, 40);
    return out;
  });
  console.log('KaTeX-Fehler: ' + bericht.fehler.length);
  bericht.fehler.forEach(f => console.log('  ' + f));
  console.log('Füllung: ' + bericht.fuellung.join(' | '));
  console.log('Seitenüberlauf: ' + (bericht.ueberlauf.length ? '\n  ' + bericht.ueberlauf.join('\n  ') : 'keiner'));
  console.log('Breitenüberlauf: ' + (bericht.breite.length ? '\n  ' + bericht.breite.join('\n  ') : 'keiner'));

  await page.pdf({ path: ausgabe, format: 'A4', printBackground: true, margin: { top: 0, bottom: 0, left: 0, right: 0 } });
  await browser.close();
  console.log('PDF erzeugt: ' + path.basename(ausgabe));
  if (bericht.fehler.length || bericht.ueberlauf.length || bericht.breite.length) process.exit(1);
})();
