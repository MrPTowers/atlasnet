'use strict';
{
const $ = i => document.getElementById(i);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const href = u => /^https?:\/\//.test(u) ? esc(u) : '#';
const store = {get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { } }};
const S = {lang: store.get('boriken-lang') === 'en' ? 'en' : 'es', mode: 'news', nd: null, cal: null, wt: 'jobs', wm: 'pay', era: 0, y: 2024, st: '2024', q: 0, ch: 'senate', mun: null, dist: null, pow: null, m: 'poverty', py: 2025, oy: 2026, ty: 2024, tp: 'bases', by: 2026, pt: null};
const MODES = {news: 'noticias', gov: 'gobernacion', status: 'estatus', mayors: 'alcaldias', leg: 'legislatura', power: 'poder', econ: 'economia', work: 'trabajo', debt: 'junta-y-deuda', land: 'tierra-y-bases'};

/* every word of the interface, in both languages */
const T = {
  es: {news: 'Noticias', work: 'Trabajo', newsT: d => `Noticias del ${d}`, newsH: 'Resúmenes de lo que publicaron los medios enlazados. El punto en el mapa marca dónde ocurre.', CAT: {labour: 'Trabajo', land: 'Tierra y vivienda', colony: 'Colonia y bases', services: 'Servicios', politics: 'Política', other: 'Otros'}, whole: 'Toda la isla', why: 'Por qué importa', thread: 'Antes', days: 'Días anteriores', noNews: 'No hay noticias guardadas.', newsM: 'En las noticias', noneM: 'Ninguna noticia de los días cargados.', from: d => `noticia del ${d}`, allNews: '← Todas las noticias', prevM: 'Mes anterior', nextM: 'Mes siguiente', wait: 'Buscando…',
    dens: 'Asalariados en una unión', densN: 'Encuesta del Departamento del Trabajo. No hay información después de 2014.',
    WT: {jobs: 'Empleos y paga', unions: 'Uniones y votaciones', fights: 'Huelgas y luchas', rights: 'Tus derechos'}, WM: {pay: 'Paga semanal promedio', grow: 'Cambio en empleos, 2014 a 2025', pub: 'Empleos del gobierno'}, jobsT: (n, p) => `${n} empleos, $${p} por semana`, jobsN: n => `${n} empleos`, q1: (n, p) => `Primer trimestre de 2026: ${n} empleos, $${p} por semana.`, sect: 'Dónde está el empleo', SE: {gob: 'Gobierno', make: 'Manufactura', trade: 'Comercio y transporte', fin: 'Finanzas y bienes raíces', prof: 'Servicios a empresas', care: 'Salud y educación privadas', food: 'Hoteles, comida y ocio', other: 'Otros servicios', nat: 'Agricultura y minería', build: 'Construcción', info: 'Información'}, hid: a => `La agencia oculta la cifra de: ${a}.`, y25: 'promedio de 2025', unionsL: 'Las uniones principales', votesL: 'Votaciones para tener unión', forA: (a, b) => `${a} a favor, ${b} en contra`, memb: (n, y) => `${n} (${y})`, SEC: {pub: 'Sector público', priv: 'Sector privado', both: 'Público y privado'}, RES: {won: 'Ganó la unión', lost: 'Perdió la unión', unk: 'Resultado no claro'}, moreV: n => `Ver ${n} más`, uvN: n => n === 1 ? '1 votación' : `${n} votaciones`, wonN: n => `ganó la unión en ${n}`, decert: 'votación para quitar la unión', nlrb: 'Junta Nacional de Relaciones del Trabajo (NLRB), resultados de Puerto Rico', uvT: (n, w) => `Desde 2004 hubo ${n} votaciones en empresas privadas. La unión ganó ${w}.`, uvH: 'Cada fila: votos por la unión y votos en contra. Solo la empresa privada: los empleados del gobierno votan bajo otra ley y no hay una lista pública.', ERA: ['Todas', '1895–1930', '1931–1969', '1970–1999', '2000–2019', '2020–hoy'], OUT: {won: 'Ganada', part: 'Ganada en parte', lost: 'Perdida', open: 'Abierta', unk: 'Resultado no documentado'}, fightsT: n => `${n} huelgas y luchas`, noPlace: 'En toda la isla o sin un lugar documentado', help: 'Dónde reclamar',
    land: 'Tierra y bases', mil: 'Lo militar', soil: 'La tierra', topic: 'Tema', loading: 'Cargando…', TP: {bases: 'Bases, hoy y antes', vieques: 'Vieques y Culebra', toxic: 'Contaminación', wars: 'Guerras y reclutamiento', farms: 'Dueños y fincas', coast: 'Costa y rescates', protected: 'Tierra protegida'},
    basesT: (n, y) => `${n} ${n === 1 ? 'instalación' : 'instalaciones'} en uso en ${y}`, inuse: 'En uso', shut: 'Cerrada', now: 'hoy', used: 'En uso', milland: 'Terreno militar', refuge: 'Refugio federal', toxT: (a, b) => `${a} lugares contaminados siguen en la lista federal, ${b} salieron`, listed: 'Sigue en la lista', deleted: 'Ya salió', navy: 'Lo contaminó la Marina', listS: d => `En la lista desde ${d}`, listE: d => `hasta ${d}`, vetT: p => `${p}% de la población adulta es veterana`, ofAdults: 'veteranos por cada 100 adultos',
    farmT: n => `${n} fincas`, farmS: (p, n) => `${p}% de la isla es terreno de fincas (${n} cuerdas)`, hidden: 'Dato oculto por el censo', farmland: 'Terreno de fincas', farmsN: n => n === 1 ? '1 finca' : `${n} fincas`, protT: p => `${p}% de la tierra está protegida`, prot: 'Tierra protegida', karst: 'Zona del carso', area: 'Área protegida', noK: p => `sin el carso, ${p}%`, coastT: 'Peleas por la costa y la tierra', st: {open: 'Abierta', won: 'Ganada', lost: 'Perdida'}, asOfS: d => `Según una fuente de ${d}`, vets: 'Veteranos', here: 'En este municipio', none: 'No hay ninguno documentado', biggest: 'Las áreas más grandes', since1: y => `desde ${y}`, onMap: 'En el mapa', backAll: '← Volver a la lista',
    econ: 'Economía', debt: 'Junta y deuda', measure: 'Qué muestra el mapa', high: 'Los más altos', low: 'Los más bajos', gain: 'Los que más ganaron', loss: 'Los que más perdieron', compare: 'Comparación', all: 'Todas las medidas', popH: 'Población desde 1920', people: 'habitantes', since2: y => `desde ${y}`, distr: 'Distrito de LUMA', hoursY: 'Horas sin luz por cliente, toda la isla', hours: 'horas', fy: y => `año fiscal ${y}`, times: n => `${n} interrupciones por cliente`, distNote: d => `Cifra de todo el distrito de ${d}, no solo de este municipio.`, noTax: 'El informe solo nombra los diez municipios con las cantidades más altas.', table: 'Ver las cifras', isle: 'Puerto Rico', US: 'Estados Unidos', MS: 'Misisipi', PR: 'Puerto Rico', before: 'antes', aft: 'después', debtT: 'Quién manda en el dinero', debtN: 'La Junta, la deuda, los recortes y la luz: qué pasó, quién cobró y quién pagó.', line: 'Cronología', mill: ' millones', kinds: {deuda: 'Deuda', junta: 'Junta', recorte: 'Recorte', luz: 'Luz', lucha: 'Lucha'}, survey: 'Encuesta 2020-2024', per: 'de cada municipio',
    G: {pobreza: 'Pobreza e ingreso', gente: 'Población', casa: 'Vivienda', dinero: 'Privilegios y luz'}, M: {poverty: 'Pobreza', childpov: 'Pobreza infantil', income: 'Ingreso del hogar', gini: 'Desigualdad', food: 'Asistencia nutricional', work: 'Participación laboral', unemp: 'Desempleo', pop: 'Cambio en la población', age: 'Edad mediana', vacant: 'Viviendas vacías', season: 'Casas de temporada', rent: 'Renta mensual', burden: 'Renta que ahoga', tax: 'Contribuciones exentas', out: 'Horas sin luz'},
    gov: 'Gobernación', status: 'Estatus', mayors: 'Alcaldías', leg: 'Legislatura', power: 'Quién decide', find: 'Buscar municipio', island: 'Todo Puerto Rico', back: '← Todo Puerto Rico', govT: y => `Elección a la gobernación de ${y}`, votes: 'votos', noinfo: 'No hay información', noexist: 'No aparece como municipio aparte en los resultados de ese año.', closest: 'Más reñido', hist: 'Voto por partido desde 1952', histNote: '% de los votos por candidaturas', who: 'Quién ganó en cada municipio', wins: n => n === 1 ? '1 municipio' : `${n} municipios`, src: 'Fuentes', ballots: '% de las papeletas', ofReg: p => `${p} del electorado inscrito`, valid: 'Contando solo las papeletas con una opción marcada', turnout: p => `Votó el ${p} del electorado inscrito.`, noTurn: 'El electorado inscrito no aparece en la tabla usada.', asked: 'La pregunta', camp: 'Quién la convocó y quién la boicoteó', after: 'Qué hizo Washington', mayor: 'Alcaldía', mayorsT: 'Las 78 alcaldías', mayorsN: 'Color: partido de quien ocupa la alcaldía hoy. Intensidad: ventaja en 2024.', margin: m => `ganó por ${m} puntos en 2024`, since: 'desde', repl: 'Reemplazó a', closestM: 'Las alcaldías más reñidas de 2024', dists: 'Distritos', senate: 'Senado', house: 'Cámara', sdist: 'Distrito senatorial', hdist: 'Distrito representativo', seats: 'escaños', atl: 'Por acumulación', bydist: 'Por distrito', two: 'Cada distrito senatorial elige dos personas.', cand: 'Resultado de 2024', cmt: 'Comentario socialista · opinión', read: 'Para entender', zin: 'Acercar', zout: 'Alejar', fit: 'Ver todo', pick: 'Toca un municipio para ver sus resultados.', part1: 'Pregunta 1', part2: 'Pregunta 2', others: 'Otros', blank: 'En blanco', opened: 'Escoge un recuadro para ver quién lo nombra y qué puede bloquear.', asof: 'Al día', special: 'Incluye votos sin municipio (policías o ausentes) en el total.', now: 'hoy', multi: 'Un municipio puede estar en varios distritos.', about: 'Sobre esta página', aboutT: 'ATLAS - Borikén separa los datos de la opinión. Los resultados, escaños y cargos vienen de fuentes oficiales o reconocidas, con enlace. Los recuadros rojos son comentario socialista: opinión abierta, con sus fuentes. Lo que falta se muestra como «No hay información».', shapes: 'Mapa: US Census Bureau (2024). Relieve: Terrain Tiles (USGS, SRTM).', err: 'No se pudieron cargar los datos. Recarga la página.'},
  en: {news: 'News', work: 'Work', newsT: d => `News of ${d}`, newsH: 'Summaries of what the linked outlets reported. The dot on the map shows where it happens.', CAT: {labour: 'Work', land: 'Land and housing', colony: 'Colony and bases', services: 'Services', politics: 'Politics', other: 'Other'}, whole: 'Whole island', why: 'Why it matters', thread: 'Earlier', days: 'Earlier days', noNews: 'No news stored.', newsM: 'In the news', noneM: 'No story in the days loaded.', from: d => `story from ${d}`, allNews: '← All news', prevM: 'Previous month', nextM: 'Next month', wait: 'Looking…',
    dens: 'Wage earners in a union', densN: 'Labour Department survey. No information after 2014.',
    WT: {jobs: 'Jobs and pay', unions: 'Unions and votes', fights: 'Strikes and struggles', rights: 'Your rights'}, WM: {pay: 'Average weekly pay', grow: 'Change in jobs, 2014 to 2025', pub: 'Government jobs'}, jobsT: (n, p) => `${n} jobs, $${p} a week`, jobsN: n => `${n} jobs`, q1: (n, p) => `First quarter of 2026: ${n} jobs, $${p} a week.`, sect: 'Where the jobs are', SE: {gob: 'Government', make: 'Manufacturing', trade: 'Trade and transport', fin: 'Finance and real estate', prof: 'Business services', care: 'Private health and education', food: 'Hotels, food and leisure', other: 'Other services', nat: 'Farming and mining', build: 'Construction', info: 'Information'}, hid: a => `The bureau withholds the figure for: ${a}.`, y25: '2025 average', unionsL: 'The main unions', votesL: 'Votes to have a union', forA: (a, b) => `${a} for, ${b} against`, memb: (n, y) => `${n} (${y})`, SEC: {pub: 'Public sector', priv: 'Private sector', both: 'Public and private'}, RES: {won: 'Union won', lost: 'Union lost', unk: 'Result unclear'}, moreV: n => `Show ${n} more`, uvN: n => n === 1 ? '1 vote' : `${n} votes`, wonN: n => `the union won ${n}`, decert: 'vote to remove the union', nlrb: 'National Labor Relations Board (NLRB), results for Puerto Rico', uvT: (n, w) => `Since 2004 there have been ${n} votes in private companies. The union won ${w}.`, uvH: 'Each row: votes for the union and votes against. Private companies only: government workers vote under another law, with no public list.', ERA: ['All', '1895–1930', '1931–1969', '1970–1999', '2000–2019', '2020–now'], OUT: {won: 'Won', part: 'Partly won', lost: 'Lost', open: 'Open', unk: 'Outcome not documented'}, fightsT: n => `${n} strikes and struggles`, noPlace: 'Across the island or with no documented place', help: 'Where to complain',
    land: 'Land and bases', mil: 'Military', soil: 'Land', topic: 'Topic', loading: 'Loading…', TP: {bases: 'Bases, now and before', vieques: 'Vieques and Culebra', toxic: 'Contamination', wars: 'Wars and recruitment', farms: 'Owners and farms', coast: 'Coast and land struggles', protected: 'Protected land'},
    basesT: (n, y) => `${n} ${n === 1 ? 'site' : 'sites'} in use in ${y}`, inuse: 'In use', shut: 'Closed', now: 'today', used: 'In use', milland: 'Military land', refuge: 'Federal refuge', toxT: (a, b) => `${a} polluted places still on the federal list, ${b} taken off`, listed: 'Still listed', deleted: 'Taken off', navy: 'Polluted by the Navy', listS: d => `Listed since ${d}`, listE: d => `until ${d}`, vetT: p => `${p}% of adults are veterans`, ofAdults: 'veterans per 100 adults',
    farmT: n => `${n} farms`, farmS: (p, n) => `${p}% of the island is farmland (${n} cuerdas)`, hidden: 'Withheld by the census', farmland: 'Farmland', farmsN: n => n === 1 ? '1 farm' : `${n} farms`, protT: p => `${p}% of the land is protected`, prot: 'Protected land', karst: 'Karst zone', area: 'Protected area', noK: p => `without the karst zone, ${p}%`, coastT: 'Struggles over the coast and the land', st: {open: 'Open', won: 'Won', lost: 'Lost'}, asOfS: d => `According to a source from ${d}`, vets: 'Veterans', here: 'In this municipality', none: 'None documented', biggest: 'The largest areas', since1: y => `since ${y}`, onMap: 'On the map', backAll: '← Back to the list',
    econ: 'Economy', debt: 'Board and debt', measure: 'What the map shows', high: 'Highest', low: 'Lowest', gain: 'Gained most', loss: 'Lost most', compare: 'Comparison', all: 'All measures', popH: 'Population since 1920', people: 'inhabitants', since2: y => `since ${y}`, distr: 'LUMA district', hoursY: 'Hours without power per customer, whole island', hours: 'hours', fy: y => `fiscal year ${y}`, times: n => `${n} interruptions per customer`, distNote: d => `Figure for the whole district of ${d}, not only this municipality.`, noTax: 'The report names only the ten municipalities with the highest amounts.', table: 'Show the figures', isle: 'Puerto Rico', US: 'United States', MS: 'Mississippi', PR: 'Puerto Rico', before: 'before', aft: 'after', debtT: 'Who runs the money', debtN: 'The board, the debt, the cuts and the power grid: what happened, who was paid and who paid.', line: 'Timeline', mill: ' million', kinds: {deuda: 'Debt', junta: 'Board', recorte: 'Cut', luz: 'Power', lucha: 'Struggle'}, survey: 'Survey 2020-2024', per: 'of each municipality',
    G: {pobreza: 'Poverty and income', gente: 'Population', casa: 'Housing', dinero: 'Privileges and power'}, M: {poverty: 'Poverty', childpov: 'Child poverty', income: 'Household income', gini: 'Inequality', food: 'Food assistance', work: 'Labour participation', unemp: 'Unemployment', pop: 'Change in population', age: 'Median age', vacant: 'Vacant homes', season: 'Seasonal homes', rent: 'Monthly rent', burden: 'Rent burden', tax: 'Exempted taxes', out: 'Hours without power'},
    gov: 'Governor', status: 'Status', mayors: 'Mayors', leg: 'Legislature', power: 'Who decides', find: 'Find a municipality', island: 'All of Puerto Rico', back: '← All of Puerto Rico', govT: y => `${y} election for governor`, votes: 'votes', noinfo: 'No information', noexist: 'Not listed as a separate municipality in that year’s results.', closest: 'Closest', hist: 'Vote by party since 1952', histNote: '% of votes for candidates', who: 'Who won in each municipality', wins: n => n === 1 ? '1 municipality' : `${n} municipalities`, src: 'Sources', ballots: '% of ballots cast', ofReg: p => `${p} of registered voters`, valid: 'Counting only ballots with an option marked', turnout: p => `${p} of registered voters took part.`, noTurn: 'The table used here does not give the number of registered voters.', asked: 'The question', camp: 'Who called it and who boycotted it', after: 'What Washington did', mayor: 'Mayor', mayorsT: 'The 78 mayors', mayorsN: 'Colour: party of whoever is mayor today. Strength: margin in 2024.', margin: m => `won by ${m} points in 2024`, since: 'since', repl: 'Replaced', closestM: 'The closest mayoral races of 2024', dists: 'Districts', senate: 'Senate', house: 'House', sdist: 'Senate district', hdist: 'House district', seats: 'seats', atl: 'At large', bydist: 'By district', two: 'Each Senate district elects two people.', cand: '2024 result', cmt: 'Socialist commentary · opinion', read: 'Background', zin: 'Zoom in', zout: 'Zoom out', fit: 'Show all', pick: 'Tap a municipality to see its results.', part1: 'Question 1', part2: 'Question 2', others: 'Others', blank: 'Blank', opened: 'Pick a box to see who appoints it and what it can block.', asof: 'As of', special: 'The total includes votes with no municipality (police or absentee).', now: 'today', multi: 'A municipality can lie in several districts.', about: 'About this page', aboutT: 'ATLAS - Borikén keeps data and opinion apart. Results, seats and offices come from official or recognised sources, with links. The red boxes are socialist commentary: open opinion, with its sources. Whatever is missing is shown as “No information”.', shapes: 'Map: US Census Bureau (2024). Relief: Terrain Tiles (USGS, SRTM).', err: 'The data could not be loaded. Reload the page.'},
};
const t = k => T[S.lang][k];
const L = o => typeof o === 'string' ? o : o?.[S.lang] ?? o?.es ?? '';
const PARTY = {PPD: ['#e8474f', 'Partido Popular Democrático'], PNP: ['#4f86ff', 'Partido Nuevo Progresista'], PIP: ['#35b56a', 'Partido Independentista Puertorriqueño'], MVC: ['#f0a92e', 'Movimiento Victoria Ciudadana'], PD: ['#37c3cf', 'Proyecto Dignidad'],
  PER: ['#7fa6ff', 'Partido Estadista Republicano'], PS: ['#c25b9e', 'Partido Socialista'], PSP: ['#ff8a5c', 'Partido Socialista Puertorriqueño'], PAC: ['#b9a7e8', 'Partido Acción Cristiana'], PP: ['#f7d154', 'Partido del Pueblo'], PAS: ['#9a9a9a', 'Partido Auténtico Soberanista'], PUP: ['#8bd0a3', 'Partido Unión Puertorriqueña'],
  PRP: ['#e39ad0', 'Partido Renovación Puertorriqueña'], PPR: ['#c98a4a', 'Partido Puertorriqueños por Puerto Rico'], MUS: ['#6fd3b0', 'Movimiento Unión Soberanista'], PPT: ['#d56ce0', 'Partido del Pueblo Trabajador'], IND: ['#cfc4bb', ''], IND1: ['#cfc4bb', ''], IND2: ['#d98cff', ''], OTR: ['#8d8078', '']};
