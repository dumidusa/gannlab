/* The astrology chart. Every symbol is drawn here as a line on a 24 by 24 grid, so it
   looks the same on every computer and never turns into an emoji. */
const ring = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0`
const SIGN = [
  ['Aries', 'M12 21V9.5M12 9.5C12 2.5 4 2 4 7.4C4 9.4 5.2 10.8 7 10.8M12 9.5C12 2.5 20 2 20 7.4C20 9.4 18.8 10.8 17 10.8'],
  ['Taurus', ring(12, 15.3, 5.7) + 'M4.5 3C5.8 8 8.8 9.6 12 9.6C15.2 9.6 18.2 8 19.5 3'],
  ['Gemini', 'M5 3.5C9 6 15 6 19 3.5M5 20.5C9 18 15 18 19 20.5M9 5.3V18.7M15 5.3V18.7'],
  ['Cancer', ring(7, 9.7, 2.8) + ring(17, 14.3, 2.8) + 'M4.2 9.7C5 4.6 14 3.6 20 7.6M19.8 14.3C19 19.4 10 20.4 4 16.4'],
  ['Leo', ring(6.8, 14.4, 2.9) + 'M9 12.5C7.4 9.4 6.8 3.5 12 3.5C17.4 3.5 17 8.6 15.2 12.4C13.6 16 13.4 20.5 16.8 20.5C18.6 20.5 19.6 19.4 19.8 17.8'],
  ['Virgo', 'M3 5C4.7 5 5.3 6 5.3 8V18M5.3 8.2C5.3 4.6 10 4.6 10 8.2V18M10 8.2C10 4.6 14.7 4.6 14.7 8.2V16C14.7 19 16.4 21 19.6 21.4M14.7 11C16 7.8 20.4 8.4 20 12.4C19.6 16.4 15.6 19.4 12 21'],
  ['Libra', 'M4 20H20M4 15.6H9.4C6.8 13.8 6 11.2 6.6 9C7.3 6.2 9.6 4.6 12 4.6C14.4 4.6 16.7 6.2 17.4 9C18 11.2 17.2 13.8 14.6 15.6H20'],
  ['Scorpio', 'M3 5C4.7 5 5.3 6 5.3 8V18M5.3 8.2C5.3 4.6 10 4.6 10 8.2V18M10 8.2C10 4.6 14.7 4.6 14.7 8.2V16.6C14.7 19.6 17 20.4 21 18.4M18.2 16.2L21.2 18.3L19.4 21.4'],
  ['Sagittarius', 'M4.5 19.5L19.5 4.5M11.5 4.5H19.5V12.5M6.4 10.4L13.6 17.6'],
  ['Capricorn', 'M3.6 5C6 5 6.8 6.8 6.8 9.4V16.4M6.8 9.6C7 4.4 13 4 13 9.4V16C13 19.4 11.6 21 9 21.2' + ring(16.4, 15.4, 3.4)],
  ['Aquarius', 'M3 10.4L7 6.8L10 10.4L14 6.8L17 10.4L21 6.8M3 17.4L7 13.8L10 17.4L14 13.8L17 17.4L21 13.8'],
  ['Pisces', 'M5.6 3.5C9.8 8 9.8 16 5.6 20.5M18.4 3.5C14.2 8 14.2 16 18.4 20.5M4.4 12H19.6'],
]
const NODE = ring(6.4, 17.8, 2.5) + ring(17.6, 17.8, 2.5) + 'M7.8 15.7C5 12.8 4.4 10.4 5 8C5.9 4.7 8.8 3 12 3C15.2 3 18.1 4.7 19 8C19.6 10.4 19 12.8 16.2 15.7'
const PLANET = {
  Sun: ring(12, 12, 8.4) + 'M12 12h.01',
  Moon: 'M8 3.4A8.9 8.9 0 1 1 8 20.6A10.6 10.6 0 0 0 8 3.4Z',
  Mercury: ring(12, 10.6, 4.5) + 'M12 15.1V22M8.6 18.7H15.4M7 1.8C7.4 4.8 9.4 6.1 12 6.1C14.6 6.1 16.6 4.8 17 1.8',
  Venus: ring(12, 8.2, 5.6) + 'M12 13.8V22M8 18H16',
  Mars: ring(9.8, 14.2, 6.2) + 'M14.2 9.8L20.4 3.6M14.8 3.6H20.4V9.2',
  Jupiter: 'M4.6 7.4C5 2.4 11.6 2.2 11.6 7.8C11.6 11.8 8.4 14.6 4.4 16.2H20M16 3.4V21.6',
  Saturn: 'M8 2.4V17M4.6 5.8H12M8 12.4C9.6 8.6 15.8 8.6 16 13C16.2 16.2 13 17.4 13.2 20C13.4 22 15.8 22.2 17.2 20.4',
  Uranus: 'M6 2.6V12.6M18 2.6V12.6M6 7.6H18M12 2.6V16' + ring(12, 18.7, 2.7),
  Neptune: 'M4.8 3.4V7.4C4.8 12.2 8 14.4 12 14.4C16 14.4 19.2 12.2 19.2 7.4V3.4M12 2.6V21.6M8.4 18.2H15.6M3 5.4L4.8 3L6.6 5.4M17.4 5.4L19.2 3L21 5.4M10.2 4.8L12 2.4L13.8 4.8',
  Pluto: 'M7 21.4V3H12.6C18.4 3 18.4 12.4 12.6 12.4H7M7 21.4H17.4',
  'North Node': NODE,
  'South Node': NODE,
}
const ELEMENT = ['#b0492f', '#5c7440', '#97711a', '#33688a']   // fire, earth, air, water
const ASPECT = [[0, 'joined', 6], [60, 'soft', 4], [90, 'hard', 6], [120, 'soft', 6], [180, 'hard', 6]]
const TONE = { hard: '#b0492f', soft: '#33688a', joined: '#6b4a63', other: '#5c7440' }

const mark = (path, x, y, size, color, width, flip) =>
  `<path d="${path}" transform="translate(${x} ${y})${flip ? ' rotate(180)' : ''} scale(${size / 24}) translate(-12 -12)" fill="none" stroke="${color}" stroke-width="${width * 24 / size}" stroke-linecap="round" stroke-linejoin="round"/>`
const gapOf = (a, b) => Math.abs(((a - b) % 360 + 540) % 360 - 180)
const inSign = d => { const m = Math.floor((d % 30) * 60 + 1e-6); return [Math.floor(m / 60), String(m % 60).padStart(2, '0')] }

/* Push labels apart where planets stand close together, and keep their order. */
function spread(list, room) {
  const s = list.map(([name, deg]) => ({ name, deg, at: deg })).sort((a, b) => a.deg - b.deg)
  for (let n = 0; n < 200; n++) s.forEach((p, i) => {
    const q = s[(i + 1) % s.length]
    const free = q.at - p.at + (i === s.length - 1 ? 360 : 0)
    if (free < room) { p.at -= (room - free) / 2; q.at += (room - free) / 2 }
  })
  return s
}

function drawChart(sky, event) {
  const now = sky.now, born = sky.birth, frame = born || now   // with a birth chart, its houses hold still
  const turn = frame.houses[0], C = 330
  const at = (deg, r) => { const a = (180 + deg - turn) * Math.PI / 180; return [C + r * Math.cos(a), C - r * Math.sin(a)] }
  const line = (deg, r1, r2, extra) => `<path d="M${at(deg, r1)}L${at(deg, r2)}" ${extra}/>`
  const circle = (r, extra = '') => `<circle cx="${C}" cy="${C}" r="${r}" fill="none" stroke="#8d9698" ${extra}/>`
  const text = (deg, r, t, size, extra = '') => { const [x, y] = at(deg, r); return `<text x="${x}" y="${y}" font-size="${size}" text-anchor="middle" dominant-baseline="central" ${extra}>${t}</text>` }
  const OUT = 300, BAND = 258, MID = 192, HOUSE = born ? 132 : 146, CORE = HOUSE - 20
  let g = `<circle cx="${C}" cy="${C}" r="${OUT}" fill="#fff"/>`

  SIGN.forEach(([name, path], i) => {
    const color = ELEMENT[i % 4], a = at(i * 30, OUT), b = at(i * 30 + 30, OUT), c = at(i * 30 + 30, BAND), d = at(i * 30, BAND)
    g += `<path d="M${a}A${OUT} ${OUT} 0 0 0 ${b}L${c}A${BAND} ${BAND} 0 0 1 ${d}Z" fill="${color}" fill-opacity=".1" stroke="#8d9698"/>`
    const [x, y] = at(i * 30 + 15, (OUT + BAND) / 2)
    g += `<g><title>${name}</title>${mark(path, x, y, 27, color, 2.2)}</g>`
  })
  for (let d = 0; d < 360; d++) g += line(d, BAND, BAND - (d % 10 === 0 ? 10 : d % 5 === 0 ? 7 : 4), 'stroke="#8d9698" stroke-width=".8"')

  frame.houses.forEach((cusp, i) => {
    const axis = i % 3 === 0, next = frame.houses[(i + 1) % 12]
    g += line(cusp, CORE, axis ? OUT + 6 : BAND, axis ? 'stroke="var(--ink)" stroke-width="2"' : 'stroke="#c3cacb"')
    g += text(cusp + ((next - cusp + 360) % 360) / 2, (HOUSE + CORE) / 2, i + 1, 12, 'fill="var(--quiet)"')
    if (axis) g += text(cusp, OUT + 18, ['AC', 'IC', 'DC', 'MC'][i / 3], 15, 'font-weight="700" fill="var(--ink)"')
  })
  g += circle(HOUSE, 'stroke-width=".8"') + circle(CORE) + (born ? circle(MID) : '')

  /* aspect lines in the middle */
  const place = name => {
    if (!name) return null
    const inner = name.startsWith('birth '), key = inner ? name.slice(6) : name, from = inner ? born : now
    if (!from) return null
    return key === 'Ascendant' ? from.houses[0] : key === 'Midheaven' ? from.houses[9] : from.bodies[key]?.lon
  }
  const first = Object.entries(now.bodies), second = born ? Object.entries(born.bodies) : first
  const real = ([n]) => !n.includes('Node')
  first.filter(real).forEach(([n, a]) => second.filter(real).forEach(([m, b]) => {
    if (!born && n >= m) return
    for (const [angle, tone, orb] of ASPECT) {
      const off = Math.abs(gapOf(a.lon, b.lon) - angle), most = born ? 1.5 : orb
      if (angle && off < most) g += `<path d="M${at(a.lon, CORE)}L${at(b.lon, CORE)}" stroke="${TONE[tone]}" stroke-width="${1.7 - off / most}" opacity="${(.75 - .45 * off / most).toFixed(2)}"/>`
    }
  }))
  const p = place(event.body), q = place(event.other)
  if (p != null && q != null) {
    const angle = Math.round(gapOf(p, q)), tone = (ASPECT.find(x => x[0] === angle) || [0, 'other'])[1]
    g += `<path d="M${at(p, CORE)}L${at(q, CORE)}" stroke="${TONE[tone]}" stroke-width="4" stroke-linecap="round"/>`
    for (const d of [p, q]) { const [x, y] = at(d, CORE); g += `<circle cx="${x}" cy="${y}" r="4.5" fill="${TONE[tone]}"/>` }
  }

  /* planets, with their degree and minute */
  const planets = (chart, edge, r, size, room, prefix, step) => spread(Object.entries(chart.bodies).map(([k, v]) => [k, v.lon]), room).forEach(({ name, deg, at: spot }) => {
    const hot = [event.body, event.other].includes(prefix + name), color = hot ? 'var(--accent)' : 'var(--ink)', [x, y] = at(spot, r), [d, m] = inSign(deg)
    const bold = hot ? 'font-weight="700"' : ''
    if (hot) g += `<circle cx="${x}" cy="${y}" r="${size * .72}" fill="var(--tint)"/>`
    g += `<path d="M${at(deg, edge)}L${at(deg, edge - 8)}L${at(spot, r + size * .66)}" fill="none" stroke="${color}" stroke-width="${hot ? 1.8 : 1}" opacity="${hot ? 1 : .6}"/>`
    g += `<g><title>${name} ${d}° ${m}' ${SIGN[Math.floor(deg / 30)][0]}${chart.bodies[name].back ? ', retrograde' : ''}</title>${hot ? '' : mark(PLANET[name], x, y, size, '#fff', 8, name === 'South Node')}${mark(PLANET[name], x, y, size, color, hot ? 2.5 : 2, name === 'South Node')}</g>`
    // Text is wide, not tall, so it needs more room on the left and right of the wheel.
    const wide = Math.abs(Math.cos((spot - turn) * Math.PI / 180)), halo = 'stroke="#fff" stroke-width="4" paint-order="stroke"'
    const back = chart.bodies[name].back && !name.includes('Node') ? '<tspan fill="#b0492f" font-weight="700"> R</tspan>' : ''
    g += text(spot, r - step - wide * 4, d + '°' + (born ? back : ''), 13, `fill="${color}" ${bold} ${halo}`)
    if (!born) g += text(spot, r - step - 16 - wide * 11, m + "'" + back, 11, `fill="var(--quiet)" ${halo}`)
  })
  planets(now, BAND, born ? 228 : 222, 23, 7.4, '', born ? 21 : 24)
  if (born) planets(born, MID, 168, 19, 8.6, 'birth ', 19)
  $('wheel').innerHTML = g

  /* the same positions as a list */
  const list = (chart, title) => (title ? `<h3>${title}</h3>` : '') + [...Object.entries(chart.bodies), ['Ascendant', { lon: chart.houses[0] }], ['Midheaven', { lon: chart.houses[9] }]].map(([name, b]) => {
    const [d, m] = inSign(b.lon), i = Math.floor(b.lon / 30)
    const icon = PLANET[name] ? `<svg viewBox="0 0 24 24" aria-hidden="true">${mark(PLANET[name], 12, 12, 22, 'var(--ink)', 1.9, name === 'South Node')}</svg>` : `<b>${name === 'Ascendant' ? 'AC' : 'MC'}</b>`
    return `<div>${icon}<span>${name}${b.back && !name.includes('Node') ? ' <b style="color:#b0492f">R</b>' : ''}</span><span>${d}° ${m}'</span><svg viewBox="0 0 24 24" role="img" aria-label="${SIGN[i][0]}">${mark(SIGN[i][1], 12, 12, 22, ELEMENT[i % 4], 2)}</svg></div>`
  }).join('')
  $('positions').innerHTML = born ? list(now, 'Outer ring: this moment') + list(born, 'Inner ring: birth chart') : list(now)
}
