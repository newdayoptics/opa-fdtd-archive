'use strict';
const one = sel => document.querySelector(sel);
const all = sel => [...document.querySelectorAll(sel)];
const menu = one('#menu');
const nav = one('#nav');
function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('open', open);
}
menu.onclick = () => setMenu(!nav.classList.contains('open'));
document.addEventListener('click', e => { if (!menu.contains(e.target)) setMenu(false); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && nav.classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});
function highlight() {
  const anchors = all('#nav a');
  const current = anchors.filter(a => one(a.hash).getBoundingClientRect().top <= 180).pop();
  anchors.forEach(a => {
    if (a === current) a.setAttribute('aria-current', 'location');
    else a.removeAttribute('aria-current');
  });
}
window.addEventListener('scroll', highlight, {passive:true});
highlight();

const topics = all('.study');
const query = one('#query');
const expand = one('#expand');
one('.search').hidden = expand.hidden = false;
function expandText() {
  const shown = topics.filter(d => !d.hidden);
  expand.hidden = !shown.length;
  expand.textContent = shown.every(d => d.open) ? 'Collapse all' : 'Expand all';
}
expand.onclick = () => {
  const open = topics.some(d => !d.hidden && !d.open);
  topics.forEach(d => { if (!d.hidden) d.open = open; });
  expandText();
};
topics.forEach(d => d.addEventListener('toggle', expandText));
function filterIndex() {
  const words = query.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  let matches = 0, sections = 0;
  topics.forEach(d => {
    const title = d.querySelector('.study-name').textContent.toLowerCase();
    let found = 0;
    for (const link of d.querySelectorAll('.record')) {
      const text = title + ' ' + link.textContent.toLowerCase();
      link.hidden = words.some(w => !text.includes(w));
      if (!link.hidden) found++;
    }
    d.hidden = !found;
    d.open = !!found && words.length > 0;
    d.querySelector('.count').textContent = found + (found === 1 ? ' table' : ' tables');
    sections += Number(found > 0);
    matches += found;
  });
  one('#total').textContent = sections + (sections === 1 ? ' topic' : ' topics') + ' · ' + matches + (matches === 1 ? ' table' : ' tables');
  one('#empty').hidden = !!matches;
  expandText();
}
query.addEventListener('input', filterIndex);
filterIndex();

const copy = one('#copy-btn');
let timer;
copy.hidden = false;
copy.onclick = async () => {
  const el = one('#commands');
  let label;
  try {
    await navigator.clipboard.writeText(el.textContent);
    label = 'Copied';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(el);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    label = 'Selected · copy manually';
  }
  one('#copy-label').textContent = label;
  clearTimeout(timer);
  timer = setTimeout(() => one('#copy-label').textContent = 'Copy commands', 3000);
};