const OPT = {est: ['#4f86ff', 'Estadidad', 'Statehood'], ela: ['#e8474f', 'Estado Libre Asociado', 'Commonwealth (current status)'], ind: ['#35b56a', 'Independencia', 'Independence'], la: ['#f0a92e', 'Libre asociación', 'Free association'], lai: ['#8fbf4d', 'Libre asociación o independencia', 'Free association or independence'], sob: ['#f0a92e', 'ELA soberano', 'Sovereign commonwealth'],
  nin: ['#d9cdc4', 'Ninguna de las anteriores', 'None of the above'], bl: ['#9c8f87', 'En blanco', 'Blank'], nul: ['#6b5f59', 'Nulas', 'Void'], si: ['#4f86ff', 'Sí', 'Yes'], no: ['#f0a92e', 'No', 'No']};
const pcol = p => (PARTY[p] || PARTY.IND)[0];
const dark = c => { const n = parseInt(c.slice(1), 16); return (n >> 16) * .3 + (n >> 8 & 255) * .59 + (n & 255) * .11 > 125; };
const pname = p => /^IND/.test(p) ? (S.lang === 'es' ? 'Independiente' : 'Independent') : p === 'OTR' ? t('others') : p;
const tag = p => `<span class="pt" style="--c:${pcol(p)};--t:${dark(pcol(p)) ? '#120b0b' : '#fff'}">${esc(/^IND/.test(p) ? 'IND' : p)}</span>`;
const oname = o => OPT[o][S.lang === 'es' ? 1 : 2];
const num = n => n.toLocaleString(S.lang === 'es' ? 'es-PR' : 'en-US');
const pct = (a, b, d = 1) => b ? (100 * a / b).toFixed(d) + '%' : '–';
const day = d => { const [y, m, x] = d.split('-').map(Number); return new Intl.DateTimeFormat(S.lang, {year: 'numeric', ...(m && {month: 'long'}), ...(x && {day: 'numeric'}), timeZone: 'UTC'}).format(new Date(Date.UTC(y, (m || 1) - 1, x || 1))); };
const shortDay = d => new Intl.DateTimeFormat(S.lang, {day: 'numeric', month: 'short', timeZone: 'UTC'}).format(new Date(d + 'T00:00Z'));
const sum = a => a.reduce((x, y) => x + y, 0);
const top = v => v.indexOf(Math.max(...v));

let D = {};                       // map, votes, offices, texts
const mapEl = $('mapbox'), cv = $('map'), ov = $('over');

