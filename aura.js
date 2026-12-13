// The two surfaces share a centre so the filament field stays aligned with the voice orb.
const sky = document.querySelector('#sky');
const field = document.querySelector('#field');
const core = document.querySelector('#core');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const tau = Math.PI * 2;
const { sin, cos, pow } = Math;
let seed = 71893;
function random() {
  seed = (1664525 * seed + 1013904223) >>> 0;
  return seed / 4294967296;
}

const stars = Array.from({ length: 1150 }, () => ({
  x: random(), y: random(), radius: random() ** 3 * 1.3 + .24, brightness: random()
}));
const dust = Array.from({ length: 3900 }, () => ({
  t: random() * tau, distance: random(), angle: random(), size: random() ** 3, phase: random() * tau
}));

function resize(canvas) {
  const scale = Math.min(2, devicePixelRatio || 1);
  const w = canvas.clientWidth, h = canvas.clientHeight;
  canvas.width = Math.round(w * scale);
  canvas.height = Math.round(h * scale);
  const ctx = canvas.getContext('2d');
  ctx.setTransform(scale, 0, 0, scale, w * scale / 2, h * scale / 2);
  return { ctx, w, h };
}
let space, sphere;
function halo(ctx, x, y, radius, colors) {
  const grad = ctx.createRadialGradient(x, y, 0, x, y, radius);
  for (const [offset, color] of colors) grad.addColorStop(offset, color);
  ctx.fillStyle = grad;
  ctx.fillRect(x - radius, y - radius, radius * 2, radius * 2);
}

function background(t) {
  const {ctx, w, h} = space;
  ctx.clearRect(-w/2, -h/2, w, h);
  const r = sphere.h * .24;
  halo(ctx, 0, 0, r * 2.9, [[0,'#074fe873'],[.5,'#0a3a8b3b'],[1,'#11256100']]);
  for (const star of stars) {
    const x = (star.x - .5) * w, y = (star.y - .5) * h;
    const fade = Math.max(0, 1 - Math.abs(y) / (.48*h));
    ctx.fillStyle = star.radius > 1 ? '#91c9ff' : '#c4ecff';
    ctx.globalAlpha = fade * star.brightness * (.6 + .25 * sin(t + x));
    ctx.fillRect(x, y, star.radius, star.radius);
  }
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  const tint = ctx.createLinearGradient(-w/2, 0, w/2, 0);
  const palette = ['#1474c1','#13c6ff','#3d94ff','#377dff','#8665ef','#646adc'];
  palette.forEach((color, i) => tint.addColorStop(i/(palette.length-1), color));
  ctx.fillStyle = ctx.strokeStyle = tint;
  const amp = Math.min(w * .082, r * .7);
  const extent = Math.max(560, w);
  for (let band = 0; band < 3; band++) {
    for (let i = 0; i < 37; i++) {
      const k = i / 36;
      ctx.globalAlpha = (.065 + .23 * pow(cos(k * 3.14), 10)) * (band === 0 ? 1 : .52);
      ctx.lineWidth = i % 11 === 0 ? .95 : .57;
      ctx.beginPath();
      for (let x = -w/2; x <= w/2 + 5; x += 4) {
        const u = x / extent;
        const slope = sin(u * 8 + band * .83 + t * .25);
        const y = amp * (
          .56 * sin(12*u + 2.4 + k * 2.45 + .56*sin(t*.38) + band) +
          .38 * sin(19*u + band * 2.1 + 1.6 * k + .32*t) +
          (k-.5) * .68 * slope + (band-1) * .32
        ) + r * .14;
        ctx.lineTo(x,y);
        if (i % 3 === 0 && (Math.floor(x) + i) % 5 === 0) {
          const dy = sin(x*44.64+i*187.3) * amp * .24;
          ctx.fillRect(x,y+dy,1.5,1.5);
        }
      }
      ctx.stroke();
    }
  }
  ctx.restore();
  ctx.globalAlpha = 1;
}

