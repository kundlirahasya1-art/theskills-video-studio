// Kundli Rahasya reel "Will a lost love return?" - four 8-second graphic scenes for Verma Studio Editor.
// Graphics only: text, captions, logo, voice and music are added later by vs.py build.
import { easeInOut, easeOut, film, mix, Part, ramp, spring, useFrame } from "raea";
import { For } from "solid-js";

const FPS = 30;
const SEC = 8;
const GOLD = "#F7C75D", ROSE = "#F4A3B5", MAROON = "#2A0812", DEEP = "#12040A", WHITE = "#FFF6E0";
const W = 1080, H = 1920;

const clock = () => {
  const f = useFrame();
  return () => f() / FPS;
};

function Stars(props: { n: number; drift?: number }) {
  const t = clock();
  return (
    <For each={Array.from({ length: props.n }, (_, i) => i)}>
      {(i) => (
        <circle
          cx={(i * 197) % W}
          cy={((i * 331) % 1100) + ((t() * (props.drift || 4) * (1 + (i % 3))) % 40)}
          r={1.5 + (i % 3)}
          fill={WHITE}
          opacity={0.25 + 0.35 * Math.abs(Math.sin(t() * 1.3 + i))}
        />
      )}
    </For>
  );
}

function Bg(props: { top: string; bottom: string }) {
  return (
    <>
      <defs>
        <linearGradient id={"bg" + props.top.slice(1)} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color={props.top} />
          <stop offset="100%" stop-color={props.bottom} />
        </linearGradient>
        <radialGradient id="glowG" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color={GOLD} stop-opacity="0.9" />
          <stop offset="100%" stop-color={GOLD} stop-opacity="0" />
        </radialGradient>
        <radialGradient id="glowR" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color={ROSE} stop-opacity="0.9" />
          <stop offset="100%" stop-color={ROSE} stop-opacity="0" />
        </radialGradient>
      </defs>
      <rect width={W} height={H} fill={`url(#bg${props.top.slice(1)})`} />
    </>
  );
}

/* Scene 1: two diyas drift towards each other on a night river; a golden thread joins them. */
function Diyas() {
  const t = clock();
  const k = () => easeInOut(ramp(t(), 0.3, 5.5));
  const xl = () => mix(150, 470, k()), xr = () => mix(930, 610, k());
  const y = 1240;
  const bob = (p: number) => Math.sin(t() * 1.6 + p) * 8;
  const meet = () => easeOut(ramp(t(), 5.3, 7.2));
  const Diya = (p: { x: number; ph: number }) => (
    <g transform={`translate(${p.x} ${y + bob(p.ph)})`}>
      <circle cx={0} cy={-60} r={120} fill="url(#glowG)" opacity={0.55} />
      <path d="M-70 0 Q0 60 70 0 Z" fill="#B5651D" />
      <ellipse cx={0} cy={-2} rx={70} ry={14} fill="#8A4512" />
      <path d={`M0 -70 Q${16 + Math.sin(t() * 7 + p.ph) * 5} -30 0 -8 Q-16 -30 0 -70 Z`} fill={GOLD} />
      <path d="M0 -50 Q7 -30 0 -16 Q-7 -30 0 -50 Z" fill={WHITE} />
    </g>
  );
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
      <Bg top="#1A0610" bottom="#3A0F1E" />
      <Stars n={70} />
      <circle cx={820} cy={300} r={46} fill={WHITE} opacity={0.85} />
      <circle cx={842} cy={288} r={44} fill="#1A0610" />
      <rect x={0} y={1180} width={W} height={740} fill="#22081A" opacity={0.85} />
      <For each={[0, 1, 2, 3, 4, 5]}>
        {(i) => (
          <rect x={((i * 190 + t() * 30) % (W + 200)) - 100} y={1300 + i * 70} width={160} height={3} fill={GOLD} opacity={0.18} />
        )}
      </For>
      <line x1={xl()} y1={y - 70} x2={mix(xl(), xr(), easeOut(ramp(t(), 2.0, 5.3)))} y2={y - 70}
        stroke={GOLD} stroke-width={4} stroke-linecap="round" opacity={0.9} />
      <Diya x={xl()} ph={0} />
      <Diya x={xr()} ph={2} />
      <circle cx={540} cy={y - 70} r={mix(0, 380, meet())} fill="url(#glowG)" opacity={mix(0, 0.8, meet()) * (1 - ramp(t(), 7.3, 8))} />
    </svg>
  );
}