/* ---------- map: painted once per view into `base`; moving only slides that picture, a sharp repaint follows when the hand stops ---------- */
const M = {x: 0, y: 0, k: 1, w: 0, h: 0, dpr: 1, base: document.createElement('canvas'), bv: null, fill: {}, dirty: true, raf: 0, late: 0, hover: null, stats: {full: 0, slide: 0, ms: 0}};
const PAD = .3;
function path(rings) {
  const p = new Path2D();
  for (const r of rings) {
    let x = 0, y = 0;
    for (let i = 0; i < r.length; i += 2) { x += r[i]; y += r[i + 1]; i ? p.lineTo(x, y) : p.moveTo(x, y); }
    p.closePath();
  }
  return p;
}
function thin(rings, d) {                  // the same outline without points closer than d: for the zoomed-out view
  return rings.map(r => {
    const out = [r[0], r[1]]; let x = r[0], y = r[1], X = x, Y = y;
    for (let i = 2; i < r.length; i += 2) { x += r[i]; y += r[i + 1]; if (Math.hypot(x - X, y - Y) >= d) { out.push(x - X, y - Y); X = x; Y = y; } }
    return out;
  }).filter(r => r.length > 6);
}
function box(rings) {
  let b = [1e9, 1e9, -1e9, -1e9];
  for (const r of rings) { let x = 0, y = 0; for (let i = 0; i < r.length; i += 2) { x += r[i]; y += r[i + 1]; b = [Math.min(b[0], x), Math.min(b[1], y), Math.max(b[2], x), Math.max(b[3], y)]; } }
  return b;
}
function prep(m) {
  M.land = new Path2D(); M.lland = new Path2D();
  for (const g of ['mun', 'senate', 'house']) for (const a of Object.values(m[g])) { a.p = path(a.r); a.l = path(thin(a.r, 45)); a.b = box(a.r); if (g === 'mun') { M.land.addPath(a.p); M.lland.addPath(a.l); } }
  M.roads = m.roads.map(ls => { const p = new Path2D(); for (const r of ls) { let x = 0, y = 0; for (let i = 0; i < r.length; i += 2) { x += r[i]; y += r[i + 1]; i ? p.lineTo(x, y) : p.moveTo(x, y); } } return p; });
}
const areas = () => S.mode === 'leg' ? D.map[S.ch] : D.map.mun;
const selKey = () => S.mode === 'leg' ? S.dist : S.mun;
function size() {
  const r = mapEl.getBoundingClientRect();
  if (!r.width || !r.height) return;
  const first = !M.w, cx = (M.w / 2 - M.x) / M.k, cy = (M.h / 2 - M.y) / M.k, k0 = M.k / (M.fitk || M.k);
  M.w = r.width; M.h = r.height; M.dpr = Math.min(2, devicePixelRatio || 1);
  for (const c of [cv, ov]) { c.width = Math.round(M.w * M.dpr); c.height = Math.round(M.h * M.dpr); }
  M.base.width = Math.round(cv.width * (1 + 2 * PAD)); M.base.height = Math.round(cv.height * (1 + 2 * PAD));
  const f = fitView();
  M.fitk = f.k;
  if (first || Math.abs(k0 - 1) < .02) Object.assign(M, f); else { M.k = f.k * k0; M.x = M.w / 2 - cx * M.k; M.y = M.h / 2 - cy * M.k; }
  M.dirty = true; frame();
}
function fitView() {                      // the main island with Vieques and Culebra; Mona too where there is room
  const [W, H] = D.map.size, wide = M.w > 700, x0 = wide ? 0 : W * .245, x1 = W * .995, y0 = H * .02, y1 = H * .9;
  const k = Math.min((M.w - 16) / (x1 - x0), (M.h - 40) / (y1 - y0));
  return {k, x: M.w / 2 - k * (x0 + x1) / 2, y: M.h / 2 - k * (y0 + y1) / 2 - (wide ? 0 : 6)};
}
function paint() {
  const t0 = performance.now(), c = M.base.getContext('2d'), d = M.dpr, k = M.k * d, px = 1 / k, A = areas(), P = M.k * 45 < 1.3 ? 'l' : 'p', land = P === 'l' ? M.lland : M.land;
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, M.base.width, M.base.height);
  const ox = M.x * d + cv.width * PAD, oy = M.y * d + cv.height * PAD;
  c.setTransform(k, 0, 0, k, ox, oy); c.lineJoin = 'round';
  c.strokeStyle = 'rgba(255,190,175,.12)'; c.lineWidth = 9 * px * d; c.stroke(M.lland);
  c.fillStyle = '#55494380'; c.fill(land);
  for (const n in A) { const f = M.fill[n]; if (f) { c.fillStyle = f; c.fill(A[n][P]); } }
  for (const n in M.two) stripes(c, A[n], M.two[n], 9 * d * px);
  for (const [p, f] of M.over || []) { c.fillStyle = f; c.fill(p); }
  if (M.relief) c.drawImage(M.relief, 0, 0, D.map.size[0], D.map.size[1]);
  const z = M.k / M.fitk;
  if (z > 1.6) { c.strokeStyle = 'rgba(255,240,230,.45)'; c.lineWidth = 1.5 * d * px; c.stroke(M.roads[0]); }
  if (z > 3) { c.strokeStyle = 'rgba(255,240,230,.24)'; c.lineWidth = d * px; c.stroke(M.roads[1]); }
  if (S.mode === 'leg') { c.strokeStyle = 'rgba(10,5,5,.28)'; c.lineWidth = .7 * d * px; for (const n in D.map.mun) c.stroke(D.map.mun[n][P]); }
  c.strokeStyle = 'rgba(10,5,5,.8)'; c.lineWidth = 1.1 * d * px; for (const n in A) c.stroke(A[n][P]);
  /* names: only where they fit inside the shape; fainter under the dots of the tab "Tierra y bases" */
  c.setTransform(1, 0, 0, 1, ox, oy); c.textAlign = 'center'; c.textBaseline = 'middle';
  const fs = 12.5 * d; c.font = `500 ${fs}px "IBM Plex Sans",sans-serif`; c.lineWidth = 3 * d; c.strokeStyle = 'rgba(10,5,5,.75)'; c.fillStyle = '#fff';
  const used = []; c.globalAlpha = M.pts?.length ? .55 : 1;
  for (const n in A) {
    const a = A[n], w = c.measureText(n).width, bw = (a.b[2] - a.b[0]) * k, bh = (a.b[3] - a.b[1]) * k, isle = n === 'Vieques' || n === 'Culebra';
    if (!isle && (w > bw * .92 || fs > bh * .6)) continue;
    const x = a.c[0] * k, y = a.c[1] * k + (isle ? bh * .5 + fs * .5 : 0), r = [x - w / 2, y - fs * .6, x + w / 2, y + fs * .6];
    if (used.some(u => r[0] < u[2] && r[2] > u[0] && r[1] < u[3] && r[3] > u[1])) continue;
    used.push(r); c.strokeText(n, x, y); c.fillText(n, x, y);
  }
  c.globalAlpha = 1;
  if (z > .9 && M.w > 700) { c.fillStyle = 'rgba(241,233,225,.6)'; for (const [n, x, y] of [['Mona', .037, .74], ['Desecheo', .178, .3]]) c.fillText(n, D.map.size[0] * x * k, D.map.size[1] * y * k); }
  M.bv = {x: M.x, y: M.y, k: M.k}; M.dirty = false; M.stats.full++; M.stats.ms = performance.now() - t0;
}
function stripes(c, a, col, w) {            // a Senate district whose two seats went to different parties
  c.save(); c.clip(a.p); c.fillStyle = col; c.beginPath();
  const [x0, y0, x1, y1] = a.b, h = y1 - y0;
  for (let x = x0 - h; x < x1; x += 2 * w) { c.moveTo(x, y1); c.lineTo(x + w, y1); c.lineTo(x + w + h, y0); c.lineTo(x + h, y0); c.closePath(); }
  c.fill(); c.restore();
}
function frame() { if (!M.raf) M.raf = requestAnimationFrame(draw); }
function draw() {
  M.raf = 0;
  if (!M.w || !D.map) return;
  if (M.dirty) paint();
  const c = cv.getContext('2d'), v = M.bv, s = M.k / v.k, d = M.dpr;
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cv.width, cv.height);
  c.setTransform(s, 0, 0, s, (M.x - v.x * s) * d - cv.width * PAD * s, (M.y - v.y * s) * d - cv.height * PAD * s);
  c.drawImage(M.base, 0, 0); M.stats.slide++;
  const o = ov.getContext('2d'), A = areas(), k = M.k * d;
  o.setTransform(1, 0, 0, 1, 0, 0); o.clearRect(0, 0, ov.width, ov.height);
  o.setTransform(k, 0, 0, k, M.x * d, M.y * d); o.lineJoin = 'round';
  for (const [n, w, col] of [[M.hover, 1.6, 'rgba(255,255,255,.75)'], [selKey(), 3, '#fff']]) if (n && A[n]) { o.strokeStyle = col; o.lineWidth = w * d / k; o.stroke(A[n].p); }
  dots(o);
  clearTimeout(M.late);
  if (s !== 1 || v.x !== M.x || v.y !== M.y) M.late = setTimeout(() => { M.dirty = true; frame(); }, 110);
}
/* dots keep their size on screen; the names of bases and struggles stand beside them where they fit */
function spots() {                        // where each dot stands on screen; dots that would cover each other move apart
  const a = (M.pts || []).map(p => [M.x + p.p[0] * M.k, M.y + p.p[1] * M.k, p]), D_ = M.w > 700 ? 17 : 14;
  for (let n = 0; n < 4; n++) for (let i = 0; i < a.length; i++) for (let j = 0; j < i; j++) {
    const dx = a[i][0] - a[j][0] || .1, dy = a[i][1] - a[j][1], q = Math.hypot(dx, dy); if (q >= D_) continue;
    const f = (D_ - q) / q / 2; a[i][0] += dx * f; a[i][1] += dy * f; a[j][0] -= dx * f; a[j][1] -= dy * f;
  }
  return a;
}
function dots(o) {
  if (!M.pts?.length) return;
  const d = M.dpr, R = M.w > 700 ? 7 : 6, sel = '•' + S.pt, used = [], L_ = spots().filter(([x, y]) => x > -20 && y > -20 && x < M.w + 20 && y < M.h + 20);
  L_.sort((a, b) => ('•' + a[2].id === sel) - ('•' + b[2].id === sel));
  o.setTransform(d, 0, 0, d, 0, 0);
  for (const [x, y, p] of L_) {
    const on = '•' + p.id === sel, r = R + (on || M.hover === '•' + p.id ? 3 : 0);
    o.beginPath(); o.arc(x, y, r, 0, 7); o.fillStyle = p.hollow ? 'rgba(12,7,7,.85)' : p.c; o.fill();
    o.lineWidth = p.ring || on ? 2.5 : p.hollow ? 2.5 : 1.5; o.strokeStyle = p.ring || on ? '#fff' : p.hollow ? p.c : 'rgba(10,5,5,.9)'; o.stroke();
    used.push([x - r, y - r, x + r, y + r]);
  }
  if (!M.label || M.w <= 700 && M.k < M.fitk * 2) return;
  o.font = '600 13px "IBM Plex Sans",sans-serif'; o.textBaseline = 'middle'; o.textAlign = 'left'; o.lineWidth = 4; o.strokeStyle = 'rgba(10,5,5,.9)'; o.lineJoin = 'round'; o.fillStyle = '#fff';
  for (const [x, y, p] of L_) {
    const n = L(p.n), w = p.w ??= o.measureText(n).width;
    for (const X of [x + 12, x - w - 12]) { const b = [X, y - 8, X + w, y + 8]; if (X < 4 || X + w > M.w - 4 || used.some(u => b[0] < u[2] && b[2] > u[0] && b[1] < u[3] && b[3] > u[1])) continue; used.push(b); o.strokeText(n, X, y); o.fillText(n, X, y); break; }
  }
}
function dotAt(x, y, reach) { let b = null, m = reach; for (const [X, Y, p] of spots()) { const q = Math.hypot(X - x, Y - y); if (q < m) { m = q; b = '•' + p.id; } } return b; }
const under = (p, mouse) => dotAt(...p, mouse ? 11 : 20) || at(...p, mouse ? 6 : 16);
function clamp() {
  const [W, H] = D.map.size;
  M.k = Math.min(M.fitk * 14, Math.max(M.fitk * .8, M.k));
  M.x = Math.min(M.w * .7, Math.max(M.w * .3 - W * M.k, M.x)); M.y = Math.min(M.h * .7, Math.max(M.h * .3 - H * M.k, M.y));
}
function zoomAt(f, x = M.w / 2, y = M.h / 2) { const k = M.k; M.k *= f; M.k = Math.min(M.fitk * 14, Math.max(M.fitk * .8, M.k)); f = M.k / k; M.x = x - (x - M.x) * f; M.y = y - (y - M.y) * f; clamp(); frame(); }
function glide(to) {
  const from = {x: M.x, y: M.y, k: M.k}, t0 = performance.now(), T = matchMedia('(prefers-reduced-motion:reduce)').matches ? 1 : 420, id = M.gl = {};
  const cx = v => (M.w / 2 - v.x) / v.k, cy = v => (M.h / 2 - v.y) / v.k;
  requestAnimationFrame(function go(now) {
    if (M.gl !== id) return;
    const u = Math.max(0, Math.min(1, (now - t0) / T)), e = 1 - (1 - u) ** 3;
    M.k = from.k * (to.k / from.k) ** e; M.x = M.w / 2 - (cx(from) + (cx(to) - cx(from)) * e) * M.k; M.y = M.h / 2 - (cy(from) + (cy(to) - cy(from)) * e) * M.k;
    if (u === 1) { Object.assign(M, to); M.gl = null; }
    M.raf || draw();
    if (u < 1) requestAnimationFrame(go);
  });
}
function show(n) { const a = areas()[n]; if (!a) return; const k = Math.min(M.fitk * 5, .5 * Math.min(M.w / (a.b[2] - a.b[0]), M.h / (a.b[3] - a.b[1]))), kk = Math.max(M.fitk, k); glide({k: kk, x: M.w / 2 - kk * (a.b[0] + a.b[2]) / 2, y: M.h / 2 - kk * (a.b[1] + a.b[3]) / 2}); }
const hit = document.createElement('canvas').getContext('2d');
function at(x, y, reach) {
  const X = (x - M.x) / M.k, Y = (y - M.y) / M.k, A = areas();
  const inside = (a, X, Y) => X >= a.b[0] && X <= a.b[2] && Y >= a.b[1] && Y <= a.b[3] && hit.isPointInPath(a.p, X, Y);
  for (const n in A) if (inside(A[n], X, Y)) return n;
  for (let r = 4; r <= reach; r += 4) for (let i = 0; i < 12; i++) { const u = X + Math.cos(i / 6 * Math.PI) * r / M.k, v = Y + Math.sin(i / 6 * Math.PI) * r / M.k; for (const n in A) if (inside(A[n], u, v)) return n; }
  return null;
}
const P = new Map(); let moved = 0, pinch = 0;
const pos = e => { const r = mapEl.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
mapEl.addEventListener('pointerdown', e => { if (e.target.closest('.zoom') || !D.map) return; mapEl.setPointerCapture(e.pointerId); P.set(e.pointerId, pos(e)); if (P.size === 1) moved = 0; pinch = 0; M.gl = null; });
mapEl.addEventListener('pointermove', e => {
  if (!D.map) return;
  const p = pos(e), q = P.get(e.pointerId);
  if (!q) { if (e.pointerType === 'mouse') hover(e.target.closest('.zoom') ? null : under(p, true), p); return; }
  if (P.size === 1) { const dx = p[0] - q[0], dy = p[1] - q[1]; moved += Math.abs(dx) + Math.abs(dy); if (moved > 6) { M.x += dx; M.y += dy; clamp(); hover(null); frame(); } P.set(e.pointerId, p); return; }
  P.set(e.pointerId, p); moved = 99;
  const [a, b] = [...P.values()], dist = Math.hypot(a[0] - b[0], a[1] - b[1]), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
  if (pinch) { M.x += mx - pinch[1]; M.y += my - pinch[2]; zoomAt(dist / pinch[0], mx, my); }
  pinch = [dist, mx, my];
});
const lift = e => { if (!P.has(e.pointerId)) return; const p = pos(e); P.delete(e.pointerId); pinch = 0; if (e.type === 'pointerup' && !P.size && moved <= 6) pick(under(p, e.pointerType === 'mouse')); };
mapEl.addEventListener('pointerup', lift); mapEl.addEventListener('pointercancel', lift);
mapEl.addEventListener('pointerleave', () => hover(null));
mapEl.addEventListener('wheel', e => { e.preventDefault(); if (!D.map) return; M.gl = null; const p = pos(e); zoomAt(Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .0016)), ...p); }, {passive: false});
mapEl.addEventListener('dblclick', e => { if (!e.target.closest('.zoom')) zoomAt(1.8, ...pos(e)); });
$('zin').onclick = () => zoomAt(1.7); $('zout').onclick = () => zoomAt(1 / 1.7); $('zfit').onclick = () => glide(home());
function hover(n, p) {
  if (n !== M.hover) { M.hover = n; frame(); if (n) $('tip').innerHTML = tip(n); $('tip').hidden = !n; }
  if (n && p) { const w = $('tip').offsetWidth, h = $('tip').offsetHeight; $('tip').style.transform = `translate(${Math.min(M.w - w - 8, p[0] + 14)}px,${p[1] + h + 24 > M.h ? p[1] - h - 12 : p[1] + 16}px)`; }
}