function orb(t, energy) {
  const {ctx, w, h} = sphere;
  ctx.clearRect(-w/2,-h/2,w,h);
  const scale = h * (.24 + .004*sin(1.3*t) + energy*.015);
  ctx.save();
  ctx.scale(scale, scale);
  const glow = [
    [0,'#081431'],[.39,'#09204c'],[.52,'#123b89'],[.565,'#327bec90'],
    [.605,'#157fff40'],[.72,'#146eff16'],[1,'#184adc00']
  ];
  halo(ctx,0,0,1.73,glow);
  ctx.globalCompositeOperation = 'lighter';
  const gradient = ctx.createLinearGradient(-.72,-.76,.68,.9);
  const hues = ['#5e8dff','#45e6f9','#1689f7','#3473fe','#9760fc','#4ccaff'];
  hues.forEach((hue,i) => gradient.addColorStop(i/(hues.length-1), hue));
  ctx.strokeStyle = ctx.fillStyle = gradient;
  const phase = t * .33;
  function surface(a, b) {
    return sin(3*a + phase + b*4)*.069 +
           sin(5*a - phase*1.57 - b*1.8)*.038 +
           sin(2*a - phase*1.22 + b*4.6)*.057 +
           energy * .036 * sin(11*a+phase*16+b);
  }
  // Folds are closed curves. Their density makes the bright edges of the flowing veil.
  for (let layer=0; layer<3; layer++) {
    const count = layer === 0 ? 114 : 65;
    for (let i=0;i<count;i++) {
      const f=i/(count-1);
      const b=f+layer*2.5;
      ctx.beginPath();
      ctx.globalAlpha = layer === 0 ? .076+.13*pow(f,8) : .045+.084*pow(f,5);
      ctx.lineWidth = (i%17 === 0 ? 1.02 : .54)/scale;
      for (let j=0;j<=224;j++) {
        const a = tau * j / 224;
        const radial = .935 + surface(a,b) * (.6+f*.4);
        const bend = (.15+.72*layer/2) * sin(2*a-2.7*b+phase);
        const spread = (1-f) * (.26 + bend);
        const d = radial - spread;
        const x = d*cos(a) + (.04 + .13*layer)*(1-f)*sin(phase+3*b);
        const y = d*sin(a) + (1-f)*.19*cos(2.1*b-phase);
        ctx.lineTo(x,y);
      }
      ctx.closePath();
      ctx.stroke();
    }
  }
  // Bands follow an inclined sphere seen from different angles, like illuminated silk.
  for(let i=0; i<76; i++) {
    const f=i/75-.5;
    ctx.beginPath();
    ctx.lineWidth=(i%12===0 ? 1 : .65)/scale;
    ctx.globalAlpha=.088+.064*cos(f*4);
    for(let j=0;j<=155;j++) {
      const a=j/155*tau;
      const x=cos(a)*(.92+.06*sin(3*a+phase+f*5));
      const y=(.32+f*.48)*sin(a)+.24*sin(2*a+f*3+phase*1.1)+f*.52;
      const twist=.42+sin(phase)*.58;
      ctx.lineTo(x*cos(twist)-y*sin(twist), x*sin(twist)+y*cos(twist));
    }
    ctx.stroke();
  }
  for (const p of dust) {
    const a=p.t+phase*(.55+p.angle*.48);
    const r=.94+surface(a,p.angle)+.36*pow(p.distance,3)*sin(p.phase+t*.44);
    const size=(.5+1.35*p.size)/scale;
    ctx.globalAlpha=(.28+.45*p.size)*(.68+.31*sin(p.phase+t*1.3));
    ctx.fillRect(r*cos(a),r*sin(a),size,size);
  }
  ctx.globalAlpha=1;
  for (let j=0;j<4;j++) {
    const a=phase*.8+j*tau/4+.62;
    const d=.89+surface(a,1);
    const color=j%2?'#2bdfff':'#7b8eff';
    halo(ctx,cos(a)*d,sin(a)*d,.34,[[0,color+'99'],[.16,color+'52'],[.52,color+'19'],[1,color+'00']]);
  }
  ctx.restore();
}

let frame, last = 0, visible = true;
function paint(now) {
  if (!visible || document.hidden || document.body.classList.contains('chat')) return;
  if (now-last > 40 || !last) {
    last=now;
    const t=reduced.matches ? 1.7 : now*.001;
    const active=document.body.dataset.voice;
    const energy=active ? .6+.34*sin(t*15)+.06*sin(t*33) : 0;
    background(t);
    orb(t,energy);
  }
  if (!reduced.matches) frame=requestAnimationFrame(paint);
}
function start() {
  cancelAnimationFrame(frame);
  if (!sky.offsetWidth) return;
  space=resize(field);
  sphere=resize(core);
  last=0;
  paint(performance.now());
}
new ResizeObserver(start).observe(sky);
new IntersectionObserver(([entry])=>{visible=entry.isIntersecting; start();}).observe(sky);
document.addEventListener('visibilitychange',start);
reduced.addEventListener('change',start);
start();
