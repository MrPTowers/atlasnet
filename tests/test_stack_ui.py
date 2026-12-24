"""Stacked story markers (overlapping News markers: scroll to cycle, dimming, phone card, settings).
Needs the local server: python -m http.server 8765 --directory site (preview 'atlas')."""
import copy
import json
import pathlib
import pytest
from playwright.sync_api import sync_playwright

URL = 'http://localhost:8765/index.html'
ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
NEWS = json.loads((pathlib.Path(__file__).resolve().parent.parent / 'site/data/news.json').read_text(encoding='utf-8'))
VIEW = {'lat': 31.8, 'lng': 35.2, 'altitude': 2.2}


def story(id, cat, level, lat, lng, space=False):
    s = copy.deepcopy(NEWS['days'][0]['stories'][0])
    s.update(id=id, cat=cat, level=level, lat=lat, lng=lng, space=space, place=id.upper() + ' place',
             headline='Headline ' + id, countries=['Israel'])
    return s


FIX = copy.deepcopy(NEWS)
FIX['days'][0]['stories'] = [story('jer', 'elections', 3, 31.78, 35.22), story('ram', 'diplomacy', 2, 31.90, 35.20),
                             story('gaz', 'conflict', 2, 31.50, 34.47), story('doh', 'diplomacy', 1, 25.29, 51.53),
                             story('orb', 'other', 1, 40.0, 20.0, space=True),
                             story('bag', 'conflict', 1, 33.31, 44.36), story('bas', 'trade', 1, 33.0, 44.6)]
ON_SCREEN = ['jer', 'ram', 'gaz', 'doh', 'bag', 'bas']


@pytest.fixture(scope='module')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(args=ARGS)
        yield b
        b.close()


def boot(browser, vp=None, storage=None, touch=False, mobile=False):
    ctx = browser.new_context(viewport=vp or {'width': 1440, 'height': 900}, has_touch=touch, is_mobile=mobile)
    pg = ctx.new_page()
    pg.route('**/data/news.json', lambda r: r.fulfill(body=json.dumps(FIX), content_type='application/json'))
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    if storage:
        pg.add_init_script('(' + json.dumps(storage) + ').forEach(([k,v])=>localStorage.setItem(k,v))')
    pg.goto(URL)
    pg.wait_for_function('document.querySelector("#boot")&&document.querySelector("#boot").classList.contains("gone")', timeout=90000)
    pg.wait_for_timeout(2800)  # the boot fly-in (2.6 s tween) would override our view
    view(pg)
    return pg


def view(pg):
    """fixture view, no auto-rotation, every on-screen marker locked on"""
    pg.mouse.move(5, pg.viewport_size['height'] - 5)
    pg.evaluate('v=>{const w=__atlas.world;w.controls().autoRotate=false;w.pointOfView(v,0)}', VIEW)
    pg.wait_for_function('ids=>ids.every(id=>{const m=__atlas.MK.L.find(m=>m.s.id===id);return m&&m.on})', arg=ON_SCREEN, timeout=20000)
    settle(pg, VIEW)


STILL = """v=>{const A=window.__atlas,c=A.world.camera().position,p=A.world.pointOfView(),k=[c.x,c.y,c.z].map(n=>n.toFixed(3)).join();
 const t=performance.now(),slow=t-(window._t||0)>1500;window._t=t;
 window._n=window._k===k&&!slow?window._n+1:0;window._k=k;
 if(v&&(Math.abs(p.lat-v.lat)>.01||Math.abs(p.lng-v.lng)>.01||Math.abs(p.altitude-v.altitude)>.001)){A.world.pointOfView(v,0);window._n=0}
 return window._n>5}"""


def settle(pg, at=None):
    """wait until the camera stops (fly-to tweens and the controls' easing), at the view `at` if given: a fly-to still running
    takes the camera away again. Counted in drawn
    frames, none of them slow: without a GPU one frame can take seconds after a selection, and nothing moves meanwhile."""
    # without damping the globe stops coasting at the next frame; it fades per frame, so it takes very long on a slow machine
    pg.evaluate('()=>{window._k=null;window._n=0;__atlas.world.controls().enableDamping=false}')
    pg.wait_for_function(STILL, arg=at, polling='raf', timeout=60000)
    pg.evaluate('()=>{__atlas.world.controls().enableDamping=true}')


SHOWN = 'q=>{const e=document.querySelector(q);return !!e&&e.getClientRects().length>0}'


def until(pg, js, arg=None):
    """wait for a state; a fixed delay is too short on a busy machine"""
    pg.wait_for_function(js, arg=arg, timeout=15000)


