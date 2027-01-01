// EasyMeds 10-second test clip for raea (Verma Studio Editor, level 1 graphics). No medical claims.
import { easeInOut, easeOut, film, mix, music, Part, ramp, spring, useFrame } from "raea";
import { For } from "solid-js";
import logo from "./easymeds-logo.png";

const FPS = 30;
const TEAL = "#0F766E", DARK = "#06302D", WHITE = "#FFFFFF", MINT = "#5EEAD4";

function Pill() {
  const f = useFrame(), t = () => f() / FPS;
  const spin = () => mix(-30, 330, easeInOut(ramp(t(), 0, 3.2)));
  const pop = () => spring(t() * 1.2);
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="glow" cx="50%" cy="42%" r="55%">
          <stop offset="0%" stop-color="#14B8A6" />
          <stop offset="100%" stop-color={DARK} />
        </radialGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#glow)" />
      <For each={Array.from({ length: 14 }, (_, i) => i)}>
        {(i) => (
          <circle cx={(i * 137) % 1080} cy={((i * 263 + t() * 60 * (1 + (i % 3))) % 1920)} r={6 + (i % 4) * 3}
            fill={MINT} opacity={0.18} />
        )}
      </For>
      <g transform={`translate(540 760) scale(${pop()}) rotate(${spin()})`}>
        <rect x={-200} y={-80} width={400} height={160} rx={80} fill={WHITE} />
        <path d="M0 -80 H120 A80 80 0 0 1 120 80 H0 Z" fill={MINT} />
        <rect x={-200} y={-80} width={400} height={160} rx={80} fill="none" stroke={DARK} stroke-width={8} />
      </g>
    </svg>
  );
}

function Words(props: { lines: string[]; y: number; size: number }) {
  const f = useFrame(), t = () => f() / FPS;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: `${props.y}px`, display: "flex", "flex-direction": "column",
      "align-items": "center", color: WHITE, "font-size": `${props.size}px`, "font-weight": 700, "text-align": "center" }}>
      <For each={props.lines}>
        {(line, i) => (
          <div style={{ opacity: easeOut(ramp(t(), 0.2 + i() * 0.35, 0.7 + i() * 0.35)),
            translate: `0px ${mix(60, 0, spring(t() * 1.4 - i() * 0.35))}px` }}>{line}</div>
        )}
      </For>
    </div>
  );
}

function Brand() {
  const f = useFrame(), t = () => f() / FPS;
  return (
    <div style={{ position: "absolute", inset: 0, background: TEAL, display: "flex", "flex-direction": "column",
      "align-items": "center", "justify-content": "center", color: WHITE }}>
      <img src={logo} style={{ width: "360px", scale: `${spring(t() * 1.3)}` }} />
      <div style={{ "font-size": "84px", "font-weight": 700, "margin-top": "40px", opacity: easeOut(ramp(t(), 0.3, 0.8)) }}>EasyMeds</div>
      <div style={{ "font-size": "54px", "margin-top": "16px", opacity: easeOut(ramp(t(), 0.6, 1.1)) }}>easymeds.ind.in</div>
    </div>
  );
}

const tune = music(10, (T) => {
  const s = new T.PolySynth(T.Synth, { volume: -16 }).toDestination();
  ["C4", "E4", "G4", "E4", "A3", "C4", "E4", "G4", "F3", "A3"].forEach((n, i) => s.triggerAttackRelease(n, 0.8, i));
});

export default film({
  width: 1080,
  height: 1920,
  fps: FPS,
  frames: 10 * FPS,
  view: () => (
    <>
      <Part frames={7 * FPS}>
        <Pill />
        <Words lines={["Your medicine reminder,", "made simple"]} y={1180} size={76} />
        <Part from={3 * FPS} frames={4 * FPS}>
          <Words lines={["Scan your prescription", "Get a reminder on time", "Your family is told if a dose is missed"]} y={1420} size={50} />
        </Part>
      </Part>
      <Part from={7 * FPS} frames={3 * FPS}>
        <Brand />
      </Part>
      <music src={tune} />
    </>
  ),
});
