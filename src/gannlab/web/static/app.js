const $ = id => document.getElementById(id)
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n }
let setup, rows = [], asked = null

async function api(path, options) {
  $('error').textContent = ''
  let reply
  try { reply = await fetch(path, options) } catch { $('error').textContent = 'The app is not running. Start it again with: gannlab app'; throw Error('offline') }
  const body = await reply.json().catch(() => ({}))
  if (!reply.ok) {
    $('error').textContent = typeof body.detail === 'string' ? body.detail : 'Please check the values in the form.'
    throw Error('bad request')
  }
  return body
}
const busy = async (form, work) => {
  const b = form.querySelector('.main'), text = b.textContent
  b.disabled = true; b.textContent = 'Working'
  try { await work() } catch (e) { if (!['offline', 'bad request'].includes(e.message)) throw e } finally { b.disabled = false; b.textContent = text }
}

/* sections */
document.querySelectorAll('nav button').forEach(b => b.onclick = () => {
  document.querySelectorAll('nav button').forEach(x => x === b ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current'))
  for (const v of ['times', 'square', 'study']) $(v).hidden = v !== b.dataset.view
  $('error').textContent = ''
  if (b.dataset.view === 'times') strip()
})

/* times */
function birth() {
  const v = $('chart').value
  if (v === 'own') return { birth: $('born').value.replace('T', ' '), birth_place: $('bornAt').value }
  return setup.charts[v] ? { birth: setup.charts[v][0], birth_place: setup.charts[v][1] } : {}
}
const show = (iso, zone, o = {}) => new Intl.DateTimeFormat('en-GB', { timeZone: zone, weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', ...o }).format(new Date(iso))

$('find').onsubmit = e => { e.preventDefault(); busy(e.target, async () => {
  const q = new URLSearchParams({ tool: $('tool').value, start: $('from').value, end: $('to').value, place: $('place').value, ...birth() })
  const r = await api('/api/events?' + q)
  rows = r.rows; asked = { zone: setup.places[$('place').value], start: $('from').value, end: $('to').value, place: $('place').value }
  $('count').textContent = r.total === 0 ? 'No events in these dates' : `${r.total.toLocaleString('en')} event${r.total > 1 ? 's' : ''}` + (r.total > rows.length ? `, first ${rows.length.toLocaleString('en')} shown` : '')
  $('csv').hidden = !r.total; $('csv').href = '/api/events.csv?' + q
  const year = asked.start.slice(0, 4) === asked.end.slice(0, 4) ? { year: undefined } : {}
  const has = k => rows.some(x => x[k] !== null && x[k] !== '')
  const cols = [['time', 'Time'], ['end', 'Until'], ['event', 'Event'], ['body', 'Body'], ['other', 'With'], ['angle', 'Degrees'], ['note', 'Note']].filter(([k]) => has(k))
  $('events').tHead.replaceChildren(el('tr', {}, ...cols.map(([, t]) => el('th', { textContent: t }))))
  $('events').tBodies[0].replaceChildren(...rows.map((x, i) => {
    const tr = el('tr', { tabIndex: 0 }, ...cols.map(([k]) => el('td', { textContent: x[k] === null ? '' : k === 'time' || k === 'end' ? show(x[k], asked.zone, year) : x[k] })))
    tr.onclick = () => pick(i); tr.onkeydown = ev => { if (ev.key === 'Enter') pick(i) }
    return tr
  }))
  strip()
  if (rows.length) { const now = Date.now(), next = rows.findIndex(x => new Date(x.time) >= now); await pick(next < 0 ? 0 : next, true) }
}) }

async function pick(i, scroll) {
  const trs = [...$('events').tBodies[0].rows]
  trs.forEach((t, k) => t.setAttribute('aria-selected', k === i))
  if (scroll) trs[i].parentNode.parentNode.parentNode.scrollTop = trs[i].offsetTop - 80
  strip(i)
  const x = rows[i]
  const s = await api('/api/sky?' + new URLSearchParams({ time: x.time.replace('Z', '+00:00'), place: asked.place, ...birth() }))
  drawChart(s, x); $('when').textContent = show(x.time, asked.zone)
}

function strip(chosen = -1) {
  const w = $('strip').clientWidth; if (!w || !asked) return
  const a = new Date(asked.start).getTime(), b = new Date(asked.end).getTime() + 864e5
  const x = t => ((new Date(t).getTime() - a) / (b - a) * w).toFixed(1)
  const fade = Math.max(.12, Math.min(.7, w / 8 / Math.max(rows.length, 1)))
  $('strip').innerHTML = `<path d="M0 33.5H${w}" stroke="var(--line)"/>` + rows.map((r, i) => i === chosen ? '' : `<path d="M${x(r.time)} 12V33" stroke="var(--ink)" opacity="${fade}"/>`).join('') +
    (chosen >= 0 ? `<path d="M${x(rows[chosen].time)} 0V33" stroke="var(--accent)" stroke-width="3"/>` : '')
}

const spot = (deg, r) => { const a = (180 + deg) * Math.PI / 180; return [230 + r * Math.cos(a), 230 - r * Math.sin(a)] }
const line = (a, r1, r2, extra) => { const [x, y] = spot(a, r1), [u, v] = spot(a, r2); return `<path d="M${x} ${y}L${u} ${v}" ${extra}/>` }
const word = (deg, r, t, extra = '') => { const [x, y] = spot(deg, r); return `<text x="${x}" y="${y}" text-anchor="middle" dominant-baseline="central" ${extra}>${t}</text>` }

/* square of nine */
$('levels').onsubmit = e => { e.preventDefault(); busy(e.target, async () => {
  const price = parseFloat($('price').value.replace(/,/g, '')), scale = +$('scale').value
  if (!(price > 0)) { $('error').textContent = 'Enter a price above zero.'; return }
  const r = await api('/api/square?' + new URLSearchParams({ price, scale })), digits = scale === 10000 ? 5 : scale === 100 ? 3 : 2
  const f = n => n === null ? '' : n.toLocaleString('en', { minimumFractionDigits: digits, maximumFractionDigits: digits })
  $('ladder').tBodies[0].replaceChildren(...r.map(x => el('tr', {}, ...[`${x.degrees}°`, f(x.up), f(x.up_distance), f(x.down), f(x.down_distance)].map(t => el('td', { textContent: t })))))
  const at = d => 90 - d, rad = d => 82 + d / 360 * 100
  let g = '<g font-size="13" fill="var(--ink)"><circle cx="230" cy="230" r="222" fill="var(--sheet)" stroke="var(--line)"/>'
  for (let d = 0; d < 360; d += 45) g += line(at(d) + 180, 0, 222, 'stroke="var(--line)"')
  const curve = s => Array.from({ length: 73 }, (_, i) => spot(at(s * i * 5) + 180, rad(i * 5)).map(n => n.toFixed(1)).join(' ')).join('L')
  g += `<path d="M${curve(1)}" fill="none" stroke="var(--accent)" stroke-width="2"/><circle cx="230" cy="230" r="44" fill="var(--sheet)" stroke="var(--line)"/>` + `<text x="230" y="230" text-anchor="middle" dominant-baseline="central" font-size="16" font-weight="600">${f(price)}</text>`
  r.forEach(x => { const [u, v] = spot(at(x.degrees) + 180, rad(x.degrees)); g += `<circle cx="${u}" cy="${v}" r="4" fill="var(--accent)"/>` + word(at(x.degrees) + 180, rad(x.degrees) + (x.degrees % 180 ? 26 : 16), f(x.up), 'stroke="var(--sheet)" stroke-width="5" paint-order="stroke"') })
  $('spiral').innerHTML = g + '</g>'
}) }

/* study */
$('test').onsubmit = e => { e.preventDefault(); busy(e.target, async () => {
  const tools = [...$('picks').querySelectorAll('input:checked')].map(x => x.value)
  if (!tools.length) { $('error').textContent = 'Choose at least one tool to test.'; return }
  const b = birth()
  if (tools.includes('birth-chart') && !b.birth) { $('error').textContent = 'Choose a birth chart under Times first, or untick that tool.'; return }
  const form = new FormData(); form.append('file', $('file').files[0]); form.append('tools', tools); form.append('zone', $('zone').value); form.append('place', $('place').value)
  for (const k in b) form.append(k, b[k])
  $('results').replaceChildren(el('p', { className: 'quiet', textContent: 'Testing. A file with many years of prices can take a minute.' }))
  let r; try { r = await api('/api/study', { method: 'POST', body: form }) } catch (x) { $('results').replaceChildren(); throw x }
  const pct = v => (v * 100).toFixed(1) + '%', cell = (x, k, f) => {
    if (x[k] == null) return el('td', { textContent: 'Too few' })
    return el('td', { className: x[k + '_p'] < .05 ? 'strong' : '', textContent: `${f(x[k])} against ${f(x[k + '_random'])}` })
  }
  const most = Math.max(...r.rows.flatMap(x => [x.turn || 0, x.turn_random || 0])) * 1.08 || 1
  const dots = x => { const d = el('td'); if (x.turn != null) { const u = v => 6 + v / most * 178; d.innerHTML = `<svg class="dots" viewBox="0 0 190 22" aria-hidden="true"><path d="M6 11H184" stroke="var(--line)"/><path d="M${u(x.turn_random)} 4V18" stroke="var(--quiet)" stroke-width="2"/><circle cx="${u(x.turn)}" cy="11" r="5" fill="var(--accent)"/></svg>` } return d }
  const t = el('table', {}, el('thead', {}, el('tr', {}, ...['Tool', 'Events', 'Price turned within 30 minutes', 'Dot is real, line is random', 'Size of the move', 'Reversed after'].map(h => el('th', { textContent: h })))),
    el('tbody', {}, ...r.rows.map(x => el('tr', {}, el('td', { textContent: setup.tools[x.tool] }), el('td', { textContent: x.events.toLocaleString('en') }), cell(x, 'turn', pct), dots(x), cell(x, 'size', v => v.toFixed(2)), cell(x, 'reversed', pct)))))
  $('results').replaceChildren(el('h2', { textContent: r.verdict }), el('p', { className: 'quiet', textContent: `${r.candles.toLocaleString('en')} candles, ${r.start} to ${r.end}. Each cell shows the real times against the random times. Coloured cells beat 95% of the random lists.` }), t)
}) }

/* start */
const day = d => new Date(d.getTime() - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10)
api('/api/setup').then(s => {
  setup = s
  const fill = (id, list) => $(id).replaceChildren(...list.map(([v, t]) => el('option', { value: v, textContent: t })))
  fill('tool', Object.entries(s.tools)); fill('place', Object.keys(s.places).map(p => [p, p])); fill('bornAt', Object.keys(s.places).map(p => [p, p]))
  fill('chart', [['', 'None'], ...Object.keys(s.charts).map(c => [c, c]), ['own', 'Enter my own']]); fill('scale', Object.entries(s.scales).map(([t, v]) => [v, t]))
  $('picks').append(...Object.entries(s.tools).map(([k, t]) => el('label', {}, el('input', { type: 'checkbox', value: k, checked: k !== 'birth-chart' }), t)))
  $('chart').onchange = () => { $('own').hidden = $('chart').value !== 'own' }
  $('tool').onchange = () => { if ($('tool').value === 'birth-chart' && !$('chart').value) $('chart').selectedIndex = 1 }
  const now = new Date(); $('from').value = day(now); $('to').value = day(new Date(now.getTime() + 30 * 864e5))
  $('find').requestSubmit(); $('levels').requestSubmit()
}).catch(() => {})
addEventListener('resize', () => strip([...$('events').tBodies[0].rows].findIndex(r => r.getAttribute('aria-selected') === 'true')))