def focus(pg, i):
    """the stack's focus is on story i, and the 120 ms pause between two wheel steps is over"""
    until(pg, 'i=>__atlas.STK.i===i', i)
    pg.wait_for_timeout(140)


def opened(pg, id):
    until(pg, 'id=>!!__atlas.S.story&&__atlas.S.story.id===id', id)


def card(pg, on=True):
    until(pg, f'on=>({SHOWN})("#mkcard")===on', on)


def reset(pg, memory=False):
    pg.keyboard.press('Escape')
    if pg.evaluate('()=>{const A=window.__atlas;if(A.S.story||A.S.country){A.closeSide();return true}return false}'):
        pg.wait_for_timeout(1600)
    view(pg)
    if memory:
        pg.wait_for_timeout(2100)


@pytest.fixture(scope='module')
def page(browser):
    pg = boot(browser)
    yield pg
    assert pg.errors == [], pg.errors
    pg.context.close()


def scr(pg, id):
    return pg.evaluate('id=>__atlas.MK.scr(__atlas.MK.L.find(m=>m.s.id===id))', id)


def dims(pg):
    return pg.evaluate('()=>Object.fromEntries(__atlas.MK.L.map(m=>[m.s.id,__atlas.MK.dimOf(m.s)]))')


# ---------- Task 1: stack grouping and per-marker dimming ----------
def test_groups_chain(page):  # A–B and B–C overlap, A–C don't → one group; D alone
    g = page.evaluate('__atlas.MK.groups([{x:0,y:0,R:10},{x:18,y:0,R:10},{x:36,y:0,R:10},{x:200,y:0,R:10}])')
    assert sorted(map(sorted, g)) == [[0, 1, 2], [3]]


def test_stack_at(page):
    x, y = scr(page, 'ram')
    assert page.evaluate('([x,y])=>(__atlas.MK.stackAt(x,y)||[]).map(s=>s.id)', [x, y]) == ['jer', 'ram', 'gaz']
    x, y = scr(page, 'doh')
    assert page.evaluate('([x,y])=>__atlas.MK.stackAt(x,y)', [x, y]) is None


def test_set_dim(page):
    page.evaluate("()=>{const M=__atlas.MK,L=M.L.map(m=>m.s),f=id=>L.find(s=>s.id===id);M.setDim([f('jer'),f('ram'),f('gaz')],f('ram'))}")
    d = dims(page)
    assert d['ram'] == 1 and abs(d['jer'] - 0.3) < 1e-6 and abs(d['gaz'] - 0.3) < 1e-6 and d['doh'] == 1
    page.evaluate('__atlas.MK.setDim(null,null)')
    assert set(dims(page).values()) == {1}


def test_focus_drawn_last(page):
    page.evaluate("()=>{const M=__atlas.MK,L=M.L.map(m=>m.s),f=id=>L.find(s=>s.id===id);M.setDim([f('jer'),f('ram'),f('gaz')],f('ram'))}")
    i = page.evaluate("__atlas.MK.L.findIndex(m=>m.s.id==='ram')")
    idx = page.evaluate('Array.from(__atlas.MK.br.geometry.index.array).slice(-6)')
    assert sorted(set(idx)) == [i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3]
    page.evaluate('__atlas.MK.setDim(null,null)')


def test_mkset_resets_dim(page):  # Review Focus 2
    page.evaluate("()=>{const M=__atlas.MK;M.setDim(M.L.map(m=>m.s),null);M.set(M.L.map(m=>m.s))}")
    assert set(dims(page).values()) == {1}


def test_dim_space_story(page):  # Review Focus 5
    page.evaluate("()=>{const M=__atlas.MK,L=M.L.map(m=>m.s);M.setDim(L,L.find(s=>s.id==='jer'))}")
    assert abs(dims(page)['orb'] - 0.3) < 1e-6
    assert page.evaluate('__atlas.MK.rip.geometry.attributes.aD.count') == 6 * 4  # ripples: surface stories only
    page.evaluate('__atlas.MK.setDim(null,null)')


# ---------- Task 2: desktop popup, wheel / keys cycling, click opens the focus ----------
def hover(pg, id):
    x, y = scr(pg, id)
    pg.mouse.move(x, y)
    until(pg, f'''([id,x,y])=>{{const A=__atlas,g=A.MK.stackAt(x,y),L=A.STK.list;return ({SHOWN})('#mktip')&&(g?!!L&&L.some(s=>s.id===id):L===null)}}''', [id, x, y])
    return x, y


def alt(pg):
    return pg.evaluate('__atlas.world.pointOfView().altitude')