/* North Indian chart geometry (300 x 300 box). House 5 is the lower-left triangle. */
const P: Record<string, [number, number]> = {
  A: [0, 0], B: [300, 0], C: [300, 300], D: [0, 300], T: [150, 0], R: [300, 150], M: [150, 300], L: [0, 150],
  O: [150, 150], a: [75, 75], b: [225, 75], c: [225, 225], d: [75, 225],
};
const HOUSES = ["T b O a", "A T a", "A a L", "L a O d", "L d D", "D d M", "M d O c", "M c C", "C c R", "R c O b", "R b B", "B b T"];
const pts = (h: string) => h.split(" ").map((k) => P[k].join(",")).join(" ");

function Chart(props: { dim?: number }) {
  const t = clock();
  const S = 2.9, X = (W - 300 * S) / 2, Y = 520;
  const line = () => easeInOut(ramp(t(), 0.2, 2.4));
  const pulse = () => 0.35 + 0.3 * Math.abs(Math.sin(t() * 2.2));
  return (
    <g transform={`translate(${X} ${Y}) scale(${S})`} opacity={props.dim ?? 1}>
      <For each={HOUSES}>
        {(h, i) => (
          <polygon points={pts(h)} fill={i() === 4 ? ROSE : GOLD}
            fill-opacity={i() === 4 ? (t() > 3 ? pulse() : 0) : 0.06 * easeOut(ramp(t(), 1.2 + i() * 0.12, 1.8 + i() * 0.12))}
            stroke={GOLD} stroke-width={1.6} stroke-dasharray="600" stroke-dashoffset={600 - 600 * line()} />
        )}
      </For>
      <rect x={0} y={0} width={300} height={300} fill="none" stroke={GOLD} stroke-width={3}
        stroke-dasharray="1200" stroke-dashoffset={1200 - 1200 * line()} />
    </g>
  );
}

/* Scene 2: the chart draws itself and the 5th house (love) glows. */
function ChartScene() {
  const t = clock();
  const S = 2.9, X = (W - 300 * S) / 2, Y = 520;
  const glow = () => easeOut(ramp(t(), 3, 4.2));
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
      <Bg top="#2A0812" bottom="#12040A" />
      <Stars n={40} drift={2} />
      <circle cx={X + 60 * S} cy={Y + 240 * S} r={mix(0, 260, glow())} fill="url(#glowR)" opacity={0.55} />
      <Chart />
      <g transform={`translate(${X + 40 * S} ${Y + 235 * S}) scale(${spring(Math.max(0, t() - 3.4) * 1.2)})`}>
        <path d="M0 18 C-30 -8 -22 -34 0 -20 C22 -34 30 -8 0 18 Z" fill={ROSE} opacity={0.95} />
      </g>
    </svg>
  );
}