/* ---------- what each mode shows ---------- */
const G = () => D.votes.governor.find(g => g.y === S.y), V = () => D.votes.status.find(v => v.id === S.st), Q = () => { const v = V(); return v.q[Math.min(S.q, v.q.length - 1)]; };
const shade = (c, u) => { const n = parseInt(c.slice(1), 16), b = [70, 58, 54], a = .3 + .7 * Math.max(0, Math.min(1, u)); return `rgb(${[n >> 16, n >> 8 & 255, n & 255].map((x, i) => Math.round(b[i] + (x - b[i]) * a))})`; };
const mayor = m => { const c = D.offices.mayors.races[m], n = D.offices.mayors.now[m]; return {name: n?.in || c[0].n, party: n?.party || c[0].party, now: n, c, tot: sum(c.map(x => x.votes)), m: 100 * (c[0].votes - (c[1]?.votes || 0)) / sum(c.map(x => x.votes))}; };
const races = ch => Object.entries(D.offices[ch].races);
const seatOf = (ch, i) => { const [place, c] = races(ch)[i - 1], n = D.offices[ch].now[place] || {}; return {place, c, who: c.slice(0, ch === 'senate' ? 2 : 1).map(x => ({n: n[x.n]?.in ?? x.n, party: n[x.n]?.party ?? x.party, was: n[x.n] ? x.n : null, ch: n[x.n]}))}; };
function colours() {
  const f = {}, K = {}; M.two = {};
  const put = (n, v, cols, ids) => { const i = top(v), s = v[i] / sum(v); if (!sum(v)) return; f[n] = shade(cols[i], (s - .28) / .42); K[ids[i]] = (K[ids[i]] || 0) + 1; };
  if (S.mode === 'gov') { const g = G(); for (const m in g.mun) put(m, g.mun[m], g.who.map(w => pcol(w[0])), g.who.map(w => w[0])); }
  if (S.mode === 'status') { const q = Q(); for (const m in q.mun) put(m, q.mun[m], q.opts.map(o => OPT[o][0]), q.opts); }
  if (S.mode === 'mayors') for (const m in D.map.mun) { const a = mayor(m); f[m] = shade(pcol(a.party), a.m / 40 + .25); K[a.party] = (K[a.party] || 0) + 1; }
  if (S.mode === 'leg') for (const i in D.map[S.ch]) { const s = seatOf(S.ch, +i); f[i] = shade(pcol(s.who[0].party), .75); if (s.who[1] && s.who[1].party !== s.who[0].party) M.two[i] = shade(pcol(s.who[1].party), .75); for (const w of s.who) K[w.party] = (K[w.party] || 0) + 1; }
  if (S.mode === 'econ') for (const m in D.map.mun) { const v = val(m); if (v != null) { const i = binOf(S.m, v); f[m] = hue(S.m)[i]; K[i] = (K[i] || 0) + 1; } }
  M.pts = M.over = null;
  if (S.mode === 'land') landMap(f); else if (S.mode === 'news') newsMap(f); else if (S.mode === 'work') workMap(f);
  M.fill = f; M.count = K; M.dirty = true;
  if (['land', 'news', 'work'].includes(S.mode)) return;
  if (S.mode === 'econ') {
    const b = breaks(S.m), pre = MONEY[S.m] || S.m === 'tax' ? '$' : '', suf = S.m === 'tax' ? ' M' : pre || ['out', 'gini', 'age'].includes(S.m) ? '' : '%', N = v => num(v).replace('-', '−'), to = S.m === 'pop' ? (S.lang === 'es' ? ' a ' : ' to ') : '–';
    const lab = i => !i ? `< ${pre}${N(b[0])}${suf}` : i === 4 ? `≥ ${pre}${N(b[3])}${suf}` : `${pre}${N(b[i - 1])}${to}${N(b[i])}${suf}`;
    $('legend').innerHTML = `<b>${t('M')[S.m]}, ${whenOf(S.m)}</b>` + hue(S.m).map((c, i) => `<span><span class="sw" style="--c:${c}"></span>${lab(i)}</span>`).join('') + (Object.keys(f).length < 78 ? `<span><span class="sw" style="--c:#3b302c"></span>${t('noinfo')}</span>` : '');
    return;
  }
  const st = S.mode === 'status';
  $('legend').innerHTML = Object.entries(K).sort((a, b) => b[1] - a[1]).map(([p, n]) => `<span><span class="sw" style="--c:${st ? OPT[p][0] : pcol(p)}"></span>${esc(st ? oname(p) : pname(p))} <b>${n}</b></span>`).join('') + (Object.keys(f).length < Object.keys(areas()).length ? `<span><span class="sw" style="--c:#554943"></span>${t('noinfo')}</span>` : '');
}
function tip(n) {
  if (S.mode === 'land') return landTip(n);
  if (S.mode === 'news') return newsTip(n);
  if (S.mode === 'work') return workTip(n);
  if (S.mode === 'econ') return `<b>${esc(n)}</b>${fmt(S.m, val(n))}${S.m === 'out' ? `<br>${t('distr')}: ${esc(distOf(n))}` : ''}`;
  if (S.mode === 'mayors') { const a = mayor(n); return `<b>${esc(n)}</b>${esc(a.name)} (${esc(a.party)})`; }
  if (S.mode === 'leg') return `<b>${t(S.ch === 'senate' ? 'sdist' : 'hdist')} ${n}</b>${seatOf(S.ch, +n).who.map(w => `${esc(w.n)} (${esc(w.party)})`).join('<br>')}`;
  const [v, name] = S.mode === 'gov' ? [G().mun[n], i => { const w = G().who[i]; return w[1] || t('others'); }] : [Q().mun[n], i => oname(Q().opts[i])];
  if (!v) return `<b>${esc(n)}</b>${t('noinfo')}`;
  return `<b>${esc(n)}</b>` + v.map((x, i) => [x, i]).sort((a, b) => b[0] - a[0]).slice(0, 3).map(([x, i]) => `${esc(name(i))} ${pct(x, sum(v))}`).join('<br>');
}
const bar = (label, val, p, c, small = '') => `<div class="bar"><span>${label}</span><span class="v">${val}</span><i style="--w:${p};--c:${c}"></i>${small ? `<small>${small}</small>` : ''}</div>`;
const srcs = a => a?.length ? `<p class="src">${t('src')}: ${a.filter((s, i) => a.findIndex(x => x.url === s.url) === i).map(s => `<a href="${href(s.url)}">${esc(L(s.name))}</a>`).join(' · ')}</p>` : '';
const CEE = {es: 'Comisión Estatal de Elecciones', en: 'State Elections Commission'}, EPR = {es: 'Elecciones en Puerto Rico (datos de la Comisión Estatal de Elecciones)', en: 'Elections in Puerto Rico (figures from the State Elections Commission)'};
const voteSrc = u => srcs([{url: u, name: u.includes('ceepur') ? CEE : EPR}]);
const read = k => { const a = D.texts.explain[k] || []; return a.length ? `<h3>${t('read')}</h3>` + a.map(x => `<details><summary>${esc(L(x.q))}</summary><p>${esc(L(x.a))}</p>${srcs(x.src)}</details>`).join('') : ''; };
function cmt(k) {                         // opinion: hidden when a [n] marker has no source
  const c = typeof k === 'string' ? D.texts.commentary[k] : k, s = c && L(c.text);
  if (!s || !c.sources?.length || [...s.matchAll(/\[(\d+)\]/g)].some(m => !c.sources[m[1] - 1]) || c.sources.some(x => !/^https?:/.test(x.url))) return '';
  return `<aside class="cmt"><span class="ck">★ ${t('cmt')}</span>${esc(s).split(/\n\n+/).map(p => `<p>${p.replace(/\[(\d+)\]/g, (_, n) => `<sup><a href="${href(c.sources[n - 1].url)}">[${n}]</a></sup>`)}</p>`).join('')}<ol>${c.sources.map(x => `<li><a href="${href(x.url)}">${esc(L(x.name))}</a></li>`).join('')}</ol></aside>`;
}
const about = () => `<h3>${t('about')}</h3><p class="dim">${t('aboutT')}</p><p class="dim">${t('shapes')}</p>`;
const back = () => `<button class="back" data-do="back">${t('back')}</button>`;

function history(m) {                     // share of the four currents over the 19 votes for governor
  const cur = [['PPD', ['PPD']], ['PER · PNP', ['PER', 'PNP']], ['PIP', ['PIP']]], cols = [pcol('PPD'), pcol('PNP'), pcol('PIP')], W = 320, H = 150, X = y => 24 + (y - 1952) / 72 * (W - 32), Y = p => 8 + (1 - p / 100) * (H - 30);
  const pts = cur.map(([, ps]) => D.votes.governor.map(g => { const v = m ? g.mun[m] : g.total; return v ? [g.y, 100 * sum(g.who.map((w, i) => ps.includes(w[0]) ? v[i] : 0)) / sum(v)] : null; }).filter(Boolean));
  return `<h3>${t('hist')}</h3><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${t('hist')}">${[0, 25, 50, 75].map(p => `<path d="M24 ${Y(p)}H${W - 8}" stroke="rgba(255,235,225,.13)"/><text x="0" y="${Y(p) + 4}" style="font-size:10px">${p}</text>`).join('')}${[1952, 1968, 1984, 2000, 2024].map(y => `<text x="${X(y)}" y="${H - 6}" text-anchor="middle" style="font-size:10px">${y}</text>`).join('')}<path d="M${X(S.y)} 6V${Y(0)}" stroke="rgba(255,255,255,.45)" stroke-dasharray="2 3"/>${pts.map((p, i) => `<path d="M${p.map(([y, s]) => `${X(y).toFixed(1)} ${Y(s).toFixed(1)}`).join('L')}" fill="none" stroke="${cols[i]}" stroke-width="2"/>`).join('')}</svg><p class="dim">${cur.map(([n], i) => `<span class="sw" style="--c:${cols[i]}"></span>${n}&ensp;`).join('')}<br>${t('histNote')}</p>`;
}
function govBars(v) {
  const g = G(), tot = sum(v);
  return v.map((x, i) => [x, g.who[i]]).filter(a => a[0]).sort((a, b) => b[0] - a[0]).map(([x, w]) => bar(`${w[1] ? esc(w[1]) + ' ' : ''}${w[0] === 'OTR' ? t('others') : tag(w[0])}`, pct(x, tot), pct(x, tot), pcol(w[0]), `${num(x)} ${t('votes')}`)).join('');
}
function stBars(q, v, reg) {
  const tot = sum(v), ok = q.opts.map((o, i) => o !== 'bl' && o !== 'nul' ? i : -1).filter(i => i >= 0), val = sum(ok.map(i => v[i]));
  return `<p class="dim">${t('ballots')}</p>` + v.map((x, i) => [x, q.opts[i]]).sort((a, b) => b[0] - a[0]).map(([x, o]) => bar(esc(oname(o)), pct(x, tot), pct(x, tot), OPT[o][0], `${num(x)}${reg ? ' · ' + t('ofReg')(pct(x, reg[0])) : ''}`)).join('') + `<p class="dim">${t('valid')}: ${ok.map(i => `${esc(oname(q.opts[i]))} ${pct(v[i], val)}`).join(', ')}.</p>`;
}
const regOf = m => { const r = V().reg; return !r ? null : m ? r[m] : Object.values(r).reduce((a, b) => [a[0] + b[0], a[1] + b[1]], [0, 0]); };
const munRows = (list, f) => `<ul class="rows">${list.map(m => `<li><button data-mun="${esc(m)}"><span>${esc(m)}</span>${f(m)}</button></li>`).join('')}</ul>`;
const qswitch = () => V().q.length > 1 ? `<div class="seg">${V().q.map((_, i) => `<button data-q="${i}" aria-pressed="${i === S.q}">${t(i ? 'part2' : 'part1')}</button>`).join('')}</div>` : '';

