import { useId, type ReactNode } from "react";
import { articleChip, decisionChip, short } from "@/components/chips";
import { Badge } from "@/components/ui/badge";

const PDF = "https://www.fia.com/system/files/decision-document/";

/** A decision chip as answers show it, linked to its FIA PDF. */
function Ref({ refId, file }: { refId: string; file: string }) {
  return (
    <Badge asChild className={decisionChip}>
      <a href={`${PDF}${file}.pdf`} target="_blank" rel="noreferrer" title={refId}>{short(refId)} ↗</a>
    </Badge>
  );
}

const APP_L = <Badge className={articleChip}>ISC App L Ch IV 2d</Badge>;

/** Real 2026 decisions (checked against the database, Dec 2026); the replies are shortened answers. */
const STEPS: { label: string; title: string; text: string; question: string; reply: ReactNode }[] = [
  {
    label: "Precedents",
    title: "Ask in your own words.",
    text: "Describe the incident. Undercut finds every stewards' decision like it this season.",
    question: "Which race collisions got a 5-second penalty?",
    reply: (
      <>
        <p>Three, all under {APP_L}:</p>
        <ul className="mt-2 grid gap-1.5">
          <li>Hamilton, Belgian GP, lap 1 <Ref refId="2026/Belgian Grand Prix/57" file="2026_belgian_grand_prix_-_infringement_-_car_44_-_causing_a_collision_with_car_63_in_turn_5" /></li>
          <li>Sainz, Hungarian GP, lap 37 <Ref refId="2026/Hungarian Grand Prix/54" file="2026_hungarian_grand_prix_-_infringement_-_car_55_-_collision_with_car_81" /></li>
          <li>Leclerc, São Paulo GP, lap 69 <Ref refId="2026/São Paulo Grand Prix/79" file="2026_sao_paulo_grand_prix_-_infringement_-_car_16_-_causing_a_collision" /></li>
        </ul>
      </>
    ),
  },
  {
    label: "Penalties",
    title: "Was it consistent?",
    text: "What each driver got and under which article, side by side, so you can see whether like was punished like.",
    question: "Were the Mexico City race collision penalties consistent?",
    reply: (
      <>
        <p>Yes. All three got 10 seconds under {APP_L}:</p>
        <ul className="mt-2 grid gap-1.5">
          <li>Russell, lap 1 <Ref refId="2026/Mexico City Grand Prix/70" file="2026_mexico_city_grand_prix_-_infringement_-_car_63_-_causing_a_collision" /></li>
          <li>Hülkenberg, lap 47 <Ref refId="2026/Mexico City Grand Prix/74" file="2026_mexico_city_grand_prix_-_infringement_-_car_27_-_causing_a_collision" /></li>
          <li>Piastri, lap 59 <Ref refId="2026/Mexico City Grand Prix/79" file="2026_mexico_city_grand_prix_-_infringement_-_car_81_-_causing_a_collision" /></li>
        </ul>
      </>
    ),
  },
  {
    label: "Replays",
    title: "Watch the incident.",
    text: "The cars on the track map from 10 seconds before to 6 after, with speed, gear, throttle and brake. Race decisions add the lap-by-lap positions.",
    question: "What did Piastri get for the collision in Canada?",
    reply: (
      <>
        <p>
          A 10-second penalty for the collision with car 23 on lap 12, turn 10{" "}
          <Ref refId="2026/Canadian Grand Prix/100" file="2026_canadian_grand_prix_-_infringement_-_car_81_-_collision_with_car_23" />
        </p>
        <p className="mt-2 font-mono text-xs text-faint">▶ Replay · 16 s · track map, speed, gear, throttle, brake</p>
      </>
    ),
  },
];

/** Native disclosures keep the examples usable before hydration. */
export function HowItWorks() {
  // The Suspense fallback and streamed page briefly coexist. Each needs its own disclosure group.
  const group = useId();
  return (
    <section id="how" aria-labelledby="guide-title" className="guide">
      <h2 id="guide-title" className="font-display text-5xl font-extrabold uppercase italic sm:text-6xl">How it works</h2>
      {STEPS.map((step, i) => (
        <details name={group} key={step.label} open={i === 0}>
          <summary>
            <span className="font-mono text-xs tracking-widest uppercase">0{i + 1} / {step.label}</span>
            <span className="font-display text-2xl font-bold uppercase italic sm:text-4xl">{step.title}</span>
          </summary>
          <div className="grid items-start gap-6 pb-8 lg:grid-cols-[1fr_1.4fr] lg:gap-16">
            <p className="max-w-md leading-relaxed text-muted-foreground">{step.text}</p>
            <div className="rounded-xl border bg-card p-5 sm:p-7">
              <h3 className="mb-4 text-lg font-semibold">{step.question}</h3>
              <div className="text-sm leading-relaxed text-muted-foreground [&_li]:text-foreground">
                {step.reply}
              </div>
              <a href={`/?q=${encodeURIComponent(step.question)}`} className="mt-5 inline-block text-sm font-semibold no-underline hover:underline">
                Ask this question →
              </a>
            </div>
          </div>
        </details>
      ))}
    </section>
  );
}
