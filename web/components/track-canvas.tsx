"use client";

import { useEffect, useRef, useState } from "react";

/** British GP outline from the track_outlines table, every 3rd point, scaled to 0–1000 (y up, as OpenF1). */
const TRACK: [number, number][] = [[49,331],[68,357],[95,393],[110,415],[129,444],[145,465],[170,488],[195,499],[225,501],[269,496],[312,502],[344,522],[363,541],[382,559],[396,570],[412,580],[424,581],[437,574],[444,564],[447,549],[451,528],[459,518],[479,518],[486,526],[493,541],[498,556],[501,578],[499,606],[485,634],[468,653],[437,678],[408,702],[374,731],[345,757],[320,778],[289,806],[260,831],[238,850],[212,868],[192,874],[174,873],[150,854],[145,838],[144,818],[141,805],[129,791],[115,787],[104,790],[95,799],[91,809],[89,829],[92,845],[100,865],[116,894],[131,914],[151,936],[184,959],[215,972],[242,978],[269,982],[302,985],[333,989],[360,992],[397,996],[433,1000],[462,996],[493,978],[510,954],[518,934],[528,895],[533,867],[537,836],[539,803],[540,775],[545,729],[552,705],[567,665],[572,637],[568,615],[559,576],[560,553],[568,532],[581,510],[586,492],[584,474],[557,438],[539,429],[513,405],[500,388],[484,358],[471,331],[453,295],[441,269],[425,237],[408,202],[391,165],[378,139],[359,102],[339,66],[321,36],[305,17],[287,5],[259,0],[238,6],[221,20],[205,43],[185,76],[171,97],[154,119],[136,141],[121,158],[107,174],[96,182],[76,185],[65,179],[48,171],[35,174],[21,183],[8,201],[0,227],[0,246],[9,276],[29,305]];

const START = -28;
const cars = ["#38c6ff", "#ff8a1f", "#c77dff", "#e1e8f3", "#38c6ff", "#ff8a1f"];

const lapTime = "21s";
const starts = ["0s", "-1s", "-5s", "-9s", "-13s", "-17s"];
// Overlap translucent strokes ending at the car. Longer strokes form the faint, narrow tail.
const trail = [36, 32, 28, 24, 20, 16, 12, 8].map((length, i) => (
  <use key={length} href="#trail" strokeDasharray={`0 ${1000 - length} ${length} 0`} strokeWidth={2 + i} />
));

// Orthographic projection. Fit the rotated bounds so the entire lap stays in view.
function project(angle: number, flat: boolean) {
  const a = angle * Math.PI / 180;
  const tilt = flat ? 1 : 0.69;
  const points = TRACK.map(([x, y]) => [
    y * Math.cos(a) - x * Math.sin(a),
    (x * Math.cos(a) + y * Math.sin(a)) * tilt,
  ]);
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  const width = Math.max(...xs) - Math.min(...xs);
  const height = Math.max(...ys) - Math.min(...ys);
  const scale = Math.min(548 / width, 318 / height);
  const ox = 310 - (Math.min(...xs) + width / 2) * scale;
  const oy = 207 - (Math.min(...ys) + height / 2) * scale;
  const path = points.map(([x, y]) => [ox + x * scale, oy + y * scale]);
  // Round the sampled outline with quadratic segments between midpoints.
  const d = path.map(([x, y], i) => {
    const [u, v] = path[(i + 1) % path.length];
    return `Q${x} ${y} ${(x + u) / 2} ${(y + v) / 2}`;
  });
  return { route: "M" + d.at(-1)!.split(" ").slice(-2).join(" ") + d.join("") + "Z", turn: path[40] };
}