def zoomed(pg, a):
    until(pg, 'a=>Math.abs(__atlas.world.pointOfView().altitude-a)>1e-3', a)


def test_popup_counter(page):
    reset(page, memory=True)
    hover(page, 'gaz')
    assert '1 / 3' in page.inner_text('#mktip .stk')
    assert page.evaluate('__atlas.STK.list[0].id') == 'jer'
    assert 'Headline jer' in page.inner_text('#mktip')


def test_lone_marker_has_no_counter(page):
    reset(page)
    hover(page, 'doh')
    assert page.is_visible('#mktip') and page.locator('#mktip .stk').count() == 0


def test_wheel_cycles_not_zoom(page):
    reset(page, memory=True)
    hover(page, 'jer')
    a = alt(page)
    page.mouse.wheel(0, 100)
    focus(page, 1)
    assert abs(alt(page) - a) < 1e-6
    assert '2 / 3' in page.inner_text('#mktip .stk') and 'Headline ram' in page.inner_text('#mktip')
    d = dims(page)
    assert d['ram'] == 1 and abs(d['jer'] - 0.3) < 1e-6 and abs(d['gaz'] - 0.3) < 1e-6 and d['doh'] == 1


def test_wraps_and_click_opens_focus(page):
    reset(page, memory=True)
    x, y = hover(page, 'jer')
    for i in (1, 2, 0):
        page.mouse.wheel(0, 100)
        focus(page, i)
    page.mouse.wheel(0, -100)
    focus(page, 2)
    page.mouse.click(x, y)
    opened(page, 'gaz')


def test_keys_cycle(page):
    reset(page, memory=True)
    hover(page, 'jer')
    page.keyboard.press('ArrowDown')
    focus(page, 1)
    page.keyboard.press('ArrowUp')
    focus(page, 0)


def test_trackpad_burst(page):  # Review Focus 4
    reset(page, memory=True)
    hover(page, 'jer')
    a = alt(page)
    for k in range(20):
        page.mouse.wheel(0, 10)
        page.wait_for_timeout(130 if k % 10 == 0 else 15)
    focus(page, 2)
    assert abs(alt(page) - a) < 1e-6


def test_leave_clears_and_memory(page):
    reset(page, memory=True)
    hover(page, 'jer')
    page.mouse.wheel(0, 100)
    focus(page, 1)
    hover(page, 'doh')
    assert page.evaluate('__atlas.STK.list') is None and set(dims(page).values()) == {1}
    hover(page, 'jer')
    assert page.evaluate('__atlas.STK.i') == 1  # back within 2 s
    hover(page, 'doh')
    page.wait_for_timeout(2100)
    hover(page, 'jer')
    assert page.evaluate('__atlas.STK.i') == 0


def test_single_marker_wheel_zooms(page):
    reset(page)
    hover(page, 'doh')
    a = alt(page)
    page.mouse.wheel(0, 200)
    zoomed(page, a)


def test_rotation_clears_focus(page):  # Review Focus 1
    reset(page)
    hover(page, 'jer')
    assert page.evaluate('__atlas.STK.list') is not None
    page.evaluate("()=>{__atlas.world.pointOfView({lat:31.8,lng:60,altitude:2.2},0)}")
    page.wait_for_function('()=>__atlas.STK.list===null', timeout=5000)  # not a fixed wait: slow on a busy machine
    page.wait_for_timeout(100)
    assert set(dims(page).values()) == {1}


def test_selected_story_in_stack(page):  # Review Focus 3
    reset(page, memory=True)
    x, y = hover(page, 'jer')
    page.mouse.click(x, y)  # selects jer, flies to it
    opened(page, 'jer')
    page.wait_for_timeout(1800)
    settle(page)
    page.mouse.move(5, 895)
    page.wait_for_timeout(2100)
    x, y = hover(page, 'jer')
    page.mouse.wheel(0, 100)
    focus(page, 1)
    assert abs(page.evaluate('__atlas.MK.dimOf(__atlas.S.story)') - 0.3) < 1e-6
    page.mouse.click(x, y)
    opened(page, 'ram')


# ---------- Task 3: settings popup (Sound + wheel mode), replacing SFX ----------
def test_gear_replaces_sfx(page):
    reset(page)
    assert page.is_visible('#gear') and not page.is_visible('#snd')
    page.click('#gear')
    assert page.is_visible('#settings') and page.is_visible('#snd') and page.is_visible('#setwheel')
    assert page.get_attribute('#gear', 'aria-expanded') == 'true'
    t = page.inner_text('#settings')
    for copy_ in ['SETTINGS', 'Sound effects', 'Cycle stacked stories', 'Scroll wheel', 'Shift + scroll wheel']:
        assert copy_ in t
    page.click('#snd')
    assert page.get_attribute('#snd', 'aria-pressed') == 'true' and page.inner_text('#snd') == 'ON'
    page.click('#snd')
    page.keyboard.press('Escape')
    assert not page.is_visible('#settings') and page.get_attribute('#gear', 'aria-expanded') == 'false'
    page.click('#gear')
    page.mouse.click(700, 500)  # outside click closes
    assert not page.is_visible('#settings')