/* Scene 3: Venus and Jupiter; Jupiter's golden light reaches Venus. */
function Planets() {
  const t = clock();
  const beam = () => easeInOut(ramp(t(), 1.5, 4.5));
  const vx = 330, vy = 980, jx = 760, jy = 640;
  const rot = () => t() * 12;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="venus" cx="38%" cy="35%" r="70%">
          <stop offset="0%" stop-color="#FFFFFF" />
          <stop offset="45%" stop-color={ROSE} />
          <stop offset="100%" stop-color="#7A2E45" />
        </radialGradient>
        <radialGradient id="jup" cx="38%" cy="35%" r="70%">
          <stop offset="0%" stop-color="#FFF1C9" />
          <stop offset="50%" stop-color="#E0A24A" />
          <stop offset="100%" stop-color="#6B3A12" />
        </radialGradient>
        <clipPath id="jc"><circle cx={jx} cy={jy} r={190} /></clipPath>
      </defs>
      <Bg top="#160510" bottom="#2E0A18" />
      <Stars n={90} drift={3} />
      <polygon points={`${jx},${jy} ${mix(jx, vx, beam()) + 40},${mix(jy, vy, beam())} ${mix(jx, vx, beam()) - 40},${mix(jy, vy, beam())}`}
        fill={GOLD} opacity={0.35} />
      <circle cx={jx} cy={jy} r={300} fill="url(#glowG)" opacity={0.35} />
      <circle cx={jx} cy={jy} r={190} fill="url(#jup)" />
      <g clip-path="url(#jc)">
        <For each={[-110, -60, -15, 30, 80, 125]}>
          {(dy, i) => (
            <rect x={jx - 260 + ((rot() * (1 + i() * 0.1)) % 60)} y={jy + dy} width={520} height={14 + (i() % 3) * 6}
              fill="#8A4A17" opacity={0.28} />
          )}
        </For>
      </g>
      <circle cx={vx} cy={vy} r={mix(180, 240, beam())} fill="url(#glowR)" opacity={mix(0.2, 0.75, beam())} />
      <circle cx={vx} cy={vy} r={120} fill="url(#venus)" />
      <For each={Array.from({ length: 12 }, (_, i) => i)}>
        {(i) => (
          <circle cx={vx + Math.cos(i + t()) * (150 + (i % 4) * 20)} cy={vy + Math.sin(i * 1.7 + t()) * (150 + (i % 3) * 25)}
            r={4} fill={WHITE} opacity={beam() * (0.4 + 0.5 * Math.abs(Math.sin(t() * 3 + i)))} />
        )}
      </For>
    </svg>
  );
}

/* Scene 4: Rahu and Ketu circle the chart; then a soft dawn rises (the period changes). */
function RahuKetu() {
  const t = clock();
  const a = () => t() * mix(1.4, 0.5, easeOut(ramp(t(), 4, 7)));
  const cx = 540, cy = 955, rx = 460, ry = 250;
  const dawn = () => easeOut(ramp(t(), 4.5, 7.5));
  const Orb = (props: { ang: number; col: string }) => (
    <g>
      <For each={[0, 1, 2, 3, 4, 5]}>
        {(k) => (
          <circle cx={cx + Math.cos(props.ang - k * 0.09) * rx} cy={cy + Math.sin(props.ang - k * 0.09) * ry} r={50 - k * 6}
            fill={props.col} opacity={0.5 - k * 0.07} />
        )}
      </For>
      <circle cx={cx + Math.cos(props.ang) * rx} cy={cy + Math.sin(props.ang) * ry} r={60} fill={props.col} opacity={0.85} />
    </g>
  );
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id="dawn" x1="0" y1="1" x2="0" y2="0">
          <stop offset="0%" stop-color="#F7A552" />
          <stop offset="60%" stop-color="#7A2E45" stop-opacity="0" />
        </linearGradient>
      </defs>
      <Bg top="#0E0410" bottom="#24081A" />
      <Stars n={60} />
      <rect width={W} height={H} fill="url(#dawn)" opacity={dawn()} />
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="none" stroke={GOLD} stroke-width={2} opacity={0.35} />
      <Chart dim={0.55} />
      <Orb ang={a()} col="#4B2A6B" />
      <Orb ang={a() + Math.PI} col="#6B2A3A" />
    </svg>
  );
}

export default film({
  width: W,
  height: H,
  fps: FPS,
  frames: 4 * SEC * FPS,
  view: () => (
    <>
      <Part frames={SEC * FPS}><Diyas /></Part>
      <Part from={SEC * FPS} frames={SEC * FPS}><ChartScene /></Part>
      <Part from={2 * SEC * FPS} frames={SEC * FPS}><Planets /></Part>
      <Part from={3 * SEC * FPS} frames={SEC * FPS}><RahuKetu /></Part>
    </>
  ),
});
