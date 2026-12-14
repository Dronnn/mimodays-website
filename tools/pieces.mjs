// The home page's pictures: photos and app screens cut out by hand, as transparent WebP.
//   node tools/pieces.mjs <folder with the stills> <folder with the app screens> [name …]
// Uses headless Chrome only (nothing to install). The outlines are the app's own (its DesignSystem).
import { spawn } from 'node:child_process';
import { writeFileSync, mkdtempSync, existsSync, unlinkSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const out = join(dirname(fileURLToPath(import.meta.url)), '..', 'public', 'assets', 'home');
const [stills, screens, ...only] = process.argv.slice(2);
// crop: x, y, width, height as parts of the picture; w: width in pixels; h follows the crop.
// selfie: picture, its width and its gap from the right edge as parts of the piece, the top of the crop.
const P = {
  dog: { src: 'R02-dog.jpg', crop: [.22, .22, .6, .5], w: 300, selfie: ['F02-park.jpg', .34, .05, .2], seed: 4 },
  coffee: { src: 'R01-coffee.jpg', crop: [0, .42, 1, .37], w: 520, selfie: ['F01-morning.jpg', 0.22, 0.035, 0.12], seed: 7 },
  cake: { src: 'birthday.jpg', crop: [.06, .28, .9, .66], w: 380, seed: 5 },
  hike: { src: 'hike-a.jpg', crop: [.02, .22, .96, .55], w: 420, seed: 9 },
  rain: { src: 'R04-rain.jpg', crop: [.05, .25, .9, .7], w: 330, selfie: ['F03-cafe.jpg', 0.38, 0.05, 0.14], seed: 13 },
  cat: { src: 'cat-window.jpg', crop: [.08, .12, .84, .5], w: 420, seed: 3 },
  baking: { src: 'R05-baking.jpg', crop: [0, .12, 1, .7], w: 420, seed: 15 },
  sea: { src: 'R07-sea.jpg', crop: [0, .18, 1, .4], w: 460, selfie: ['F05-beach.jpg', 0.22, 0.035, 0.12], seed: 21 },
  snowdog: { src: 'snow-dog.jpg', crop: [.12, .22, .78, .6], w: 300, seed: 11 },
  snow: { src: 'R06-snow.jpg', crop: [0, .2, 1, .62], w: 330, selfie: ['F04-snow.jpg', 0.35, 0.05, 0.16], seed: 17 },
  blossom: { src: 'R08-blossom.jpg', crop: [0, .22, 1, .62], w: 330, selfie: ['selfie-blossom.jpg', 0.35, 0.05, 0.1], seed: 19 },
  dinner: { src: 'R10-dinner.jpg', crop: [0, .2, 1, .62], w: 330, seed: 23 },
  train: { src: 'R11-train.jpg', crop: [0, .3, 1, .4], w: 420, seed: 25 },
  market: { src: 'R03-market.jpg', crop: [0, .06, 1, .66], w: 360, seed: 27 },
  picnic: { src: 'picnic.jpg', crop: [0, .22, 1, .6], w: 360, seed: 29 },
};
// App screens, whole, with the Dynamic Island; the same outline, so one can fade into another.
const S = { calendar: 'calendar-full.png', mosaic: 'mosaic.png', map: 'europe', vault: 'vault.png', editor: 'editor-2.png' };
// Plain pictures (no frame, no transparency): posters, timeline clips, the strip of looks.
const C = {
  'clip-snow': ['R06-snow.jpg', .3], 'clip-blossom': ['R08-blossom.jpg', .38], 'clip-train': ['R11-train.jpg', .38], 'clip-cake': ['birthday.jpg', .5],
  'clip-market': ['R03-market.jpg', .4], 'clip-dog': ['R02-dog.jpg', .34], 'clip-hike': ['hike-a.jpg', .3], 'clip-coffee': ['R01-coffee.jpg', .52],
  'clip-rain': ['R04-rain.jpg', .35], 'clip-baking': ['R05-baking.jpg', .48], 'clip-sea': ['R07-sea.jpg', .28],
};

// The Map screen over Europe: europe.png is Apple's map (MapKit, muted, 402 x 450 points), put into the app's own
// screenshot; the pins are drawn as the app's markers. x and y are points on the map; n is how many moments are there.
const PINS = [['cat-window.jpg', 58, 62, .3], ['R06-snow.jpg', 283, 56, .34], ['R04-rain.jpg', 176, 128, .42], ['R02-dog.jpg', 290, 138, .34, 3], ['R01-coffee.jpg', 122, 214, .5, 4],
  ['R11-train.jpg', 338, 232, .38], ['hike-a.jpg', 222, 262, .3, 2], ['R07-sea.jpg', 120, 352, .3], ['R10-dinner.jpg', 282, 346, .42]];
const RECENT = [['Berlin', 3, 62, 378], ['Vienna', 1, 441, 752], ['Barcelona', 1, 821, 1128]];

// Parts of app screens for the feature cards: x, y, width, height as parts of the screen; the width in pixels.
const K = { 'crop-calendar': ['calendar-full.png', [.03, .405, .94, .262], 640], 'crop-map': ['europe', [0, .352, 1, .245], 640] };
// First frames left by tools/clips.swift (hero.jpg …), as light posters.
const F = ['hero', 'year', 'camera', 'dog'];

const page = `<script>
// The app's own outlines (DesignSystem): MemoryCardOutline for photos, CardSelfieBlob for the selfie window, HandCutCard for the phone.
const E={top:[1.29,3.25,1.48,5.33,3.8,1.58,3.02,6.34,3.16,2.41,2.04,3.72,0,1.29],right:[.48,5.13,.69,1.12,4.13,.8,.71,2.34,3.16,1.53,4.3,3.04,2.38,.67,1.8,5.39,1.38,.13],bottom:[5.73,6.58,5.91,3.47,3.27,3.78,1.84,3.64,3.9,4.18,2.96,4.01,0],left:[1.94,1.54,4.23,4.28,4.41,1.27,2.42,.76,.15,3.23,.45,4.87,2.79,2.54,3.21,4.92,1.73,.1]};
const card=(w,h,turn=0)=>{const k=1.9,r=15*k,sp=25.2*k,p=new Path2D(),names=['top','right','bottom','left'];
  const edge=(x0,y0,x1,y1,nx,ny,o)=>{const n=Math.max(2,Math.round(Math.hypot(x1-x0,y1-y0)/sp));return Array.from({length:n+1},(_,i)=>{const t=i/n,d=o[(i+turn)%o.length]*k;return[x0+(x1-x0)*t+nx*d,y0+(y1-y0)*t+ny*d]})};
  const e=[edge(r,0,w-r,0,0,1,E.top),edge(w,r,w,h-r,-1,0,E.right),edge(w-r,h,r,h,0,-1,E.bottom),edge(0,h-r,0,r,1,0,E.left)],b=2.5*k,c=[[w-b,b],[w-b,h-b],[b,h-b],[b,b]];
  p.moveTo(...e[0][0]);e.forEach((q,i)=>{for(let j=1;j<q.length;j++){const a=q[Math.max(j-2,0)],s=q[j-1],z=q[j],f=q[Math.min(j+1,q.length-1)];p.bezierCurveTo(s[0]+(z[0]-a[0])/6,s[1]+(z[1]-a[1])/6,z[0]-(f[0]-s[0])/6,z[1]-(f[1]-s[1])/6,...z)}p.quadraticCurveTo(...c[i],...e[(i+1)%4][0])});p.closePath();return p};
const SELFIE=[[0.1796,0.0057],[0.2436,0.0,0.3847,0.0032,0.4872,0.009],[0.5898,0.0147,0.7325,0.0325,0.7948,0.0405],[0.8572,0.0484,0.8407,0.0484,0.8612,0.0568],[0.8817,0.0652,0.9021,0.0761,0.9178,0.0911],[0.9334,0.106,0.9468,0.0981,0.9549,0.1464],[0.963,0.1947,0.9646,0.3028,0.9664,0.3809],[0.9681,0.4591,0.96,0.5373,0.9652,0.6154],[0.9706,0.6936,0.996,0.7972,0.9981,0.8499],[1.0,0.9027,0.9936,0.9084,0.9773,0.9321],[0.961,0.9558,0.9306,0.9852,0.9001,0.9922],[0.8697,0.999,0.8636,0.9744,0.7948,0.9737],[0.726,0.973,0.5898,0.9835,0.4872,0.9877],[0.3847,0.9918,0.2467,1.0,0.1796,0.9983],[0.1126,0.9966,0.1123,0.9901,0.0851,0.9775],[0.058,0.9651,0.0305,0.9444,0.0169,0.9232],[0.0034,0.9019,0.0062,0.9013,0.004,0.8499],[0.0018,0.7986,0.0,0.6936,0.004,0.6154],[0.008,0.5373,0.0244,0.4591,0.0281,0.3809],[0.0318,0.3028,0.0221,0.1951,0.026,0.1464],[0.0299,0.0977,0.0389,0.106,0.0518,0.0888],[0.0646,0.0716,0.0819,0.0571,0.1033,0.0433],[0.1246,0.0294,0.1157,0.0114,0.1796,0.0057]];
const selfieBlob=(w,h)=>{const p=new Path2D();SELFIE.forEach((v,i)=>{const q=v.map((n,j)=>n*(j%2?h:w));i?p.bezierCurveTo(...q):p.moveTo(...q)});p.closePath();return p};
const handCut=(w,h,radius,wob,ph)=>{const pts=[];let walked=0;const off=d=>wob*(.65*Math.sin(d/(61*1.6)+ph[0])+.35*Math.sin(d/(19*1.6)+ph[1]));const add=(x,y,nx,ny)=>{const o=off(walked);pts.push([x+nx*o,y+ny*o])};
  const edge=(x0,y0,x1,y1,nx,ny)=>{const l=Math.hypot(x1-x0,y1-y0),n=Math.max(1,Math.floor(l/22));for(let i=0;i<n;i++){add(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,nx,ny);walked+=l/n}};
  const corner=(cx,cy,r,a0)=>{const n=Math.max(3,Math.floor(r*Math.PI/2/11));for(let i=0;i<n;i++){const a=a0+i/n*Math.PI/2;add(cx+r*Math.cos(a),cy+r*Math.sin(a),Math.cos(a),Math.sin(a));walked+=r*Math.PI/2/n}};
  const R=[1,.9,1.08,.94].map(k=>radius*k),H=Math.PI/2;edge(R[0],0,w-R[1],0,0,-1);corner(w-R[1],R[1],R[1],-H);edge(w,R[1],w,h-R[2],1,0);corner(w-R[2],h-R[2],R[2],0);edge(w-R[2],h,R[3],h,0,1);corner(R[3],h-R[3],R[3],H);edge(0,h-R[3],0,R[0],-1,0);corner(R[0],R[0],R[0],Math.PI);
  const p=new Path2D(),n=pts.length;p.moveTo(...pts[0]);for(let i=0;i<n;i++){const a=pts[(i-1+n)%n],b=pts[i],c=pts[(i+1)%n],d=pts[(i+2)%n];p.bezierCurveTo(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,...c)}p.closePath();return p};
const load=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(u);i.src=u});
const canvas=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.imageSmoothingQuality='high';return[c,x]};
const send=(c,q)=>c.toDataURL('image/webp',q).split(',')[1];
const cut=(x,path,edge,draw)=>{x.save();x.clip(path);draw();x.restore();x.strokeStyle='#FBF6EF';x.lineWidth=edge;x.lineJoin='round';x.stroke(path)};
window.piece=async(src,selfie,o)=>{const i=await load(src);const[a,b,cw,ch]=o.crop;const sw=i.width*cw,sh=i.height*ch,w=o.w,h=Math.round(w*sh/sw),e=w<360?9:10,m=e/2+5;
  const[c,x]=canvas(w+2*m,h+2*m);x.translate(m,m);const path=card(w,h,o.seed);
  cut(x,path,e,()=>{x.drawImage(i,i.width*a,i.height*b,sw,sh,-m,-m,w+2*m,h+2*m)});
  if(selfie){const f=await load(selfie.src);const fw=w*selfie.w,fh=fw*150/112;x.save();x.translate(w*(1-selfie.gap)-fw/2,h*.045+fh/2);x.rotate(-5.4*Math.PI/180);x.translate(-fw/2,-fh/2);
    const p=selfieBlob(fw,fh),sh=f.width*.9*150/112;x.save();x.shadowColor='rgba(42,27,33,.35)';x.shadowBlur=16;x.shadowOffsetY=5;x.fillStyle='#FBF6EF';x.fill(p);x.restore();
    x.save();x.clip(p);x.drawImage(f,f.width*.05,f.height*(selfie.top??.14),f.width*.9,sh,0,0,fw,fh);x.restore();x.strokeStyle='#FBF6EF';x.lineWidth=Math.max(7,fw*.06);x.lineJoin='round';x.stroke(p);x.restore()}
  return send(c,.74)};
window.screen=async(src)=>{const i=await load(src);const w=640,h=Math.round(w*i.height/i.width),e=15,m=e/2+6;const[c,x]=canvas(w+2*m,h+2*m);x.translate(m,m);
  cut(x,handCut(w,h,84,8,[1.1,4.2]),e,()=>{x.drawImage(i,-2,-2,w+4,h+4);x.fillStyle='#000';x.beginPath();x.roundRect(w/2-75,22,150,58,29);x.fill()});return send(c,.84)};
window.blurred=async(src)=>{const i=await load(src);const w=640,h=Math.round(w*i.height/i.width),e=15,m=e/2+6;const[c,x]=canvas(w+2*m,h+2*m);x.translate(m,m);cut(x,handCut(w,h,84,8,[1.1,4.2]),e,()=>{x.filter='blur(20px) saturate(.9)';x.drawImage(i,-40,-40,w+80,h+80);x.filter='none';x.fillStyle='rgba(243,232,222,.25)';x.fillRect(-2,-2,w+4,h+4);x.fillStyle='#000';x.beginPath();x.roundRect(w/2-75,22,150,58,29);x.fill()});return send(c,.6)};
window.crop=async(src,c,w)=>{const i=await load(src);const sw=i.width*c[2],sh=i.height*c[3],h=Math.round(w*sh/sw);const[k,x]=canvas(w,h);x.drawImage(i,i.width*c[0],i.height*c[1],sw,sh,0,0,w,h);return send(k,.82)};
window.europe=async(screen,map,font,pins,recent)=>{
  const f=new FontFace('N','url('+font+')',{weight:'200 1000'});await f.load();document.fonts.add(f);
  const i=await load(screen),m=await load(map);const[c,x]=canvas(1206,2622);x.drawImage(i,0,0);
  // The map, up to the sheet's rounded top; the location button stays.
  const X=3,top=641,sheet=1851,r=96;const area=new Path2D();area.moveTo(0,top);area.lineTo(1206,top);area.lineTo(1206,sheet+r);area.quadraticCurveTo(1206,sheet,1206-r,sheet);area.lineTo(r,sheet);area.quadraticCurveTo(0,sheet,0,sheet+r);area.closePath();
  x.save();x.clip(area);x.drawImage(m,0,top,1206,1350);
  for(const[src,px,py,y,n]of pins){const p=await load(src);const s=54*X,a=40*X,cx=px*X,cy=top+py*X;x.save();x.translate(cx-s/2,cy-s/2);x.rotate(((px%5)-2)*.012);
    const o=handCut(s,s,36,3.2,[px,py]);x.save();x.shadowColor='rgba(74,39,52,.3)';x.shadowBlur=18;x.shadowOffsetY=7;x.fillStyle='#FBF6EF';x.fill(o);x.restore();
    x.translate((s-a)/2,(s-a)/2);x.save();x.clip(handCut(a,a,24,2.6,[py,px]));const q=p.width;x.drawImage(p,0,Math.min(p.height*y,p.height-q),q,q,-4,-4,a+8,a+8);x.restore();
    if(n){x.beginPath();x.arc(a+4,0,29,0,7);x.fillStyle='#FBF6EF';x.fill();x.beginPath();x.arc(a+4,0,24,0,7);x.fillStyle='#F06E45';x.fill();x.fillStyle='#FFFAF3';x.font='800 33px N';x.textAlign='center';x.fillText(n,a+4,11.5)}
    x.restore()}
  x.fillStyle='#FBF6EF';x.beginPath();x.arc(1092,743,65,0,7);x.shadowColor='rgba(74,39,52,.22)';x.shadowBlur=16;x.fill();x.shadowColor='transparent';x.save();x.beginPath();x.arc(1092,743,58,0,7);x.clip();x.drawImage(i,1034,685,116,116,1034,685,116,116);x.restore();x.restore();
  x.fillStyle='rgb('+[...x.getImageData(20,2340,1,1).data].slice(0,3)+')';x.fillRect(40,2262,1130,80);
  for(const[t,n,a,b]of recent){x.font='700 41px N';x.fillStyle='#4A2734';x.textAlign='left';x.fillText(t,a,2316);x.font='500 39px N';x.fillStyle='#725C61';x.textAlign='right';x.fillText(n,b+2,2316)}
  return c.toDataURL('image/png')};
window.poster=async(src)=>{const i=await load(src);const[k,x]=canvas(i.width,i.height);x.drawImage(i,0,0);return send(k,.62)};
window.clip=async(src,y,w=200,h=124)=>{const i=await load(src);const[c,x]=canvas(w,h);const sh=i.width*h/w;x.drawImage(i,0,i.height*y,i.width,sh,0,0,w,h);return send(c,.7)};
</script>`;

const dir = mkdtempSync(join(tmpdir(), 'pieces-'));
writeFileSync(join(dir, 'p.html'), page);
const port = 9877;
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}/profile`, '--no-first-run', '--allow-file-access-from-files', `file://${dir}/p.html`], { stdio: 'ignore' });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let tab;
for (let i = 0; i < 60 && !tab; i++) {
  try { tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page'); } catch { /* not up yet */ }
  if (!tab) await wait(250);
}
await wait(500);
const ws = new WebSocket(tab.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let id = 0; const waiting = {};
ws.onmessage = (e) => { const d = JSON.parse(e.data); waiting[d.id]?.(d.result); };
const run = (expression) => new Promise((r) => { waiting[++id] = r; ws.send(JSON.stringify({ id, method: 'Runtime.evaluate', params: { expression, awaitPromise: true, returnByValue: true } })); });
const save = async (name, expression) => {
  if (only.length && !only.includes(name)) return;
  const r = await run(expression);
  if (r.exceptionDetails) throw new Error(`${name}: ${JSON.stringify(r.exceptionDetails).slice(0, 300)}`);
  const data = Buffer.from(r.result.value, 'base64');
  writeFileSync(join(out, `${name}.webp`), data);
  console.log(name, Math.round(data.length / 1024) + ' KB');
};
const file = (dir, name) => { const p = resolve(dir, name); if (!existsSync(p)) throw new Error(`no ${p}`); return `file://${p}`; };
try {
  for (const [name, o] of Object.entries(P)) {
    const s = o.selfie && { src: file(stills, o.selfie[0]), w: o.selfie[1], gap: o.selfie[2], top: o.selfie[3] };
    await save(name, `piece(${JSON.stringify(file(stills, o.src))},${JSON.stringify(s ?? null)},${JSON.stringify(o)})`);
  }
  // The composed Map screen lives in the page; the rest are files.
  const pins = PINS.map(([f, ...rest]) => [file(stills, f), ...rest]), font = file(out, '../fonts/Nunito.woff2');
  const made = await run(`europe(${[file(screens, 'map.png'), file(screens, 'europe.png'), font, pins, RECENT].map((v) => JSON.stringify(v)).join(',')}).then(u=>{window.EUROPE=u})`);
  if (made.exceptionDetails) throw new Error(JSON.stringify(made.exceptionDetails).slice(0, 300));
  const shot = (f) => f === 'europe' ? 'EUROPE' : JSON.stringify(file(screens, f));
  for (const [name, f] of Object.entries(S)) await save(`screen-${name}`, `screen(${shot(f)})`);
  await save('screen-blur', `blurred(${JSON.stringify(file(screens, 'mosaic.png'))})`);
  for (const [name, [f, y]] of Object.entries(C)) await save(name, `clip(${JSON.stringify(file(stills, f))},${y})`);
  for (const [name, [f, c, w]] of Object.entries(K)) await save(name, `crop(${shot(f)},${JSON.stringify(c)},${w})`);
  for (const name of F) if (existsSync(join(out, `${name}.jpg`))) { await save(`${name}-poster`, `poster(${JSON.stringify(file(out, `${name}.jpg`))})`); unlinkSync(join(out, `${name}.jpg`)); }
} finally { ws.close(); chrome.kill(); }