const data = JSON.parse(one('#data').textContent);
const tabs = all('.plot-nav button');
const svg = one('#plot');
const tip = one('#tip');
const slider = one('#sample');
const colors = ['#154fdc','#bd501d'];
const fmt = (n, digits=2) => n.toFixed(digits).replace('-', '−');
let active = 0, chart, X, Y, W, H;
const ns = 'http://www.w3.org/2000/svg';
function draw(tag, attrs, content='', parent=svg) {
  const node = document.createElementNS(ns, tag);
  for (const [attr, val] of Object.entries(attrs)) node.setAttribute(attr, val);
  if (content) node.textContent = content;
  parent.appendChild(node);
  return node;
}
function render() {
  tip.hidden = true;
  const {series, names, xs, ys, unit, xname} = chart;
  svg.replaceChildren();
  W = svg.clientWidth;
  H = svg.clientHeight;
  const small = W < 490;
  const left = active === 3 || active === 2 ? 45 : 39;
  const right = W - 17;
  const top = 16, baseline = H - 53;
  X = n => left + (n - xs[0]) * (right - left) / (xs.at(-1) - xs[0]);
  Y = n => top + (ys.at(-1) - n) * (baseline - top) / (ys.at(-1) - ys[0]);
  const gradient = draw('linearGradient',{id:'wash',x1:'0%',y1:'0%',x2:'0%',y2:'100%'},'',draw('defs',{}));
  draw('stop',{offset:0,'stop-color':colors[0],'stop-opacity':.16},'',gradient);
  draw('stop',{offset:1,'stop-color':colors[0],'stop-opacity':.009},'',gradient);
  ys.forEach(v => {
    draw('line',{x1:left,x2:right,y1:Y(v),y2:Y(v),stroke:'#dce5f1'});
    draw('text',{x:left-9,y:Y(v)+4,'text-anchor':'end'},String(v).replace('-','−') + unit);
  });
  xs.forEach((v,i) => {
    if (small && xs.length > 5 && i%2) return;
    draw('text',{x:X(v),y:baseline+22,'text-anchor':'middle'},String(v).replace('-','−'));
  });
  draw('text',{x:(left+right)/2,y:H-5,'text-anchor':'middle'},xname);
  names.forEach((name,i) => {
    const color = colors[i];
    const path = series.map((r,j) => (j?'L':'M')+X(r[0]).toFixed(2)+' '+Y(r[i+1]).toFixed(2)).join(' ');
    if (names.length === 1) draw('path',{d:path+' L'+X(series.at(-1)[0])+' '+baseline+' L'+X(series[0][0])+' '+baseline+' Z',fill:'url(#wash)'});
    draw('path',{d:path,fill:'none',stroke:color,'stroke-width':active===3?2:2.6,'stroke-linejoin':'round','stroke-dasharray':i?'7 5':'none'});
    if (series.length < 50) for (const r of series) {
      const x = X(r[0]), y = Y(r[i+1]);
      const opts = {stroke:'#fff',fill:color,'stroke-width':1.4};
      if (i) draw('rect',{...opts,x:x-4.4,y:y-4.4,width:8.8,height:8.8,rx:1});
      else draw('circle',{...opts,cx:x,cy:y,r:4.7});
    }
  });
  draw('line',{id:'guide',y1:top,y2:baseline,stroke:'#6a8abf','stroke-dasharray':'3 4'});
  names.forEach((_,i)=>draw('circle',{id:'selected'+i,r:i?4:6,fill:colors[i],stroke:'white','stroke-width':1.8}));
  inspect(Number(slider.value));
}
function inspect(k, hover=false) {
  const {series,names,unit,xunit} = chart;
  const r = series[k];
  slider.value = k;
  const x = X(r[0]);
  const guide = one('#guide');
  guide.setAttribute('x1',x);
  guide.setAttribute('x2',x);
  const units = fmt(r[0],active===3?4:0)+xunit;
  const values = names.map((name,i)=>{
    const point = one('#selected'+i);
    point.setAttribute('cx',x);
    point.setAttribute('cy',Y(r[i+1]));
    return fmt(r[i+1],active===2?3:2)+unit;
  });
  const label = [units,...values.map((s,i)=>names[i]+'  '+s)].join('\n');
  one('#values').textContent = units+'  ·  '+values.join(' / ');
  slider.setAttribute('aria-valuetext',label);
  tip.hidden = !hover;
  if (hover) {
    tip.textContent = label;
    const pos = x + tip.offsetWidth + 15 > W ? x - tip.offsetWidth - 15 : x + 15;
    tip.style.left = Math.max(0,pos)+'px';
    tip.style.top = Math.min(H-tip.offsetHeight-35,Math.max(2,Y(r[1])-35))+'px';
  }
}
function choose(i) {
  active = i;
  chart = data[i];
  tabs.forEach((btn,j)=>btn.setAttribute('aria-pressed',String(j===i)));
  slider.max = chart.series.length-1;
  slider.value = chart.focus;
  one('#source-date').textContent = chart.date;
  one('#plot-title').textContent = chart.title;
  one('#plot-text').textContent = chart.body;
  one('#plot-link').href = chart.source;
  const legend = one('#legend');
  legend.replaceChildren();
  chart.names.forEach((name,j) => {
    const entry = document.createElement('span');
    const chip = document.createElement('i');
    chip.style.backgroundColor = colors[j];
    entry.append(chip, name);
    legend.append(entry);
  });
  render();
}
tabs.forEach(btn => btn.onclick = () => choose(Number(btn.dataset.i)));
slider.oninput = () => inspect(Number(slider.value));
function follow(e) {
  const x = e.clientX - svg.getBoundingClientRect().left;
  const k = chart.series.reduce((best, r, j) => Math.abs(x-X(r[0]))<Math.abs(x-X(chart.series[best][0]))?j:best,0);
  inspect(k,e.pointerType!=='touch');
}
svg.addEventListener('pointermove',follow);
svg.addEventListener('pointerdown',follow);
svg.addEventListener('pointerleave',()=>{tip.hidden=true;});
one('.plot-nav').hidden = one('.plot-panel').hidden = false;
choose(0);
new ResizeObserver(render).observe(svg);
