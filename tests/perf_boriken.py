"""Frame times of ATLAS - Borikén while dragging, zooming and stepping through the years (main-thread time per frame; server on :8766 serving boriken/)."""
from playwright.sync_api import sync_playwright

JS = """async () => {
  const B = __bor, out = {}, run = async (name, n, f) => { const js = [], gap = []; let last = 0;
    for (let i = 0; i < n; i++) { const t = await new Promise(requestAnimationFrame); if (last) gap.push(t - last); last = t; const a = performance.now(); f(i); js.push(performance.now() - a); }
    const q = (a, p) => +a.sort((x, y) => x - y)[Math.floor(a.length * p)].toFixed(1); out[name] = {js95: q(js, .95), gap50: q(gap, .5), gap95: q(gap, .95)}; };
  await run('drag', 90, i => { B.M.x += i % 60 < 30 ? 4 : -4; B.zoomAt(1); });
  await run('zoom', 90, i => B.zoomAt(i < 45 ? 1.04 : 1 / 1.04));
  await run('years', 38, i => { B.S.y = 1952 + i % 19 * 4; B.render(true); });
  B.S.m = 'pop'; B.go('econ'); await run('population', 33, i => { const Y = B.D().econ.pop.years; B.S.py = Y[1 + i % 11]; B.render(true); });
  B.go('land'); for (const k of ['toxic', 'protected']) { B.topic(k); await new Promise(r => setTimeout(r, 600)); await run(k + ' drag', 90, i => { B.M.x += i % 60 < 30 ? 4 : -4; B.zoomAt(1); }); await run(k + ' zoom', 90, i => B.zoomAt(i < 45 ? 1.04 : 1 / 1.04)); }
  B.go('news'); await run('news drag', 90, i => { B.M.x += i % 60 < 30 ? 4 : -4; B.zoomAt(1); });
  B.go('work'); for (const k of ['jobs', 'unions', 'fights']) { B.wtopic(k); await new Promise(r => setTimeout(r, 400)); await run(k + ' drag', 60, i => { B.M.x += i % 60 < 30 ? 4 : -4; B.zoomAt(1); }); }
  out.paint = +B.M.stats.ms.toFixed(1); return out; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    for name, w, h, d, cpu in (('desktop', 1920, 1080, 1, 1), ('phone, 4x slower CPU', 390, 844, 3, 4)):
        g = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=d).new_page()
        g.goto('http://localhost:8766/#gobernacion')
        g.wait_for_function('window.__bor && __bor.M.relief && __bor.D().land')
        g.context.new_cdp_session(g).send('Emulation.setCPUThrottlingRate', {'rate': cpu})
        print(name, g.evaluate(JS))
