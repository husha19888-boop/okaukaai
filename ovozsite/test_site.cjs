const { chromium } = require('playwright');
const B = 'http://127.0.0.1:8787';
let pass = 0, fail = 0; const fails = [];
function ok(c, m){ if(c){pass++; console.log('  ✓', m);} else {fail++; fails.push(m); console.log('  ✗ FAIL:', m);} }

(async () => {
  const browser = await chromium.launch();

  // --- 1. Birinchi ochilish: salom overlay + greeting audio ---
  let ctx = await browser.newContext({ viewport:{width:390,height:844}, deviceScaleFactor:2 });
  let p = await ctx.newPage();
  const net = {}; p.on('response', r => { if(r.url().includes('/assets/greeting')) net.greet = r.status(); });
  await p.goto(B, { waitUntil:'networkidle' });
  ok(await p.isVisible('#overlay.show') || await p.isVisible('.overlay.show'), 'Birinchi ochilishda salom-oynasi ko\'rinadi');
  ok(await p.$('#greet') !== null, 'Salom audio elementi bor');
  ok(net.greet === 200, 'greeting.mp3 yuklandi (200)');
  ok(await p.isVisible('text=ayol kishi ovozimi'), 'Savol matni ko\'rinadi');

  // --- 2. Ovoz tanlash -> overlay yopiladi + localStorage ---
  await p.click('[data-pick="ayol"]');
  await p.waitForTimeout(300);
  ok(!(await p.isVisible('.overlay.show')), 'Tanlovdan keyin oyna yopiladi');
  const ls = await p.evaluate(() => localStorage.getItem('okauka_voice'));
  ok(ls === 'ayol', 'Tanlangan ovoz localStorage\'da saqlandi (ayol)');
  ok(await p.evaluate(() => document.querySelector('.vbtn[data-voice="ayol"]').classList.contains('active')), 'Ayol tugmasi faol belgilandi');

  // --- 3. Reload -> oyna qayta chiqmaydi (eslab qoldi) ---
  await p.reload({ waitUntil:'networkidle' });
  await p.waitForTimeout(300);
  ok(!(await p.isVisible('.overlay.show')), 'Qayta yuklashda salom-oynasi chiqmaydi (eslab qoldi)');

  // --- 4. Namuna iboralar textarea'ni to'ldiradi + hisoblagich ---
  await p.click('#chips .chip >> nth=0');
  const tv = await p.inputValue('#txt');
  ok(tv.length > 0, 'Namuna ibora textarea\'ga qo\'yildi');
  const cc = await p.textContent('#cc');
  ok(parseInt(cc) === tv.length, 'Belgi hisoblagichi to\'g\'ri ('+cc+')');

  // --- 5. Tezlik tugmalari ---
  await p.click('.speed .sbtn[data-speed="1.1"]');
  ok(await p.evaluate(() => document.querySelector('.speed .sbtn[data-speed="1.1"]').classList.contains('active')), 'Tezlik "Tez" faollashdi');
  ok(await p.evaluate(() => !document.querySelector('.speed .sbtn[data-speed="1.0"]').classList.contains('active')), 'Avvalgi tezlik faolligi olindi');

  // --- 6. Bo'sh matn -> xato ---
  await p.fill('#txt', '   ');
  await p.click('#go');
  await p.waitForTimeout(500);
  ok((await p.textContent('#msg')).toLowerCase().includes('matn'), 'Bo\'sh matnda xato xabari chiqadi');

  // --- 7. Haqiqiy generatsiya (ayol, Vibi) -> audio + yuklab olish ---
  await p.fill('#txt', 'Qisqa sinov matni.');
  await p.click('#go');
  await p.waitForSelector('.player.show', { timeout: 60000 });
  const src = await p.getAttribute('#audio', 'src');
  ok(!!src && src.startsWith('blob:'), 'Ovoz yaratildi, audio manbasi o\'rnatildi');
  const dl = await p.getAttribute('#dl', 'href');
  ok(!!dl && dl.startsWith('blob:'), 'Yuklab olish havolasi o\'rnatildi');
  ok((await p.textContent('#msg')).includes('Tayyor'), 'Tayyor xabari ko\'rsatildi');

  // --- 8. Yuqoridagi tugma orqali ovozni almashtirish ---
  await p.click('.vbtn[data-voice="erkak"]');
  ok(await p.evaluate(() => localStorage.getItem('okauka_voice')==='erkak'), 'Ovozni erkakka almashtirish saqlandi');

  // --- 9. Tugma so'rov vaqtida bloklanadimi (ikki marta bosish) ---
  await p.fill('#txt', 'Ikkinchi sinov.');
  await p.click('#go');
  await p.waitForTimeout(150);
  const disabled = await p.evaluate(() => document.querySelector('#go').disabled);
  ok(disabled === true, 'So\'rov vaqtida "Ovoz yarat" tugmasi bloklanadi');
  await p.waitForSelector('.player.show', { timeout: 60000 }).catch(()=>{});

  // --- 10. Mobil: gorizontal toshib ketish yo'q ---
  const overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  ok(!overflow, 'Mobil ekranda gorizontal toshish yo\'q');

  // --- 11. maxlength 600 ---
  const ml = await p.getAttribute('#txt', 'maxlength');
  ok(ml === '600', 'Matn maydoni 600 belgiga cheklangan');

  await browser.close();
  console.log('\n=== NATIJA:', pass, 'o\'tdi,', fail, 'yiqildi ===');
  if(fail) { console.log('Yiqilganlar:', fails.join(' | ')); process.exit(1); }
})().catch(e => { console.error('TEST XATOSI:', e.message); process.exit(2); });
