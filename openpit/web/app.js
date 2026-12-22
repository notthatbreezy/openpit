const $ = id => document.getElementById(id);
const view = new URLSearchParams(location.search).get('view');
const single = ['hsi', 'cdu'].includes(view);
document.querySelector('[data-view="' + (single ? view : 'panel') + '"]').setAttribute('aria-current', 'page');

const svgNS = 'http://www.w3.org/2000/svg';
function element(parent, tag, attrs) {
  const node = document.createElementNS(svgNS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  parent.append(node);
  return node;
}
for (let i = 0; i < 360; i += 5) {
  const g = element($('compass'), 'g', {transform: 'rotate(' + i + ')'});
  element(g, 'path', {d: 'M0-178V' + (i % 10 ? -170 : -162), stroke: '#e7ebdf',
                      'stroke-width': i % 10 ? 1.8 : 3});
  if (i % 30 === 0) {
    const label = element(g, 'text', {x: 0, y: -133, 'font-weight': 650,
                          'font-size': 25, 'text-anchor': 'middle', fill: '#f6f3df'});
    label.textContent = i % 90 ? i / 10 : 'NESW'[i / 90];
  }
  if (i && i % 45 === 0) {
    element($('fixed'), 'path', {d: 'M0-197V-183', transform: 'rotate(' + i + ')',
            stroke: '#e8eae1', 'stroke-width': 4});
  }
}

const statuses = {
  demo: ['Simulated', 'Demo flight · Drag heading to pause the turn.'],
  live: ['DCS-BIOS', 'Local feed · Experimental HSI. Compare against the cockpit.'],
  disconnected: ['No DCS link', 'Waiting for DCS-BIOS on this PC. Retrying automatically.'],
  waiting: ['Waiting', 'Start an A-10C or A-10C II mission.'],
  'wrong-aircraft': ['Other aircraft', 'Load an A-10C or A-10C II to use these instruments.'],
  syncing: ['Syncing', 'Waiting for the first heading update.'],
  stale: ['Stale data', 'Updates stopped. Check the mission, pause state and DCS-BIOS.'],
  offline: ['Server offline', 'Start the local OpenPit server. Retrying automatically.'],
};
function rotate(id, angle) {
  $(id).setAttribute('transform', 'rotate(' + angle + ')');
}
function degrees(n) {
  return n == null ? '—' : String((Math.round(n) + 360) % 360).padStart(3, '0') + '°';
}
function draw(data) {
  const {heading, bug, course, bearing, deviation, status} = data;
  const demo = status === 'demo';
  if (document.body.dataset.state !== status) {
    document.body.dataset.state = status;
    [$('status').textContent, $('hint').textContent] = statuses[status];
    $('demo').hidden = !demo;
    $('pageName').textContent = demo ? 'Sample · NAV' : 'Display repeater';
  }
  const valid = heading != null && !data.off;
  const angle = valid ? heading : 0;
  rotate('compass', -angle);
  $('flag').hidden = valid;
  $('flag').textContent = data.off ? 'POWER OFF' : 'NO DATA';
  for (const [id, value] of [['bug', bug], ['course', course], ['bearing', bearing]]) {
    const show = valid && value != null && !(id === 'bearing' && data.bearingFlag);
    $(id).style.visibility = show ? 'visible' : 'hidden';
    if (show) rotate(id, value - angle);
  }
  $('bar').style.visibility = valid && course != null && deviation != null ? 'visible' : 'hidden';
  $('bar').setAttribute('transform', 'translate(' + (deviation || 0) * 54 + ' 0)');
  for (const [id, value] of [['hdg', heading], ['crs', course], ['sel', bug]]) {
    $(id).textContent = valid ? degrees(value) : '—';
  }
  const lines = data.lines || [];
  $('lcd').textContent = lines.map(row => row.slice(0, 24)).join('\n');
}

// A free-running bench demo. Real aircraft data always replaces the whole state.
let heading = 320, moving = true, last = 0;
function simulate(t) {
  if (moving) heading = (heading + Math.min(t - last, 200) * 0.002) % 360;
  last = t;
  $('heading').value = Math.round(heading) % 360;
  const course = Number($('crsInput').value);
  const bug = Number($('bugInput').value);
  const deviation = Math.sin((heading - course) * Math.PI / 180);
  const lines = [
    '   NAVIGATION       1/1',
    '------------------------',
    'WAYPOINT             03',
    '        STONE RIDGE',
    '',
    'HDG ' + degrees(heading) + '       CRS ' + degrees(course),
    'BRG 348°       RNG 24.6',
    'ALT  6200 FT    GS  241',
    '',
    '<STEER             NAV>',
  ];
  draw({heading, bug, course, deviation, bearing: 348, lines, status: 'demo'});
  requestAnimationFrame(simulate);
}
function play(on) {
  moving = on;
  $('pause').textContent = moving ? 'Pause' : 'Resume';
}
$('pause').onclick = () => play(!moving);
$('heading').oninput = () => {
  heading = Number($('heading').value);
  play(false);
};

async function poll() {
  let data;
  try {
    const response = await fetch('/state', {signal: AbortSignal.timeout(2000)});
    if (!response.ok) throw Error('Server unavailable');
    data = await response.json();
  } catch {
    data = {status: 'offline'};
  }
  if (data.status === 'demo') {
    requestAnimationFrame(simulate);
    return;
  }
  draw(data);
  setTimeout(poll, data.status === 'live' ? 50 : 650);
}

function configurePanel() {
  document.body.classList.add('single');
  $(view === 'hsi' ? 'cdu' : 'hsi').hidden = true;
  $('cal').hidden = false;
  const key = 'openpit.placement.' + view;
  const panel = $(view);
  const initial = {x: 50, y: 50, size: 75};
  let pos = {...initial};
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (saved && Object.keys(pos).every(k => Number.isFinite(saved[k]))) pos = saved;
  } catch { /* Storage may be unavailable in private browsing. */ }
  function place(save) {
    $('scale').value = pos.size;
    panel.style.left = pos.x + '%';
    panel.style.top = pos.y + '%';
    panel.style.width = pos.size + 'vmin';
    if (save) {
      try { localStorage.setItem(key, JSON.stringify(pos)); } catch { /* Session only. */ }
    }
  }
  place(false);
  let drag;
  panel.onpointerdown = e => {
    drag = {x: e.clientX, y: e.clientY, start: {...pos}};
    panel.setPointerCapture(e.pointerId);
  };
  panel.onpointermove = e => {
    if (!drag) return;
    for (const [axis, delta, span] of [['x', e.clientX - drag.x, innerWidth],
                                      ['y', e.clientY - drag.y, innerHeight]]) {
      pos[axis] = Math.max(0, Math.min(100, drag.start[axis] + delta / span * 100));
    }
    place(false);
  };
  panel.onlostpointercapture = () => { drag = null; place(true); };
  $('scale').oninput = () => { pos.size = Number($('scale').value); place(true); };
  $('reset').onclick = () => { pos = {...initial}; place(true); };
  const toggle = () => document.body.classList.toggle('clean');
  $('mask').onclick = toggle;
  document.addEventListener('keydown', e => {
    if (e.key.toLowerCase() === 'h' && !e.ctrlKey && !e.metaKey) toggle();
  });
  document.body.ondblclick = () => document.body.classList.remove('clean');
}
$('full').onclick = async () => {
  if (document.fullscreenElement) await document.exitFullscreen();
  else await document.documentElement.requestFullscreen();
};
if (single) configurePanel();
poll();