def test_shift_mode(page):
    reset(page, memory=True)
    page.click('#gear')
    page.check('input[name=stackwheel][value=shift]')
    page.keyboard.press('Escape')
    assert page.evaluate("localStorage.getItem('atlas-stackwheel')") == 'shift'
    hover(page, 'jer')
    assert '⇧ scroll' in page.inner_text('#mktip .stk')
    a = alt(page)
    page.mouse.wheel(0, 200)
    zoomed(page, a)
    assert page.evaluate('__atlas.STK.i') == 0
    settle(page)
    hover(page, 'jer')
    page.keyboard.down('Shift')
    page.mouse.wheel(0, 100)
    page.keyboard.up('Shift')
    focus(page, 1)
    page.click('#gear')
    page.check('input[name=stackwheel][value=wheel]')
    page.keyboard.press('Escape')
    assert page.evaluate("localStorage.getItem('atlas-stackwheel')") == 'wheel'


def test_setting_persists(browser):
    pg = boot(browser, storage=[['atlas-stackwheel', 'shift']])
    assert pg.evaluate('__atlas.S.wheel') == 'shift'
    pg.click('#gear')
    assert pg.is_checked('input[name=stackwheel][value=shift]')
    assert pg.errors == [], pg.errors
    pg.context.close()


# ---------- Task 4: phone swipe card ----------
@pytest.fixture(scope='module')
def phone(browser):
    pg = boot(browser, vp={'width': 390, 'height': 844}, touch=True)
    yield pg
    assert pg.errors == [], pg.errors
    pg.context.close()


def picked(pg):
    """globe.gl looks under the pointer once per frame, at most every 50 ms: a click before that counts for the old position"""
    pg.wait_for_timeout(60)
    pg.evaluate('()=>new Promise(r=>{let n=0;(function f(){if(++n>3)r();else requestAnimationFrame(f)})()})')


def tap(pg, x, y):
    pg.mouse.move(x, y)
    picked(pg)
    pg.mouse.click(x, y)
    pg.wait_for_timeout(400)  # globe.gl reports a globe click ~150 ms after it


def phone_reset(pg):
    if pg.evaluate('()=>{const A=window.__atlas;if(A.S.story||A.S.country){A.closeSide();return true}return false}'):
        pg.wait_for_timeout(1600)  # closing may fly the globe back
    view(pg)


def test_phone_tap_stack_opens_card(phone):
    phone_reset(phone)
    x, y = scr(phone, 'jer')
    tap(phone, x, y)
    card(phone)
    assert phone.evaluate('__atlas.S.story') is None and phone.evaluate('__atlas.S.country') is None
    assert '1 / 3' in phone.inner_text('#mkcard') and 'Headline jer' in phone.inner_text('#mkcard')
    assert not phone.is_visible('#mktip')
    d = dims(phone)
    assert d['jer'] == 1 and abs(d['ram'] - 0.3) < 1e-6


def test_phone_arrows_swipe_and_open(phone):
    phone_reset(phone)
    x, y = scr(phone, 'jer')
    tap(phone, x, y)
    phone.click('#mkcard button.next')
    focus(phone, 1)
    assert '2 / 3' in phone.inner_text('#mkcard')
    b = phone.locator('#mkcard .mkb').bounding_box()
    cx, cy = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
    phone.mouse.move(cx + 60, cy)
    phone.mouse.down()
    phone.mouse.move(cx - 60, cy, steps=5)
    phone.mouse.up()
    focus(phone, 2)
    assert phone.is_visible('#mkcard')
    phone.click('#mkcard button.prev')
    focus(phone, 1)
    phone.click('#mkcard .mkb')
    opened(phone, 'ram')
    card(phone, False)


def test_phone_single_marker_opens(phone):
    phone_reset(phone)
    x, y = scr(phone, 'doh')
    tap(phone, x, y)
    opened(phone, 'doh')
    card(phone, False)