const PANEL = {
  gov() {
    const g = G(), m = S.mun;
    if (m) return munCard(m, `<h3>${t('govT')(S.y)}</h3>` + (g.mun[m] ? govBars(g.mun[m]) : `<p>${t('noinfo')}. ${t('noexist')}</p>`) + history(m)) + voteSrc(g.src);
    const near = Object.keys(g.mun).map(n => { const v = [...g.mun[n]].sort((a, b) => b - a); return [n, 100 * (v[0] - v[1]) / sum(v), top(g.mun[n])]; }).sort((a, b) => a[1] - b[1]).slice(0, 5);
    return `<h2>${t('govT')(S.y)}</h2><p class="dim">${t('pick')}</p>${govBars(g.total)}${g.special ? `<p class="dim">${t('special')}</p>` : ''}${note('gov', String(S.y))}${cmt('gov')}${history()}<h3>${t('closest')}</h3>${munRows(near.map(x => x[0]), n => { const x = near.find(a => a[0] === n); return `<span class="v">${tag(g.who[x[2]][0])} +${x[1].toFixed(1)}</span>`; })}${read('gov')}${voteSrc(g.src)}${about()}`;
  },
  status() {
    const v = V(), q = Q(), m = S.mun, r = regOf(m), turn = r ? `<p>${t('turnout')(pct(r[1], r[0]))}</p>` : `<p class="dim">${t('noTurn')}</p>`;
    if (m) return munCard(m, `<h3>${day(v.date)}</h3>${qswitch()}` + (q.mun[m] ? stBars(q, q.mun[m], r) + turn : `<p>${t('noinfo')}. ${t('noexist')}</p>`)) + voteSrc(v.src);
    const x = D.texts.status[v.id] || {};
    return `<h2>${esc(L(x.title) || day(v.date))}</h2><p class="dim">${day(v.date)}</p>${qswitch()}${x.ask ? `<p>${esc(L(x.ask[Math.min(S.q, x.ask.length - 1)]))}</p>` : ''}${stBars(q, q.total, r)}${turn}${v.q.some(q => q.special) ? `<p class="dim">${t('special')}</p>` : ''}${['camp', 'after'].map(k => `<h3>${t(k)}</h3><p>${esc(L(x[k]) || t('noinfo'))}</p>`).join('')}${srcs(x.src)}${cmt('status')}${read('status')}${voteSrc(v.src)}${about()}`;
  },
  mayors() {
    if (S.mun) return munCard(S.mun, '', true);
    const all = Object.keys(D.map.mun), K = {}; for (const m of all) { const p = mayor(m).party; K[p] = (K[p] || 0) + 1; }
    return `<h2>${t('mayorsT')}</h2><p class="dim">${t('mayorsN')} ${t('asof')} ${day(D.offices.asOf)}.</p>${Object.entries(K).sort((a, b) => b[1] - a[1]).map(([p, n]) => bar(`${tag(p)} ${esc(PARTY[p]?.[1] || '')}`, n, pct(n, 78), pcol(p))).join('')}${cmt('mayors')}<h3>${t('closestM')}</h3>${munRows([...all].sort((a, b) => mayor(a).m - mayor(b).m).slice(0, 8), n => `<span class="v">${tag(mayor(n).c[0].party)} +${mayor(n).m.toFixed(1)}</span>`)}${read('mayors')}<h3>${t('mayorsT')}</h3>${munRows(all, n => `<span class="v">${tag(mayor(n).party)}</span><small>${esc(mayor(n).name)}</small>`)}${srcs([{url: D.offices.mayors.src, name: CEE}, ...Object.values(D.offices.mayors.now).map(x => x.src)])}`;
  },
  leg() {
    const seg = `<div class="seg">${['senate', 'house'].map(c => `<button data-ch="${c}" aria-pressed="${S.ch === c}">${t(c)}</button>`).join('')}</div>`;
    if (S.dist) {
      const s = seatOf(S.ch, +S.dist), tot = sum(s.c.map(x => x.votes)), muns = Object.keys(D.map.mun).filter(m => D.map.mun[m][S.ch].includes(+S.dist));
      return `${back()}<h2>${t(S.ch === 'senate' ? 'sdist' : 'hdist')} ${S.dist}${S.ch === 'senate' ? ', ' + esc(s.place.replace(/ [IVX]+$/, '')) : ''}</h2>${s.who.map(w => `<p>${tag(w.party)} <b>${esc(w.n)}</b>${w.was ? `<br><span class="dim">${t('repl')} ${esc(w.was)}. ${esc(L(w.ch.why))}</span>` : ''}</p>`).join('')}<h3>${t('cand')}</h3>${s.c.map(x => bar(`${esc(x.n)} ${tag(x.party)}`, pct(x.votes, tot), pct(x.votes, tot), pcol(x.party), `${num(x.votes)} ${t('votes')}`)).join('')}<h3>${t('dists')}</h3><p>${muns.map(esc).join(', ')}</p>${srcs([{url: D.offices[S.ch].src, name: CEE}, ...s.who.filter(w => w.ch).map(w => w.ch.src)])}`;
    }
    const al = D.offices.atlarge[S.ch], ds = Object.keys(D.map[S.ch]).sort((a, b) => a - b).flatMap(i => seatOf(S.ch, +i).who.map(w => ({...w, i}))), all = [...ds, ...al], K = {};
    for (const w of all) K[w.party] = (K[w.party] || 0) + 1;
    const ord = ['PIP', 'MVC', 'PPD', 'IND', 'PNP', 'PD'], line = w => `<li>${w.i ? `<button data-dist="${w.i}">` : '<div class="r">'}<span>${esc(w.n)}${w.i ? `<br><small>${t(S.ch === 'senate' ? 'sdist' : 'hdist')} ${w.i}</small>` : ''}</span><span class="v">${tag(w.party)}</span>${w.i ? '</button>' : '</div>'}</li>`;
    return `<h2>${t(S.ch)}: ${all.length} ${t('seats')}</h2>${seg}${hemi(all.map(w => w.party).sort((a, b) => ord.indexOf(a) - ord.indexOf(b)))}<p>${Object.entries(K).sort((a, b) => b[1] - a[1]).map(([p, n]) => `${tag(p)} ${n}`).join('&emsp;')}</p><p class="dim">${t('asof')} ${day(D.offices.asOf)}. ${S.ch === 'senate' ? t('two') + ' ' : ''}${t('multi')}</p>${note('leg', S.ch)}${cmt('leg')}${read('leg')}<h3>${t('atl')}</h3><ul class="rows">${al.map(line).join('')}</ul><h3>${t('bydist')}</h3><ul class="rows">${ds.map(line).join('')}</ul>${srcs([{url: D.offices[S.ch].src, name: CEE}, ...D.offices.atlarge.src])}`;
  },
  power() {
    const b = D.texts.power.tiers.flatMap(x => x.boxes).find(b => b.id === S.pow);
    return b ? `<h2>${esc(L(b.name))}</h2>${b.facts.map(f => `<p>${esc(L(f.text))} <span class="src"><a href="${href(f.src.url)}">${esc(L(f.src.name))}</a></span></p>`).join('')}${cmt('power-' + b.id)}` : `<h2>${t('power')}</h2><p>${t('opened')}</p>${cmt('power')}${read('power')}${about()}`;
  },
};
/* ---------- economy: one measure at a time over the municipalities ---------- */
const GROUPS = {pobreza: ['poverty', 'childpov', 'income', 'gini', 'food', 'work', 'unemp'], gente: ['pop', 'age'], casa: ['vacant', 'season', 'rent', 'burden'], dinero: ['tax', 'out']};
const RAMP = ['#703f2b', '#98502a', '#c2692c', '#ec9240', '#ffd08c'], DIV = ['#f0453f', '#b0615c', '#8c827c', '#6f8fc4', '#4f92ff'];
const MONEY = {income: 100, rent: 10}, BREAKS = {pop: [-10, -2, 2, 10], out: [12, 20, 28, 36], tax: [250, 500, 1000, 3000]};
const dol = n => '$' + num(Math.round(n)), mill = n => S.lang === 'es' ? `$${num(n)} millones` : n >= 1000 ? `$${num(+(n / 1000).toFixed(2))} billion` : `$${num(n)} million`;
const fmt = (k, v) => v == null ? t('noinfo') : MONEY[k] ? dol(v) : k === 'tax' ? mill(v) : k === 'pop' ? `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%` : k === 'gini' || k === 'age' ? v.toFixed(1) : k === 'out' ? `${v.toFixed(1)} ${t('hours')}` : v.toFixed(1) + '%';
const popAt = (a, y) => { const Y = D.econ.pop.years, i = Y.indexOf(y); let j = i - 1; while (j >= 0 && a[j] == null) j--; return a[i] == null || j < 0 ? null : 100 * (a[i] / a[j] - 1); };
const distOf = m => D.econ.power.dist[m], outH = (d, y) => { const v = D.econ.power.saidi[d]?.[y]; return v == null ? null : v / 60; };
const val = (m, k = S.m) => k === 'pop' ? popAt(D.econ.pop.mun[m], S.py) : k === 'tax' ? D.econ.tax.mun[S.ty][m] ?? null : k === 'out' ? outH(distOf(m), S.oy) : D.econ.mun[m][k]?.[0] ?? null;
const err = (o, k) => o?.[k]?.[1] != null ? ` <span class="dim">± ${MONEY[k] ? dol(o[k][1]) : o[k][1].toFixed(1)}</span>` : '';
const islandVal = k => k === 'pop' ? popAt(D.econ.pop.total, S.py) : k === 'tax' ? D.econ.tax.total[S.ty] : k === 'out' ? D.econ.power.system.saidi[S.oy] / 60 : D.econ.ref.PR[k][0];
function breaks(k) {
  if (BREAKS[k]) return BREAKS[k];
  const v = Object.keys(D.map.mun).map(m => val(m, k)).filter(x => x != null).sort((a, b) => a - b), r = MONEY[k] || 1;
  return BREAKS[k] = [.2, .4, .6, .8].map(q => Math.round(v[Math.floor(v.length * q)] / r) * r);
}
const binOf = (k, v) => breaks(k).filter(b => v >= b).length, hue = k => k === 'pop' ? DIV : RAMP;
const whenOf = k => k === 'pop' ? `${D.econ.pop.years[D.econ.pop.years.indexOf(S.py) - 1]}–${S.py}` : k === 'out' ? t('fy')(S.oy) : k === 'tax' ? String(S.ty) : t('survey');
const picker = () => `<label class="pick"><span>${t('measure')}</span><select id="measure">${Object.entries(GROUPS).map(([g, a]) => `<optgroup label="${t('G')[g]}">${a.map(k => `<option value="${k}" ${k === S.m ? 'selected' : ''}>${t('M')[k]}</option>`).join('')}</optgroup>`).join('')}</select></label>`;
function curve(pts, label, unit) {           // one line with its end points named; every figure in the table below it
  const W = 320, H = 150, x0 = pts[0][0], x1 = pts.at(-1)[0], hi = Math.max(...pts.map(p => p[1])) * 1.08, X = x => 8 + (x - x0) / (x1 - x0) * (W - 24), Y = v => 14 + (1 - v / hi) * (H - 38), mx = pts.reduce((a, b) => b[1] > a[1] ? b : a), l = pts.at(-1);
  const lab = (p, a, dy) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4.5" fill="#e88d3c" stroke="#120b0b" stroke-width="2"/><text x="${X(p[0])}" y="${Y(p[1]) + dy}" text-anchor="${a}" style="fill:var(--ink);font-weight:500">${unit(p[1])}</text>`;
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}"><path d="M8 ${Y(0)}H${W - 16}" stroke="rgba(255,235,225,.25)"/><path d="M${pts.map(p => `${X(p[0]).toFixed(1)} ${Y(p[1]).toFixed(1)}`).join('L')}" fill="none" stroke="#e88d3c" stroke-width="2" stroke-linejoin="round"/>${mx !== l && mx[0] !== x0 ? lab(mx, X(mx[0]) > W * .7 ? 'end' : 'middle', -9) : ''}${lab(l, 'end', l[1] < pts.at(-2)[1] ? 20 : -9)}<text x="8" y="${H - 6}" style="font-size:12px">${x0}</text><text x="${W - 16}" y="${H - 6}" text-anchor="end" style="font-size:12px">${x1}</text></svg><details><summary>${t('table')}</summary><ul class="rows">${pts.map(p => `<li><div class="r"><span>${p[0]}</span><span class="v">${unit(p[1])}</span></div></li>`).join('')}</ul></details>`;
}
const popCurve = a => `<h3>${t('popH')}</h3>` + curve(D.econ.pop.years.map((y, i) => [y, a[i]]).filter(p => p[1] != null), t('popH'), num);
const outCurve = d => `<h3>${d ? `${t('distr')}: ${esc(d)}` : t('hoursY')}</h3>` + (() => { const s = d ? D.econ.power.saidi[d] : D.econ.power.system.saidi; return curve(Object.keys(s).map(y => [+y, s[y] / 60]), t('hoursY'), v => v.toFixed(1)); })();
function econMun(m) {
  const k = S.m, e = D.econ.mun[m], v = val(m), d = distOf(m), x = D.texts.measures[k];
  return `${picker()}<h3>${t('M')[k]}</h3><p class="huge">${fmt(k, v)}${err(e, k)}</p><p class="dim">${whenOf(k)}. ${esc(L(x.text))}</p>${v == null && k === 'tax' ? `<p>${t('noTax')}</p>` : ''}${k === 'out' ? `<p>${t('distNote')(esc(d))}</p>` + outCurve(d) : ''}${popCurve(D.econ.pop.mun[m])}<h3>${t('all')}</h3><ul class="rows">${Object.values(GROUPS).flat().map(q => `<li><button data-m="${q}" aria-pressed="${q === k}"><span>${t('M')[q]}</span><span class="v">${fmt(q, val(m, q))}</span><small>${t('PR')}: ${fmt(q, islandVal(q))}</small></button></li>`).join('')}</ul>${srcs([...x.src, ...D.texts.measures.poverty.src, ...D.texts.measures.pop.src, ...D.texts.measures.out.src])}`;
}
/* ---------- land and bases: seven topics in two views ---------- */
const VIEW = {mil: ['bases', 'vieques', 'toxic', 'wars'], soil: ['farms', 'coast', 'protected']}, BY = [1901, 1923, 1936, 1943, 1956, 1971, 1976, 2005, 2026];
const LT = () => D.texts.land, STC = {open: '#ff4b55', won: '#3fbf74', lost: '#a89b92'}, GREEN = '#4db873', TOX = '#ffb02e';
const used = (b, y) => b.on.some(([a, z]) => a <= y && (z == null || y < z)), inUse = y => LT().bases.filter(b => used(b, y)).length;
const spans = b => b.on.map(([a, z]) => `${a}–${z ?? t('now')}`).join(', ');
const LVAL = {wars: ['vets', 0], farms: ['farm', 2]}, lval = (m, k) => D.land[LVAL[k][0]][m]?.[LVAL[k][1]] ?? null, LB = {wars: [1.5, 2, 2.5, 3.5], farms: [5, 15, 25, 40]}, lbin = (k, v) => LB[k].filter(b => v >= b).length;
const isles = () => { const a = D.map.mun.Vieques.b, b = D.map.mun.Culebra.b, B = [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])], k = Math.min((M.w - 40) / (B[2] - B[0]), (M.h - 90) / (B[3] - B[1])); return {k, x: M.w / 2 - k * (B[0] + B[2]) / 2, y: M.h / 2 - k * (B[1] + B[3]) / 2 - 10}; };
function points(tp = S.tp) {
  if (tp === 'bases' || tp === 'vieques') return LT().bases.filter(b => tp === 'bases' ? b.on[0][0] <= S.by : b.id === 'vieques' || b.id === 'culebra').map(b => { const u = used(b, tp === 'bases' ? S.by : 2026); return {...b, hollow: !u, c: u ? '#ff4b55' : '#c9bdb4'}; });
  if (tp === 'toxic') return D.land.toxic.map(x => ({...x, hollow: !!x.d, c: TOX, ring: LT().toxic[x.id].mil}));
  if (tp === 'coast') return LT().coast.map(x => ({...x, c: STC[x.st]}));
  return [];
}
const key = (c, l, h) => `<span><span class="sw" style="${h ? `background:none;border:2px solid ${c}` : `--c:${c}`}"></span>${l}</span>`;
function landMap(f) {
  if (!D.land) { $('legend').innerHTML = ''; return; }
  const k = S.tp, join = a => { const p = new Path2D(); for (const x of a) p.addPath(x.p); return p; }, A = D.land.areas;
  M.pts = points(); M.label = k !== 'toxic';
  if (LVAL[k]) for (const m in D.map.mun) { const v = lval(m, k); if (v != null) f[m] = RAMP[lbin(k, v)]; }
  if (k === 'protected') M.over = [[join(A.filter(a => a.k)), 'rgba(120,190,140,.42)'], [join(A.filter(a => !a.k)), GREEN]];
  if (k === 'vieques') M.over = [[join(A.filter(a => /^(Vieques|Culebra) National/.test(a.n))), GREEN]];
  if (k === 'bases') M.over = [[join(D.land.mil), 'rgba(255,75,85,.6)']];
  const B = LB[k], leg = k === 'bases' ? key('#ff4b55', t('inuse')) + key('#c9bdb4', t('shut'), 1) : k === 'vieques' ? key(GREEN, t('refuge')) + key('#c9bdb4', t('shut'), 1) : k === 'toxic' ? key(TOX, t('listed')) + key(TOX, t('deleted'), 1) : k === 'coast' ? Object.keys(STC).map(s => key(STC[s], t('st')[s])).join('') : k === 'protected' ? key(GREEN, t('area')) + key('#638a6c', t('karst'))
    : `<b>${t(k === 'wars' ? 'ofAdults' : 'farmland')}</b>` + RAMP.map((c, i) => key(c, !i ? `< ${B[0]}%` : i === 4 ? `≥ ${B[3]}%` : `${B[i - 1]}–${B[i]}%`)).join('') + (k === 'farms' ? key('#554943', t('noinfo')) : '');
  $('legend').innerHTML = leg;
}
const landVal = (m, k) => k === 'wars' ? `${lval(m, k).toFixed(1)}%` : k === 'farms' ? (lval(m, k) == null ? t(D.land.farm[m][0] ? 'hidden' : 'noinfo') : `${lval(m, k).toFixed(1)}%`) : `${D.land.share[m][0].toFixed(1)}%`;
function landTip(n) {
  if (n[0] === '•') { const p = M.pts?.find(p => '•' + p.id === n); return p ? `<b>${esc(L(p.n))}</b>${p.on ? spans(p) : p.st ? t('st')[p.st] : t(p.d ? 'deleted' : 'listed')}` : ''; }
  return `<b>${esc(n)}</b>` + (!D.land || !['wars', 'farms', 'protected'].includes(S.tp) ? '' : `${t({wars: 'vets', farms: 'farmland', protected: 'prot'}[S.tp])}: ${landVal(n, S.tp)}`);
}
const landHead = () => { const v = VIEW.mil.includes(S.tp) ? 'mil' : 'soil'; return `<div class="seg two">${Object.keys(VIEW).map(k => `<button data-v="${k}" aria-pressed="${k === v}">${t(k)}</button>`).join('')}</div><label class="pick"><span>${t('topic')}</span><select id="topic">${VIEW[v].map(k => `<option value="${k}" ${k === S.tp ? 'selected' : ''}>${t('TP')[k]}</option>`).join('')}</select></label>`; };
const ptRow = (p, tp) => `<li><button data-pt="${esc(p.id)}" data-at="${tp}"><span>${key(p.c, esc(L(p.n)), p.hollow)}</span><span class="v">${p.on ? spans(p) : p.st ? t('st')[p.st] : p.l.slice(0, 4) + (p.d ? '–' + p.d.slice(0, 4) : '')}</span><small>${esc(p.m)}</small></button></li>`;
const ptList = tp => `<ul class="rows">${points(tp).map(p => ptRow(p, tp)).join('')}</ul>`;
const tml = k => LT().time[k] ? `<h3>${t('line')}</h3><ol class="tml">${LT().time[k].map(x => `<li><span class="dim"><b>${dateOf(x.d)}</b></span><p>${esc(L(x.text))}</p>${srcs(x.src)}</li>`).join('')}</ol>` : '';
function landTopic() {
  const k = S.tp, l = D.land, x = LT().topic[k], gone = l.toxic.filter(a => a.d).length;
  const h = {bases: () => t('basesT')(inUse(S.by), S.by), vieques: () => t('TP').vieques, toxic: () => t('toxT')(26 - gone, gone), wars: () => t('vetT')(l.vets.PR[0]), farms: () => t('farmT')(num(l.farmPR[0])), coast: () => t('coastT'), protected: () => t('protT')(l.sharePR[0])}[k]();
  const sorted = Object.keys(D.map.mun).filter(m => k === 'protected' || LVAL[k] && lval(m, k) != null).sort((a, b) => k === 'protected' ? l.share[b][0] - l.share[a][0] : lval(b, k) - lval(a, k)), row = m => `<span class="v">${landVal(m, k)}</span>`;
  const rank = `<h3>${t('high')}</h3>${munRows(sorted.slice(0, 6), row)}`;
  const own = {bases: () => ptList(k), vieques: () => '', toxic: () => '', coast: () => ptList(k),
    wars: () => `<h3>${t('compare')}</h3>` + ['PR', 'MS', 'US'].map(g => bar(t(g), l.vets[g][0] + '%', pct(l.vets[g][0], 7), g === 'PR' ? '#e88d3c' : '#8c827c')).join('') + chart('dead') + chart('served'),
    farms: () => `<p>${t('farmS')(l.farmPR[2], num(l.farmPR[1]))}</p>`, protected: () => `<p>${t('noK')(l.sharePR[1].toFixed(1)).replace(/^./, c => c.toUpperCase())}.</p>`}[k]();
  const op = {bases: 'mil', vieques: 'vieques', toxic: 'toxic', wars: 'wars'}[k] || 'land';
  return `${landHead()}<h2>${h}</h2><p>${esc(L(x.text))}</p>${own}${cmt(op)}${read(k)}${tml(k)}${k === 'toxic' ? `<h3>${t('onMap')}</h3>` + ptList(k) : ''}${k === 'wars' || k === 'farms' || k === 'protected' ? rank : ''}${k === 'protected' ? `<h3>${t('biggest')}</h3><ul class="rows">${l.areas.slice(0, 12).map(a => `<li><div class="r"><span>${esc(a.n)}</span><span class="v">${num(Math.round(a.km))} km²</span>${a.y ? `<small>${t('since1')(a.y)}</small>` : ''}</div></li>`).join('')}</ul>` : ''}${srcs(x.src)}${about()}`;
}
function landPoint() {
  const p = points().find(p => p.id === S.pt); if (!p) return landTopic();
  const x = p.l ? LT().toxic[p.id] : p, st = p.on ? `${t('used')}: ${spans(p)}` : p.st ? `${t('st')[p.st]}. ${p.d ? t('asOfS')(day(p.d)) + '.' : ''}` : `${t('listS')(day(p.l))}${p.d ? ', ' + t('listE')(day(p.d)) : ''}.`;
  return `<button class="back" data-do="back">${t('backAll')}</button><h2>${esc(L(p.n))}</h2><p class="dim">${esc(p.m)}. ${st}${x.mil ? ` <b>${t('navy')}.</b>` : ''}</p><p>${esc(L(x.text))}</p>${srcs(p.l ? [...x.src, {url: p.u, name: {es: 'EPA: página del lugar', en: 'EPA: site page'}}] : x.src)}<ul class="rows"><li><button data-mun="${esc(p.m)}"><span>${esc(p.m)}</span><span class="v">→</span></button></li></ul>`;
}
function landMun(m) {
  const l = D.land, f = l.farm[m], by = S.by; S.by = 2026;
  const here = ['bases', 'toxic', 'coast'].map(k => [k, points(k).filter(p => p.m === m)]); S.by = by;
  const r = (k, a, v, s) => `<li><button data-tp="${k}"><span>${t(a)}</span><span class="v">${v}</span><small>${s}</small></button></li>`;
  return `${back()}<h2>${esc(m)}</h2><ul class="rows">${r('farms', 'farmland', landVal(m, 'farms'), f[1] == null ? t('farmsN')(f[0]) : `${t('farmsN')(f[0])}, ${num(f[1])} cuerdas`)}${r('protected', 'prot', landVal(m, 'protected'), t('noK')(l.share[m][1].toFixed(1)))}${r('wars', 'vets', landVal(m, 'wars'), `${num(l.vets[m][2])} · ± ${l.vets[m][1].toFixed(1)}`)}</ul>${here.map(([k, a]) => `<h3>${t('TP')[k]}</h3>${a.length ? `<ul class="rows">${a.map(p => ptRow(p, k)).join('')}</ul>` : `<p class="dim">${t('none')}.</p>`}`).join('')}${srcs(['farms', 'protected', 'wars', 'toxic'].flatMap(k => LT().topic[k].src))}`;
}
const chart = k => { const c = D.texts.charts[k], hi = Math.max(...(c.bars || c.pairs).map(b => b[1])), f = v => c.unit != null ? num(v) + c.unit : mill(v); return `<section class="ch"><h3>${esc(L(c.title))}</h3>${c.big ? `<p class="huge">${esc(L(c.big))}</p>` : ''}<p>${esc(L(c.text))}</p>${(c.bars || []).map(([n, v]) => bar(esc(L(n)), f(v), pct(v, hi), '#e88d3c')).join('')}${(c.pairs || []).map(([n, a, z]) => `<p class="pn">${esc(L(n))}</p>${bar(t('before'), f(a), pct(a, hi), '#8c827c')}${bar(t('aft'), f(z), pct(z, hi), '#e88d3c')}`).join('')}${srcs(c.src)}</section>`; };
const dateOf = d => /^\d{4}$/.test(d) ? d : day(d);
const debtBoard = () => `<div class="cols"><div>${['cost', 'debt', 'cuts', 'firms'].map(chart).join('')}<section class="ch">${outCurve()}<p class="dim">${esc(L(D.texts.measures.out.text))}</p>${srcs(D.texts.measures.out.src)}</section></div><div><h3>${t('line')}</h3><ol class="tml">${D.texts.timeline.map(x => `<li class="${x.k}"><span class="dim">${dateOf(x.d)} · <b>${t('kinds')[x.k]}</b></span><p>${esc(L(x.text))}</p>${srcs(x.src)}</li>`).join('')}</ol></div></div>`;
const wide = matchMedia('(min-width:821px)');
wide.addEventListener('change', () => D.map && render(true));
Object.assign(PANEL, {
  econ() {
    const k = S.m, m = S.mun, x = D.texts.measures[k], c = {tax: 'tax', out: 'out'}[k] || 'econ', op = {tax: 'tax', out: 'light'}[k] || 'econ';
    if (m) return `${back()}<h2>${esc(m)}</h2>${econMun(m)}`;
    const list = Object.keys(D.map.mun).filter(n => val(n) != null).sort((a, b) => val(b) - val(a)), row = n => `<span class="v">${fmt(k, val(n))}</span>`;
    const ref = D.econ.ref, cmp = ref.PR[k] ? (() => { const hi = Math.max(...['PR', 'US', 'MS'].map(g => ref[g][k][0])); return `<h3>${t('compare')}</h3>` + ['PR', 'MS', 'US'].map(g => bar(t(g), fmt(k, ref[g][k][0]), pct(ref[g][k][0], hi), g === 'PR' ? '#e88d3c' : '#8c827c')).join(''); })() : '';
    const byDist = Object.keys(D.econ.power.customers).filter(d => outH(d, S.oy) != null).sort((a, b) => outH(b, S.oy) - outH(a, S.oy));
    const ranks = k === 'out' ? `<h3>${t('distr')}</h3><ul class="rows">${byDist.map(d => `<li><div class="r"><span>${esc(d)}</span><span class="v">${fmt('out', outH(d, S.oy))}</span></div></li>`).join('')}</ul>` : k === 'tax' ? `<h3>${t('high')}</h3>${munRows(list, row)}<p class="dim">${t('noTax')}</p>` : `<h3>${t(k === 'pop' ? 'gain' : 'high')}</h3>${munRows(list.slice(0, 5), row)}<h3>${t(k === 'pop' ? 'loss' : 'low')}</h3>${munRows(list.slice(-5).reverse(), row)}`;
    return `${picker()}<h2>${t('M')[k]}: ${fmt(k, islandVal(k))}</h2><p class="dim">${t('isle')}, ${whenOf(k)}${k === 'out' ? `, ${t('times')(D.econ.power.system.saifi[S.oy].toFixed(1))}` : ''}</p><p>${esc(L(x.text))}</p>${cmp}${k === 'pop' ? popCurve(D.econ.pop.total) : k === 'out' ? outCurve() : k === 'tax' ? chart('law22') : ''}${cmt(op)}${ranks}${read(c)}${srcs(x.src)}${about()}`;
  },
  land() {
    if (!D.land) return `<p>${t('loading')}</p>`;
    return S.mun ? landMun(S.mun) : S.pt ? landPoint() : landTopic();
  },
  debt() { return `<h2>${t('debtT')}</h2><p>${t('debtN')}</p>${wide.matches ? '' : debtBoard()}${cmt('debt')}${read('debt')}${cmt('light')}${about()}`; },
});
/* ---------- news: one day at a time; the page's file first, then the days in the artifact's database replace or add to it ---------- */
const CATC = {labour: '#b98cff', land: '#4db873', colony: '#ff4b55', services: '#ffb02e', politics: '#5b98ff', other: '#c9bdb4'};
const NW = {days: [], db: null, months: {}, first: null};
const okStory = s => s && s.id && L(s.headline) && L(s.summary) && Array.isArray(s.mun) && Array.isArray(s.sources) && s.sources.length && s.sources.every(x => /^https?:/.test(x.url));
function addDays(list) {
  let n = 0;
  for (const d of list) { if (!d || !/^\d{4}-\d{2}-\d{2}$/.test(d.date) || !Array.isArray(d.stories)) continue; const st = d.stories.filter(okStory); if (!st.length) continue; const i = NW.days.findIndex(x => x.date === d.date), v = {date: d.date, stories: st}; i < 0 ? NW.days.push(v) : NW.days[i] = v; n++; }
  NW.days.sort((a, b) => a.date < b.date ? 1 : -1); return n;
}
const today = () => NW.days.find(d => d.date === S.nd) || NW.days[0], strip = () => NW.days.slice(0, 7).reverse();
const place = s => s.mun.length ? s.mun.join(', ') : t('whole');
const story = () => { if (!S.pt || !today()) return null; const id = S.pt.split('~')[0]; return today().stories.find(s => s.id === id); };
const newsPts = () => (today()?.stories || []).flatMap(s => s.mun.filter(m => D.map.mun[m]).map((m, i) => ({id: s.id + (i ? '~' + i : ''), n: s.headline, m, p: D.map.mun[m].c, c: CATC[s.cat] || CATC.other, ring: s.level > 1})));
function newsMap(f) {
  const s = story(); M.pts = newsPts(); M.label = false;
  if (s) for (const m of s.mun) f[m] = shade(CATC[s.cat] || CATC.other, .35);
  const cs = [...new Set((today()?.stories || []).filter(s => s.mun.length).map(s => s.cat))];
  $('legend').innerHTML = cs.map(c => key(CATC[c] || CATC.other, t('CAT')[c] || t('CAT').other)).join('');
}
const newsTip = n => { if (n[0] !== '•') return `<b>${esc(n)}</b>`; const p = M.pts?.find(p => '•' + p.id === n); return p ? `<b>${esc(L(p.n))}</b>${esc(p.m)}` : ''; };
const catTag = c => `<span class="ct" style="--c:${CATC[c] || CATC.other}">${t('CAT')[c] || t('CAT').other}</span>`;
const older = (s, d) => { const n = s.sources.map(x => x.date || '').sort().at(-1); return n && Date.parse(d) - Date.parse(n) > 3 * 864e5 ? n : ''; };      // a story over 3 days old, there to fill a quiet day: its date is shown
const newsRow = (s, d) => `<li><button data-story="${esc(s.id)}" data-day="${d}">${catTag(s.cat)}<b class="${s.level > 1 ? 'lead' : ''}">${esc(L(s.headline))}</b><small>${esc(place(s))}${older(s, d) ? ` · ${t('from')(day(older(s, d)))}` : ''}</small></button></li>`;
const byLevel = a => [...a].sort((x, y) => y.level - x.level);
function calendar() {
  const last = NW.days[0].date.slice(0, 7), ym = S.cal || last, [y, m] = ym.split('-').map(Number), have = new Set(NW.days.map(d => d.date)), n = new Date(Date.UTC(y, m, 0)).getUTCDate(), off = (new Date(Date.UTC(y, m - 1, 1)).getUTCDay() + 6) % 7;
  const first = (NW.first || NW.days.at(-1).date).slice(0, 7), wd = [...Array(7)].map((_, i) => new Intl.DateTimeFormat(S.lang, {weekday: 'narrow', timeZone: 'UTC'}).format(new Date(Date.UTC(2024, 0, 1 + i))));
  return `<details class="cal" ${S.cal ? 'open' : ''}><summary>${t('days')}</summary><div class="calh"><button data-cal="-1" aria-label="${t('prevM')}" ${ym <= first ? 'disabled' : ''}>‹</button><b>${day(ym)}</b><button data-cal="1" aria-label="${t('nextM')}" ${ym >= last ? 'disabled' : ''}>›</button></div><div class="calg">${wd.map(w => `<i>${w}</i>`).join('')}${'<i></i>'.repeat(off)}${[...Array(n)].map((_, i) => { const d = `${ym}-${String(i + 1).padStart(2, '0')}`; return `<button data-nd="${d}" ${have.has(d) ? '' : 'disabled'} aria-pressed="${d === today().date}" aria-label="${day(d)}">${i + 1}</button>`; }).join('')}</div>${NW.months[ym] === 'wait' ? `<p class="dim">${t('wait')}</p>` : ''}</details>`;
}
const limit = (p, ms) => Promise.race([p, new Promise((_, r) => setTimeout(() => r(Error('slow')), ms))]);
async function loadMonth(ym) {              // an older month is asked for once, when the calendar shows it
  if (!NW.db || NW.months[ym]) return;
  const [y, m] = ym.split('-').map(Number), to = new Date(Date.UTC(y, m, 1)).toISOString().slice(0, 10);
  NW.months[ym] = 'wait';
  try { const q = await limit(NW.db.collection('news').where('date', '>=', ym + '-01').where('date', '<', to).orderBy('date', 'desc').limit(31).get(), 12000); addDays(q.docs.map(d => d.data())); NW.months[ym] = 'ok'; } catch (e) { console.warn(e); delete NW.months[ym]; }
  if (S.mode === 'news') render(true);
}
async function liveNews() {
  const use = window.claude?.use; if (!use) return;
  try {
    const db = await limit(use.call(window.claude, 'db'), 10000); if (!db) return;
    const c = db.collection('news'), q = await limit(c.orderBy('date', 'desc').limit(7).get(), 10000), d0 = S.nd, was = JSON.stringify(NW.days);
    NW.db = db; addDays(q.docs.map(d => d.data()));
    limit(c.orderBy('date', 'asc').limit(1).get(), 10000).then(a => { NW.first = a.docs[0]?.data().date || null; if (S.mode === 'news' && S.cal) render(true); }).catch(() => {});
    if (S.mode === 'news' && !d0 && was !== JSON.stringify(NW.days)) render(true);
  } catch (e) { console.warn('news database:', e); }
}
PANEL.news = () => {
  const d = today(); if (!d) return `<p>${t('noNews')}</p>${about()}`;
  if (S.mun) {
    const L_ = NW.days.flatMap(x => x.stories.filter(s => s.mun.includes(S.mun)).map(s => [s, x.date]));
    return `${back()}<h2>${esc(S.mun)}</h2><h3>${t('newsM')}</h3>${L_.length ? `<ul class="rows nw">${L_.map(([s, x]) => newsRow(s, x).replace('</small>', ` · ${day(x)}</small>`)).join('')}</ul>` : `<p class="dim">${t('noneM')}</p>`}`;
  }
  const s = story();
  if (s) {
    const th = (s.thread || []).map(x => [NW.days.find(d => d.date === x.date)?.stories.find(y => y.id === x.id), x.date]).filter(x => x[0]);
    return `<button class="back" data-do="back">${t('allNews')}</button><p class="nmeta">${catTag(s.cat)} <span class="dim">${esc(place(s))} · ${day(d.date)}${older(s, d.date) ? ` · ${t('from')(day(older(s, d.date)))}` : ''}</span></p><h2>${esc(L(s.headline))}</h2><p>${esc(L(s.summary))}</p>${L(s.why) ? `<h3>${t('why')}</h3><p>${esc(L(s.why))}</p>` : ''}<p class="src">${t('src')}: ${s.sources.map(x => `<a href="${href(x.url)}">${esc(L(x.name))}</a>${x.date ? ` (${day(x.date)})` : ''}`).join(' · ')}</p>${s.commentary ? cmt(s.commentary) : ''}${th.length ? `<h3>${t('thread')}</h3><ul class="rows nw">${th.map(([y, x]) => newsRow(y, x).replace('</small>', ` · ${day(x)}</small>`)).join('')}</ul>` : ''}`;
  }
  return `<h2>${t('newsT')(day(d.date))}</h2><p class="dim">${t('newsH')}</p><ul class="rows nw">${byLevel(d.stories).map(s => newsRow(s, d.date)).join('')}</ul>${calendar()}${about()}`;
};
/* ---------- work: four topics ---------- */
const WT = ['jobs', 'unions', 'fights', 'rights'], WM = ['pay', 'grow', 'pub'], OUTC = {won: '#3fbf74', part: '#ffb02e', lost: '#a89b92', open: '#ff4b55', unk: '#d9cdc4'}, ERAS = [[0, 9999], [0, 1930], [1931, 1969], [1970, 1999], [2000, 2019], [2020, 9999]];
const WB = {pay: [480, 530, 580, 660], grow: [-10, -2, 2, 10], pub: [10, 15, 20, 30]};
const wval = (a, k = S.wm) => k === 'pay' ? a.pay : k === 'grow' ? 100 * (a.jobs / a.jobs14 - 1) : 100 * sum(a.pub) / a.jobs;
const wfmt = (v, k = S.wm) => k === 'pay' ? dol(v) : k === 'grow' ? fmt('pop', v) : v.toFixed(1) + '%', wbin = (v, k = S.wm) => WB[k].filter(b => v >= b).length, whue = k => k === 'grow' ? DIV : RAMP;
const WX = () => D.texts.work, inEra = x => { const y = +x.d.slice(0, 4), [a, z] = ERAS[S.era]; return y >= a && y <= z; };
const workPts = () => S.wt === 'fights' ? WX().fights.filter(x => x.m && inEra(x)).map(x => ({...x, p: x.p || D.map.mun[x.m].c, c: OUTC[x.o]})) : [];
function workMap(f) {
  M.pts = workPts(); M.label = S.wt === 'fights' && S.era > 0;
  if (S.wt === 'jobs') {
    const k = S.wm, b = WB[k], u = v => k === 'pay' ? '$' + v : num(v).replace('-', '−') + '%', to = k === 'grow' ? (S.lang === 'es' ? ' a ' : ' to ') : '–';
    for (const m in D.map.mun) f[m] = whue(k)[wbin(wval(D.work.mun[m]))];
    $('legend').innerHTML = `<b>${t('WM')[k]}</b>` + whue(k).map((c, i) => key(c, !i ? `< ${u(b[0])}` : i === 4 ? `≥ ${u(b[3])}` : u(b[i - 1]) + to + u(b[i]))).join('');
  } else if (S.wt === 'unions') {          // shaded by the number of votes held there
    if (!D.uv) return void ($('legend').innerHTML = '');
    for (const m in D.map.mun) { const n = uvOf(m).length; if (n) f[m] = RAMP[UVB.filter(b => n >= b).length]; }
    $('legend').innerHTML = `<b>${t('votesL')}</b>` + RAMP.map((c, i) => key(c, !i ? `1–${UVB[0] - 1}` : i === 4 ? `≥ ${UVB[3]}` : `${UVB[i - 1]}–${UVB[i] - 1}`)).join('');
  } else { const ks = [...new Set(M.pts.map(p => p.o))]; $('legend').innerHTML = Object.keys(OUTC).filter(k => ks.includes(k)).map(k => key(OUTC[k], t('OUT')[k])).join(''); }
}
const UVB = [4, 8, 16, 32], uvOf = m => D.uv.votes.filter(v => v.m === m), uvSum = l => ({n: l.length, won: l.filter(v => v.o === 'won').length});
const uvRow = v => `<li><div class="r"><span>${key(OUTC[v.o], esc(v.e), v.o === 'lost')}</span><span class="v">${v.u.map(u => u[1]).join('+')}–${v.a}</span><small>${v.u.map(u => esc(u[0])).join(' / ')}<br>${v.m ? `<b>${esc(v.m)}</b> · ` : ''}${day(v.d)} · ${v.t === 'RD' ? t('decert') + ' · ' : ''}${t('RES')[v.o]}</small></div></li>`;
const uvList = (l, n) => `<ul class="rows uv">${l.slice(0, n).map(uvRow).join('')}</ul>${l.length > n ? `<details class="more"><summary>${t('moreV')(l.length - n)}</summary><ul class="rows uv">${l.slice(n).map(uvRow).join('')}</ul></details>` : ''}`;
const uvBlock = () => { if (!D.uv) return `<p class="dim">${t('loading')}</p>`; const v = D.uv.votes, s = uvSum(v), ys = [...Array(5)].map((_, i) => [2005 + i * 5, Math.min(2009 + i * 5, 2026)]), c = ys.map(([a, z]) => v.filter(x => +x.d.slice(0, 4) >= a && +x.d.slice(0, 4) <= z)), mx = Math.max(...c.map(l => l.length));
  return `<h3>${t('votesL')}</h3><p>${t('uvT')(s.n, s.won)}</p>${ys.map(([a, z], i) => bar(`${a}–${z}`, `${c[i].length}`, pct(c[i].length, mx), '#e88d3c', t('wonN')(uvSum(c[i]).won))).join('')}<p class="dim">${t('uvH')}</p>${uvList(v, 12)}<p class="src">${t('src')}: <a href="https://www.nlrb.gov/reports/graphs-data/recent-election-results?f%5B0%5D=state%3APR">${t('nlrb')}</a></p>`; };
