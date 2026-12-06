// Rendert hausuebung.html (KaTeX) nach PDF und prueft Seitenueberlauf und Formelfehler.
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const eingabe = path.resolve(process.argv[2] || 'hausuebung.html');
  const ausgabe = path.resolve(process.argv[3] || '../Hausuebung_Stahlbau.pdf');
  await page.goto('file://' + eingabe);
  await page.waitForFunction(() => window.__mathDone === true, null, { timeout: 30000 });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);

  const bericht = await page.evaluate(() => {
    const out = { fehler: [], ueberlauf: [], breite: [], fuellung: [] };
    document.querySelectorAll('.katex-error').forEach(e => out.fehler.push(e.getAttribute('title') || e.textContent));
    document.querySelectorAll('.page').forEach((p, i) => {
      const inh = p.querySelector('.inhalt');
      if (inh.scrollHeight > inh.clientHeight + 1) {
        out.ueberlauf.push(`Seite ${i + 5}: Inhalt ${inh.scrollHeight}px > ${inh.clientHeight}px`);
      }
      const r = inh.getBoundingClientRect();
      let unten = 0;
      inh.querySelectorAll(':scope > *').forEach(el => { unten = Math.max(unten, el.getBoundingClientRect().bottom - r.top); });
      out.fuellung.push(`S${i + 5} ${Math.round(100 * unten / inh.clientHeight)}%`);
      // sichtbare Formeln, Tabellen, Kaesten gegen den Inhaltsbereich
      inh.querySelectorAll('.katex-html, table, .nw, .hinweis, .f, p, svg').forEach(el => {
        const b = el.getBoundingClientRect();
        if (b.width > 0 && b.right > r.right + 1.5) {
          const txt = (el.textContent || '').trim().slice(0, 50);
          out.breite.push(`Seite ${i + 5}: ${el.tagName.toLowerCase()}.${el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className} ragt ${Math.round(b.right - r.right)}px heraus: "${txt}"`);
        }
      });
      // SVG-Texte gegen den eigenen SVG-Rahmen (sonst abgeschnitten)
      inh.querySelectorAll('svg').forEach(svg => {
        const s = svg.getBoundingClientRect();
        svg.querySelectorAll('text').forEach(t => {
          const b = t.getBoundingClientRect();
          const raus = Math.max(s.left - b.left, b.right - s.right, s.top - b.top, b.bottom - s.bottom);
          if (b.width > 0 && raus > 1.0) {
            out.breite.push(`Seite ${i + 5}: SVG-Text "${t.textContent.slice(0, 40)}" ragt ${Math.round(raus)}px aus der Grafik`);
          }
        });
      });
    });
    out.breite = [...new Set(out.breite)].slice(0, 40);
    return out;
  });
  console.log('KaTeX-Fehler: ' + bericht.fehler.length);
  bericht.fehler.forEach(f => console.log('  ' + f));
  console.log('Fuellung: ' + bericht.fuellung.join(' | '));
  console.log('Seitenueberlauf: ' + (bericht.ueberlauf.length ? '\n  ' + bericht.ueberlauf.join('\n  ') : 'keiner'));
  console.log('Breitenueberlauf: ' + (bericht.breite.length ? '\n  ' + bericht.breite.join('\n  ') : 'keiner'));

  await page.pdf({
    path: ausgabe,
    format: 'A4', printBackground: true, margin: { top: 0, bottom: 0, left: 0, right: 0 },
  });
  await browser.close();
  console.log('PDF erzeugt: ' + path.basename(ausgabe));
})();