def test_phone_tap_elsewhere_closes(phone):
    phone_reset(phone)
    x, y = scr(phone, 'jer')
    tap(phone, x, y)
    card(phone)
    tap(phone, x - 60, y + 80)  # globe (Sinai), no marker: only closes the card
    card(phone, False)
    assert set(dims(phone).values()) == {1}
    assert phone.evaluate('__atlas.S.country') is None and phone.evaluate('__atlas.S.story') is None


def test_phone_drag_closes(phone):
    phone_reset(phone)
    x, y = scr(phone, 'jer')
    tap(phone, x, y)
    card(phone)
    phone.mouse.move(x + 80, y + 60)
    phone.mouse.down()
    phone.mouse.move(x + 160, y + 60, steps=8)
    phone.mouse.up()
    card(phone, False)
    assert phone.evaluate('__atlas.STK.list') is None


def test_phone_settings_hides_wheel_row(phone):
    phone.click('#gear')
    assert phone.is_visible('#snd') and not phone.is_visible('#setwheel')
    phone.keyboard.press('Escape')


# ---------- final review fixes ----------
WHEEL = """([x,y,o])=>{const c=document.elementFromPoint(x,y);return c.dispatchEvent(new WheelEvent('wheel',Object.assign({bubbles:true,cancelable:true,clientX:x,clientY:y},o)))}"""


def test_wheel_line_mode_one_notch(page):  # Firefox: deltaMode 1, deltaY 3 per notch
    reset(page, memory=True)
    x, y = hover(page, 'jer')
    page.evaluate(WHEEL, [x, y, {'deltaY': 3, 'deltaMode': 1}])
    focus(page, 1)


def test_pinch_zoom_not_swallowed(page):  # trackpad pinch = wheel with ctrlKey
    reset(page, memory=True)
    x, y = hover(page, 'jer')
    a = alt(page)
    page.evaluate(WHEEL, [x, y, {'deltaY': 100, 'ctrlKey': True}])
    zoomed(page, a)  # by globe.gl
    assert page.evaluate('__atlas.STK.i') == 0


def test_arc_click_opens_focused(page):  # with arcs on, a click on a stack can land on an arc
    reset(page, memory=True)
    x, y = hover(page, 'jer')
    page.mouse.wheel(0, 100)
    focus(page, 1)
    page.evaluate("([x,y])=>{const A=__atlas,g=A.MK.L.find(m=>m.s.id==='gaz').s;A.world.onArcClick()({s:g},{clientX:x,clientY:y})}", [x, y])
    opened(page, 'ram')


def test_phone_second_stack_keeps_card(phone):
    phone_reset(phone)
    x, y = scr(phone, 'jer')
    tap(phone, x, y)
    card(phone)
    x, y = scr(phone, 'bag')
    tap(phone, x, y)
    until(phone, '()=>!!__atlas.STK.list&&__atlas.STK.list[0].id==="bag"')
    assert phone.is_visible('#mkcard') and 'Headline bag' in phone.inner_text('#mkcard')
    assert phone.evaluate('__atlas.STK.list.map(s=>s.id)') == ['bag', 'bas']


@pytest.fixture(scope='module')
def tablet(browser):
    pg = boot(browser, vp={'width': 1024, 'height': 768}, touch=True, mobile=True)
    yield pg
    assert pg.errors == [], pg.errors
    pg.context.close()


def test_tablet_touch_tap_opens_card(tablet):
    assert tablet.evaluate('innerWidth') > 760
    x, y = scr(tablet, 'jer')
    tablet.touchscreen.tap(x, y)
    tablet.wait_for_selector('#mkcard', state='visible', timeout=5000)
    assert tablet.is_visible('#mkcard') and tablet.evaluate('__atlas.S.story') is None


def test_tablet_hides_wheel_setting(tablet):
    tablet.click('#gear')
    assert tablet.is_visible('#snd') and not tablet.is_visible('#setwheel')
    tablet.keyboard.press('Escape')


def test_quick_tap_uses_its_own_position(tablet):
    """globe.gl looks under the pointer every 50 ms at most: a tap shorter than that must neither be lost nor open the country tapped before"""
    for q, n in (((23.0, 45.0), 'Saudi Arabia'), ((26.5, 30.0), 'Egypt'), ((23.0, 45.0), 'Saudi Arabia')):
        phone_reset(tablet)
        tablet.touchscreen.tap(40, tablet.viewport_size['height'] - 20)  # the last known position is off the globe
        settle(tablet, VIEW)
        p = tablet.evaluate('([a,b])=>{const c=__atlas.world.getScreenCoords(a,b),r=document.querySelector("#globe canvas").getBoundingClientRect();return [c.x+r.left,c.y+r.top]}', q)
        tablet.touchscreen.tap(*p)
        until(tablet, 'n=>__atlas.S.country===n', n)