const workTip = n => { if (n[0] === '•') { const p = M.pts?.find(p => '•' + p.id === n); return p ? `<b>${esc(L(p.n))}</b>${dateOf(p.d)}` : ''; } return `<b>${esc(n)}</b>` + (S.wt === 'jobs' ? `${t('WM')[S.wm]}: ${wfmt(wval(D.work.mun[n]))}` : S.wt === 'unions' && D.uv ? t('uvN')(uvOf(n).length) : ''); };
const workHead = () => `<label class="pick"><span>${t('topic')}</span><select id="wtopic">${WT.map(k => `<option value="${k}" ${k === S.wt ? 'selected' : ''}>${t('WT')[k]}</option>`).join('')}</select></label>`;
const sectors = a => { const l = [['gob', sum(a.pub)], ...Object.entries(a.sect)].sort((x, y) => y[1] - x[1]); return `<h3>${t('sect')}</h3>${l.map(([k, n]) => bar(t('SE')[k], pct(n, a.jobs), pct(n, l[0][1]), k === 'gob' ? '#8c827c' : '#e88d3c', t('jobsN')(num(n)))).join('')}${a.hid.length ? `<p class="dim">${t('hid')(a.hid.map(k => t('SE')[k]).join(', '))}</p>` : ''}`; };
const wRow = p => `<li><button data-wp="${esc(p.id)}"><span>${key(OUTC[p.o], esc(L(p.n)), p.hollow)}</span><span class="v">${p.d.slice(0, 4)}</span><small>${esc(p.m || t('whole'))} · ${t('OUT')[p.o]}</small></button></li>`;
const wItem = () => WX().fights.find(x => x.id === S.pt);
PANEL.work = () => {
  if (!D.work) return `<p>${t('loading')}</p>`;
  const k = S.wt, W = WX(), x = W.topic[k], m = S.mun;
  if (m) {
    const a = D.work.mun[m], f = W.fights.filter(x => x.m === m), v = D.uv ? uvOf(m) : [], none = `<p class="dim">${t('none')}.</p>`;
    const J = `<h3>${t('WT').jobs}</h3><p class="huge">${dol(a.pay)} <span class="dim">${t('WM').pay}, ${t('y25')}</span></p><ul class="rows">${[['jobs', t('jobsN')(num(a.jobs)), t('y25')], ['grow', wfmt(wval(a, 'grow'), 'grow'), t('WM').grow], ['pub', wfmt(wval(a, 'pub'), 'pub'), t('WM').pub]].map(([, v, l]) => `<li><div class="r"><span>${l}</span><span class="v">${v}</span></div></li>`).join('')}</ul>${sectors(a)}`, F_ = `<h3>${t('WT').fights}</h3>${f.length ? `<ul class="rows">${f.map(x => wRow(x).replace('<button', '<button data-wt="fights"')).join('')}</ul>` : none}`, V = `<h3>${t('votesL')}</h3>${v.length ? uvList(v, 12) : none}`;
    return `${back()}<h2>${esc(m)}</h2>${(k === 'unions' ? [V, F_, J] : k === 'fights' ? [F_, J, V] : [J, F_, V]).join('')}${srcs(W.topic.jobs.src)}`;
  }
  const p = S.pt && wItem();
  if (p) return `<button class="back" data-do="back">${t('backAll')}</button><h2>${esc(L(p.n))}</h2><p class="dim">${esc(p.m || t('whole'))}. ${dateOf(p.d)}. ${t('OUT')[p.o]}.</p>${p.text ? `<p>${esc(L(p.text))}</p>` : ''}${srcs(p.src)}`;
  const own = {
    jobs() { const a = D.work.pr, l = Object.keys(D.work.mun).sort((x, y) => wval(D.work.mun[y]) - wval(D.work.mun[x])), row = n => `<span class="v">${wfmt(wval(D.work.mun[n]))}</span>`;
      return `<div class="seg">${WM.map(q => `<button data-wm="${q}" aria-pressed="${q === S.wm}">${t('WM')[q]}</button>`).join('')}</div><p class="huge">${wfmt(wval(a))} <span class="dim">${t('WM')[S.wm]}, ${t('isle')}</span></p><p class="dim">${t('q1')(num(a.q[0]), a.q[1])}</p>${cmt('work-jobs')}<h3>${t('high')}</h3>${munRows(l.slice(0, 6), row)}<h3>${t('low')}</h3>${munRows(l.slice(-6).reverse(), row)}${sectors(a)}`; },
    unions: () => `<h3>${t('dens')}</h3>${W.density.map(([y, v]) => bar(y, v + '%', pct(v, 12), y === 2014 ? '#ff4b55' : '#8c827c')).join('')}<p class="dim">${t('densN')}</p>${cmt('work-unions')}<h3>${t('unionsL')}</h3>${W.unions.map(u => `<details><summary>${esc(L(u.n))}</summary><p>${esc(L(u.text))}</p><p class="dim">${t('SEC')[u.sec]}</p>${srcs(u.src)}</details>`).join('')}${uvBlock()}`,
    fights() { const l = W.fights.filter(inEra); return `${cmt('work-fights')}<ul class="rows">${l.map(wRow).join('')}</ul>`; },
    rights: () => `${W.rights.map(g => `<h3>${esc(L(g.t))}</h3>${g.items.map(i => `<details><summary>${esc(L(i.q))}</summary><p>${esc(L(i.a))}</p>${srcs(i.src)}</details>`).join('')}`).join('')}${cmt('work-rights')}`}[k]();
  const h = {jobs: () => t('jobsT')(num(D.work.pr.jobs), D.work.pr.pay), unions: () => t('WT').unions, fights: () => t('fightsT')(W.fights.filter(inEra).length), rights: () => t('WT').rights}[k]();
  return `${workHead()}<h2>${h}</h2><p>${esc(L(x.text))}</p>${own}${read('work-' + k)}${srcs(x.src)}${about()}`;
};
function wtopic(k) { S.wt = k; S.pt = S.mun = null; hover(null); render(); glide(home()); }
const note = (k, i) => { const x = D.texts.notes?.[k]?.[i]; return x ? `<p>${esc(L(x.text))}</p>${srcs(x.src)}` : ''; };
function munCard(m, main, mayorFirst) {
  const a = mayor(m), d = D.map.mun[m];
  const may = `<h3>${t('mayor')}</h3><p>${tag(a.party)} <b>${esc(a.name)}</b><br><span class="dim">${a.now ? `${t('since')} ${day(a.now.from)}. ${t('repl')} ${esc(a.now.was)}. ${esc(L(a.now.why))}` : t('margin')(a.m.toFixed(1))}</span></p>` + (mayorFirst ? `<h3>${t('cand')}</h3>` + a.c.map(x => bar(`${esc(x.n)} ${tag(x.party)}`, pct(x.votes, a.tot), pct(x.votes, a.tot), pcol(x.party), `${num(x.votes)} ${t('votes')}`)).join('') + srcs([{url: D.offices.mayors.src, name: CEE}, ...(a.now ? [a.now.src] : [])]) : '');
  const leg = `<h3>${t('leg')}</h3><ul class="rows">${['senate', 'house'].flatMap(c => d[c].map(i => `<li><button data-dist="${i}" data-c="${c}"><span>${t(c === 'senate' ? 'sdist' : 'hdist')} ${i}</span><span></span><small>${seatOf(c, i).who.map(w => `${esc(w.n)} (${esc(w.party)})`).join(', ')}</small></button></li>`)).join('')}</ul>`;
  return `${back()}<h2>${esc(m)}</h2>${mayorFirst ? may + leg : main + may + leg}`;
}
function hemi(ps) {
  const n = ps.length, rows = n > 40 ? 4 : 3, W = 320, R = 146, r0 = 66, rad = [...Array(rows)].map((_, i) => r0 + (R - r0) * i / (rows - 1)), tot = sum(rad), cnt = rad.map(r => Math.round(n * r / tot)); cnt[rows - 1] += n - sum(cnt);
  const pts = rad.flatMap((r, j) => [...Array(cnt[j])].map((_, i) => { const a = Math.PI * (1 - i / (cnt[j] - 1)); return [a, W / 2 + r * Math.cos(a), 158 - r * Math.sin(a)]; })).sort((a, b) => b[0] - a[0]);
  return `<svg viewBox="0 0 ${W} 170" role="img" aria-label="${n} ${t('seats')}">${pts.map(([, x, y], i) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${n > 40 ? 7.5 : 9.5}" fill="${pcol(ps[i])}"/>`).join('')}<text x="160" y="156" text-anchor="middle" style="font:600 34px var(--mono);fill:var(--ink)">${n}</text></svg>`;
}
function powerChart() {
  const p = D.texts.power;
  $('power').innerHTML = `<div class="big"><b>${esc(p.big.n)}</b><span>${esc(L(p.big.text))}</span></div>` + p.tiers.map(x => `<p class="tl">${esc(L(x.title))}</p><div class="tier ${x.us ? 'us' : ''}">${x.boxes.map(b => `<button data-pow="${b.id}" aria-pressed="${S.pow === b.id}"><b>${esc(L(b.name))}</b><span>${esc(L(b.how))}</span></button>`).join('')}</div>${x.down ? `<p class="dn">↓ ${esc(L(x.down))}</p>` : ''}`).join('');
}

/* ---------- state ---------- */
function render(keep) {
  const pow = S.mode === 'power' || S.mode === 'debt', debt = S.mode === 'debt';
  document.documentElement.lang = S.lang;
  for (const l of ['es', 'en']) $(l).setAttribute('aria-pressed', S.lang === l);
  $('nav').innerHTML = Object.keys(MODES).map(m => `<button role="tab" data-mode="${m}" aria-selected="${S.mode === m}">${t(m)}</button>`).join('');
  const tab = $('nav').querySelector('[aria-selected=true]'); $('nav').scrollLeft = tab.offsetLeft - ($('nav').clientWidth - tab.offsetWidth) / 2;   // the open tab stays in view on a phone
  $('find').setAttribute('aria-label', t('find'));
  $('find').innerHTML = `<option value="">${t('find')}</option>` + Object.keys(D.map.mun).map(m => `<option ${S.mun === m ? 'selected' : ''}>${esc(m)}</option>`).join('');
  for (const [i, k] of [['zin', 'zin'], ['zout', 'zout'], ['zfit', 'fit']]) $(i).setAttribute('aria-label', t(k));
  document.body.classList.toggle('pow', pow); document.body.classList.toggle('sel', !!S.pow); document.body.classList.toggle('debt', debt);
  mapEl.hidden = pow; $('power').hidden = !pow;
  const T1 = S.mode === 'gov' ? D.votes.governor.map(g => [g.y, g.y === S.y, pcol(g.who[top(g.total)][0])]) : S.mode === 'status' ? D.votes.status.map(v => [v.id, v.id === S.st, OPT[v.q[0].opts[top(v.q[0].total)]][0]])
    : S.mode === 'news' ? strip().map(d => [d.date, d === today(), '#ff4b55', shortDay(d.date)]) : S.mode === 'work' ? (S.wt === 'fights' ? ERAS.map((_, i) => [i, i === S.era, i ? '#ff4b55' : '#8c827c', t('ERA')[i]]) : [])
    : S.mode === 'land' ? (S.tp === 'bases' && D.land ? BY.map(y => [y, y === S.by, inUse(y) ? '#ff4b55' : '#8c827c']) : []) : S.mode !== 'econ' ? [] : S.m === 'pop' ? D.econ.pop.years.slice(1).map(y => [y, y === S.py, DIV[binOf('pop', popAt(D.econ.pop.total, y))]]) : S.m === 'out' ? [2022, 2023, 2024, 2025, 2026].map(y => [y, y === S.oy, RAMP[binOf('out', D.econ.power.system.saidi[y] / 60)]]) : S.m === 'tax' ? [2023, 2024].map(y => [y, y === S.ty, RAMP[4]]) : [];
  $('time').innerHTML = T1.map(([y, on, c, l]) => `<button data-y="${y}" aria-pressed="${on}" style="--c:${c}">${l || y}</button>`).join('');
  const on = $('time').querySelector('[aria-pressed=true]'); if (on) $('time').scrollLeft = on.offsetLeft - $('time').clientWidth / 2;
  const y = $('panel').scrollTop;
  $('panel').innerHTML = PANEL[S.mode](); $('panel').scrollTop = keep ? y : 0;
  if (debt) $('power').innerHTML = wide.matches ? debtBoard() : ''; else if (pow) powerChart(); else { colours(); frame(); }
}
function pick(n) {
  hover(null);
  if (n?.[0] === '•') return pickDot(n.slice(1));
  S.pt = null;
  if (S.mode === 'leg') S.dist = n === S.dist ? null : n; else S.mun = n === S.mun ? null : n;
  render(); if (selKey()) show(selKey());
}
function pickDot(id) { S.pt = S.pt === id ? null : id; S.mun = null; render(); }
const home = () => S.mode === 'land' && S.tp === 'vieques' ? isles() : fitView();
function topic(k) { S.tp = k; S.pt = null; S.mun = null; hover(null); render(); glide(home()); }
function go(m) { if (!MODES[m]) return; const was = S.dist || S.mode === 'land' || m === 'land'; S.mode = m; S.dist = S.pt = null; S.pow = null; hover(null); render(); if (m === 'power' || m === 'debt') { $('power').scrollTop = 0; return; } if (S.mun && m !== 'leg') show(S.mun); else if (was || S.mun) glide(home()); }
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b || !D.map) return; const d = b.dataset;
  if (d.mode) { go(d.mode); try { history_(d.mode); } catch { } }
  else if (d.y) { if (S.mode === 'news') { S.nd = d.y; S.pt = S.mun = null; } else if (S.mode === 'work') { S.era = +d.y; S.pt = null; } else if (S.mode === 'gov') S.y = +d.y; else if (S.mode === 'land') { S.by = +d.y; S.pt = null; } else if (S.mode === 'econ') S[{pop: 'py', out: 'oy', tax: 'ty'}[S.m]] = +d.y; else { S.st = d.y; S.q = 0; } const f = document.activeElement === b; render(true); if (f) $('time').querySelector('[aria-pressed=true]').focus(); }
  else if (d.story) { S.nd = d.day; S.mun = null; S.pt = null; pickDot(d.story); glide(home()); }
  else if (d.nd) { S.nd = d.nd; S.pt = null; render(); }
  else if (d.cal) { const x = new Date((S.cal || NW.days[0].date.slice(0, 7)) + '-01T00:00Z'); x.setUTCMonth(x.getUTCMonth() + +d.cal); S.cal = x.toISOString().slice(0, 7); render(true); loadMonth(S.cal); }
  else if (d.wm) { S.wm = d.wm; render(true); }
  else if (d.wp) { if (d.wt) S.wt = d.wt; S.mun = null; S.pt = null; pickDot(d.wp); glide(home()); }
  else if (d.v) topic(VIEW[d.v][0]);
  else if (d.tp) topic(d.tp);
  else if (d.pt) { const n = d.pt; if (d.at) { S.tp = d.at; if (d.at === 'bases') S.by = 2026; } S.mun = null; S.pt = null; pickDot(n); if (S.tp !== 'vieques') glide(fitView()); }
  else if (d.m) { S.m = d.m; render(); }
  else if (d.mun) { S.mun = d.mun; render(); show(d.mun); }
  else if (d.dist) { if (d.c) S.ch = d.c; S.mode = 'leg'; S.dist = d.dist; render(); show(d.dist); }
  else if (d.ch) { S.ch = d.ch; S.dist = null; render(); }
  else if (d.q) { S.q = +d.q; render(true); }
  else if (d.pow) { S.pow = S.pow === d.pow ? null : d.pow; const y = $('power').scrollTop; render(); $('power').scrollTop = y; if (S.pow && M.w < 820) $('power').querySelector('[aria-pressed=true]').scrollIntoView({block: 'nearest'}); }
  else if (d.do === 'back') { S.mun = S.dist = S.pt = null; render(); glide(home()); }
  else if (b.id === 'es' || b.id === 'en') { S.lang = b.id; store.set('boriken-lang', b.id); render(true); }
});
document.addEventListener('change', e => { if (e.target.id === 'wtopic') { wtopic(e.target.value); $('wtopic').focus(); } if (e.target.id === 'topic') { topic(e.target.value); $('topic').focus(); } if (e.target.id !== 'measure') return; S.m = e.target.value; render(); $('measure').focus(); });
const history_ = m => { location.hash = MODES[m]; };
const fromHash = () => Object.keys(MODES).find(m => '#' + MODES[m] === location.hash);
addEventListener('hashchange', () => { const m = fromHash() || 'news'; if (D.map && m !== S.mode) go(m); });
$('find').onchange = e => { const m = e.target.value; if (['leg', 'power', 'debt'].includes(S.mode)) S.mode = 'gov'; S.mun = m || null; S.pt = null; render(); m ? show(m) : glide(home()); };
new ResizeObserver(() => D.map && size()).observe(mapEl);

const get = f => fetch(`data/${f}.json`).then(r => { if (!r.ok) throw Error(f); return r.json(); });
Promise.all([...['map', 'votes', 'offices', 'texts', 'economy', 'work'].map(get), get('news').catch(() => ({days: []}))]).then(([map, votes, offices, texts, econ, work, news]) => {
  D = {map, votes, offices, texts, econ, work}; addDays(news.days || []); prep(map); liveNews(); S.mode = fromHash() || 'news'; render(); size();
  get('land').then(l => { for (const k of ['areas', 'mil']) for (const a of l[k]) a.p = path(a.r); D.land = l; if (S.mode === 'land') { render(); if (!S.mun) Object.assign(M, home()); frame(); } }).catch(e => { console.error(e); if (S.mode === 'land') $('panel').innerHTML = `<p>${t('err')}</p>`; });
  get('unionvotes').then(v => { D.uv = v; if (S.mode === 'work') render(true); }).catch(console.error);
  const im = new Image(); im.onload = () => { M.relief = im; M.dirty = true; frame(); }; im.src = 'img/relief.webp';
  document.fonts?.ready.then(() => { M.dirty = true; frame(); });
}).catch(e => { console.error(e); $('panel').innerHTML = `<p>${t('err')}</p>`; });
window.__bor = {S, M, NW, wtopic, addDays, D: () => D, at, dotAt, spots, topic, pick, go, render, zoomAt, areas};
}