export function TrackCanvas() {
  const svg = useRef<SVGSVGElement>(null);
  const drag = useRef<number | null>(null);
  const [angle, setAngle] = useState(START);
  const [flat, setFlat] = useState(false);
  const [paused, setPaused] = useState(true);
  const { route, turn: [x, y] } = project(angle, flat);

  useEffect(() => {
    const motion = matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setPaused(motion.matches);
    update();
    motion.addEventListener("change", update);
    return () => motion.removeEventListener("change", update);
  }, []);

  useEffect(() => {
    const map = svg.current!;
    const observer = new IntersectionObserver(([entry]) => {
      if (paused || !entry.isIntersecting) map.pauseAnimations();
      else map.unpauseAnimations();
    });
    observer.observe(map);
    return () => observer.disconnect();
  }, [paused]);

  return (
    <>
      <div className="flex items-center justify-between gap-2 px-4 pt-5 sm:px-6">
        <div>
          <p className="font-mono text-[11px] tracking-widest text-muted-foreground uppercase">British GP · Demo</p>
          <h2 className="font-display text-4xl font-extrabold uppercase italic">Silverstone</h2>
        </div>
        <div className="flex gap-1.5">
          <button className="map-button" onClick={() => setFlat(!flat)} aria-label="Top-down view" aria-pressed={flat} title="Toggle top-down view">{flat ? "3D" : "2D"}</button>
          <button className="map-button" onClick={() => setAngle(START)} aria-label="Reset rotation" title="Reset rotation">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden><path d="M3 11a9 9 0 1 1 2 7M3 4v7h7"/></svg>
          </button>
          <button className="map-button" onClick={() => setPaused(!paused)} aria-label={paused ? "Play demo" : "Pause demo"} title={paused ? "Play demo" : "Pause demo"}>
            <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden><path d={paused ? "M3 1L14 8 3 15Z" : "M3 2h3v12H3zM10 2h3v12h-3z"}/></svg>
          </button>
        </div>
      </div>
      <div className="relative">
        <svg ref={svg} viewBox="0 0 620 414" className="w-full cursor-grab touch-pan-y select-none active:cursor-grabbing" aria-hidden
          onPointerDown={e => {
            e.currentTarget.setPointerCapture(e.pointerId);
            drag.current = angle - e.clientX * 0.55;
          }}
          onPointerMove={e => {
            if (drag.current !== null) setAngle(drag.current + e.clientX * 0.55);
          }}
          onLostPointerCapture={() => { drag.current = null; }}>
          <defs>
            <path id="lap" d={route}/>
            <path id="trail" d={route} pathLength="1000"/>
            <pattern id="mesh" width="45" height="45" patternUnits="userSpaceOnUse" patternTransform={`scale(1 ${flat ? 1 : 0.69}) rotate(${angle})`}>
              <path d="M45 0H0V45" fill="none" stroke="var(--mesh)" strokeOpacity=".32"/>
              <circle r="2" fill="var(--mesh)" opacity=".45"/>
            </pattern>
            <linearGradient id="edge" x2="0.4" y2="1">
              <stop stopColor="#fff"/><stop offset=".45" stopColor="#8b97ad"/><stop offset="1" stopColor="#e8f1ff"/>
            </linearGradient>
          </defs>
          <rect width="620" height="414" fill="url(#mesh)" className="circuit-grid"/>
          <g fill="none" strokeLinejoin="round">
            {!flat && <>
              <use href="#lap" y="19" stroke="#000" strokeWidth="32" opacity="var(--track-shadow)" style={{filter:"blur(8px)"}}/>
              <use href="#lap" y="13" stroke="#ff4c39" strokeWidth="24"/>
              <use href="#lap" y="11" stroke="#691e22" strokeWidth="25"/>
              <use href="#lap" y="7" stroke="#bf3027" strokeWidth="25"/>
              <use href="#lap" y="4" stroke="#571719" strokeWidth="25"/>
            </>}
            <use href="#lap" stroke="url(#edge)" strokeWidth="25"/>
            <use href="#lap" stroke="#ed3636" strokeWidth="24" strokeDasharray="8 8"/>
            <use href="#lap" stroke="#161b24" strokeWidth="18"/>
            <use href="#lap" stroke="#303641" strokeWidth="15"/>
            <use href="#lap" stroke="#e2e8f0" strokeOpacity=".45" strokeDasharray="5 7"/>
          </g>
          <g fill="none" strokeOpacity=".16" strokeLinejoin="round">
            {cars.map((color, i) => (
              <g key={i} stroke={color}>
                <animate attributeName="stroke-dashoffset" from="0" to="-1000" dur={lapTime} begin={starts[i]} repeatCount="indefinite"/>
                <use href="#trail" strokeDasharray="0 978 22 0" strokeWidth="13" strokeOpacity=".09"/>
                {trail}
              </g>
            ))}
          </g>
          {cars.map((color, i) => (
            <g key={i} fill={color}>
              <animateMotion dur={lapTime} begin={starts[i]} rotate="auto" repeatCount="indefinite"><mpath href="#lap"/></animateMotion>
              <g stroke="#050609" strokeLinejoin="round">
                <path fill="#101216" d="M-8 -6h5v12h-5zM4 -6h4v12H4z"/>
                <path d="M-10 -6h2v4l6 -2h5l2 2 5 1v-4h2V5h-2V1L5 2 3 4h-5l-6 -2v4h-2Z"/>
                <ellipse rx="2.5" ry="1.6" fill="#151820"/>
              </g>
            </g>
          ))}
        </svg>
        <a href="#incident" aria-label="View Turn 6 incident" className="turn-pin" style={{left: x / 6.2 + "%", top: y / 4.14 + "%"}}>T6</a>
      </div>
      <div className="flex items-center justify-center gap-3 pb-4 font-mono text-[11px] tracking-widest text-muted-foreground uppercase">
        <button className="map-button" aria-label="Rotate left" onClick={() => setAngle(angle - 15)}>←</button>
        Drag to rotate
        <button className="map-button" aria-label="Rotate right" onClick={() => setAngle(angle + 15)}>→</button>
      </div>
    </>
  );
}
