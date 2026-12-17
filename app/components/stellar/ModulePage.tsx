import {
  IconArrowRight,
  IconBook2,
  IconChartDots3,
  IconChevronRight,
  IconClock,
  IconFlare,
  IconInfoCircle,
  IconPlayerPauseFilled,
  IconPlayerPlayFilled,
  IconRefresh,
  IconSparkles,
  IconTelescope,
  IconWorld,
} from "@tabler/icons-react";
import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

const MODULES = [
  { slug: "star-formation", title: "Star formation", group: "STELLAR PHYSICS", summary: "Follow a cold molecular cloud as gravity gathers it into a newborn star." },
  { slug: "hr-diagram", title: "H–R diagram", group: "STELLAR PHYSICS", summary: "Map stellar temperature against luminosity and explore the major populations." },
  { slug: "binary-stars", title: "Binary stars", group: "STELLAR PHYSICS", summary: "See how paired stars orbit a shared centre of mass and reveal their masses." },
  { slug: "stellar-death", title: "Stellar death", group: "STELLAR PHYSICS", summary: "Compare the possible final chapters of stars with different birth masses." },
  { slug: "black-holes", title: "Black holes", group: "EXTREME OBJECTS", summary: "Explore the event horizon scale and the physics around a compact object." },
  { slug: "spectroscopy", title: "Spectroscopy", group: "OBSERVING THE UNIVERSE", summary: "Read temperature and elemental fingerprints in a star’s light." },
  { slug: "solar-research", title: "Solar research", group: "OBSERVING THE UNIVERSE", summary: "Explore the Sun’s layered interior, atmosphere, and magnetic activity." },
  { slug: "telescopes", title: "Telescopes", group: "OBSERVING THE UNIVERSE", summary: "Compare aperture, light gathering, and diffraction-limited resolution." },
  { slug: "relativity", title: "Relativity", group: "SPACE & TIME", summary: "Adjust a traveller’s speed to see special-relativistic time and length effects." },
  { slug: "galaxies", title: "Galaxies", group: "COSMIC STRUCTURE", summary: "Classify galaxy forms and compare broad structural properties." },
  { slug: "cosmology", title: "Cosmology", group: "COSMIC STRUCTURE", summary: "Place key events on the cosmic timeline and explore a simple expansion model." },
  { slug: "calculators", title: "Astrophysics calculators", group: "TOOLS", summary: "Use ten unit-aware stellar and cosmological formula tools." },
  { slug: "learning-centre", title: "Learning centre", group: "FIELD GUIDE", summary: "Follow connected learning paths through stellar and cosmic physics." },
] as const;

export type ModuleSlug = (typeof MODULES)[number]["slug"];
type ModuleInfo = (typeof MODULES)[number];
const MODULE_BY_SLUG = Object.fromEntries(MODULES.map((module) => [module.slug, module])) as Record<ModuleSlug, ModuleInfo>;

export function isModuleSlug(slug: string | undefined): slug is ModuleSlug {
  return !!slug && Object.prototype.hasOwnProperty.call(MODULE_BY_SLUG, slug);
}

const CONNECTIONS: Partial<Record<ModuleSlug, ModuleSlug[]>> = {
  "star-formation": ["hr-diagram", "binary-stars", "learning-centre"],
  "hr-diagram": ["spectroscopy", "stellar-death", "calculators"],
  "binary-stars": ["calculators", "stellar-death", "black-holes"],
  "stellar-death": ["black-holes", "hr-diagram", "learning-centre"],
  "black-holes": ["relativity", "stellar-death", "calculators"],
  spectroscopy: ["solar-research", "hr-diagram", "telescopes"],
  "solar-research": ["spectroscopy", "telescopes", "learning-centre"],
  telescopes: ["spectroscopy", "galaxies", "calculators"],
  relativity: ["black-holes", "cosmology", "learning-centre"],
  galaxies: ["cosmology", "telescopes", "learning-centre"],
  cosmology: ["galaxies", "relativity", "calculators"],
  calculators: ["hr-diagram", "binary-stars", "cosmology"],
  "learning-centre": ["star-formation", "spectroscopy", "cosmology"],
};

function SectionKicker({ children }: { children: React.ReactNode }) {
  return <div className="section-kicker"><IconSparkles size={14} stroke={1.6} />{children}</div>;
}

function Panel({ children, className = "", ...props }: React.ComponentProps<"section">) {
  return <section {...props} className={`panel min-w-0 p-5 md:p-6 ${className}`}>{children}</section>;
}

function Note({ children }: { children: React.ReactNode }) {
  return <p className="mt-4 flex items-start gap-2 rounded-md border border-[#343147] bg-[#171522] px-3 py-2.5 text-xs leading-relaxed text-[#aaa7bd]"><IconInfoCircle className="mt-0.5 shrink-0 text-[#b5a4ff]" size={15} />{children}</p>;
}

function NumberField({
  id,
  label,
  value,
  onChange,
  unit,
  min,
  max,
  step = "any",
}: {
  id: string;
  label: string;
  value: string;
  onChange: (value: string) => void;
  unit: string;
  min?: number;
  max?: number;
  step?: number | "any";
}) {
  return (
    <div className="grid gap-1.5">
      <Label htmlFor={id} className="text-xs font-medium text-[#c9c5d8]">{label}</Label>
      <div className="flex min-w-0 items-center gap-2 rounded-md border border-[#343147] bg-[#0e0e18] px-3 focus-within:border-[#9e8bf4] focus-within:ring-2 focus-within:ring-[#9e8bf4]/20">
        <Input id={id} type="number" inputMode="decimal" min={min} max={max} step={step} value={value} onChange={(event) => onChange(event.currentTarget.value)} className="h-10 min-w-0 border-0 bg-transparent px-0 text-sm text-[#f0edf9] shadow-none focus-visible:ring-0" />
        <span className="shrink-0 text-[11px] text-[#858197]">{unit}</span>
      </div>
    </div>
  );
}

function RangeField({
  id,
  label,
  value,
  min,
  max,
  step,
  format,
  onChange,
}: {
  id: string;
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  format: (value: number) => string;
  onChange: (value: number) => void;
}) {
  return (
    <div className="grid gap-2">
      <div className="flex items-center justify-between gap-3"><Label htmlFor={id} className="text-xs font-medium text-[#c9c5d8]">{label}</Label><output htmlFor={id} className="font-mono text-xs text-[#c3b6ff]">{format(value)}</output></div>
      <input id={id} aria-label={label} type="range" min={min} max={max} step={step} value={value} onChange={(event) => onChange(Number(event.currentTarget.value))} className="h-2 w-full cursor-pointer accent-[#b5a4ff]" />
      <div className="flex justify-between text-[10px] text-[#777489]"><span>{format(min)}</span><span>{format(max)}</span></div>
    </div>
  );
}

function RelatedModules({ current }: { current: ModuleSlug }) {
  const related = CONNECTIONS[current] ?? [];
  return (
    <section className="mt-8 border-t border-[#292838] pt-6" aria-label="Related modules">
      <div className="mb-3 flex items-center gap-2 text-[10px] font-bold tracking-[1.3px] text-[#9692a9]"><IconArrowRight size={14} className="text-[#b5a4ff]" />CONTINUE EXPLORING</div>
      <div className="grid gap-2 sm:grid-cols-3">
        {related.map((slug) => {
          const module = MODULE_BY_SLUG[slug];
          return <Link key={slug} to={`/${slug}`} className="group flex min-w-0 items-center justify-between gap-3 rounded-md border border-[#292838] bg-[#11111b] px-4 py-3 text-sm text-[#e4e0f0] transition-colors hover:border-[#6a5e92] hover:bg-[#171522] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff]"><span>{module.title}</span><IconChevronRight size={16} className="shrink-0 text-[#8f88a9] transition-transform group-hover:translate-x-0.5" /></Link>;
        })}
      </div>
    </section>
  );
}

function ModuleFrame({ slug, children }: { slug: ModuleSlug; children: React.ReactNode }) {
  const module = MODULE_BY_SLUG[slug];
  const number = String(MODULES.findIndex((item) => item.slug === slug) + 1).padStart(2, "0");
  return (
    <main className="observatory min-h-full">
      <div className="page-wrap max-w-[1600px]">
        <header className="intro flex flex-col items-start justify-between gap-5 md:flex-row md:items-end">
          <div className="min-w-0">
            <div className="eyebrow"><IconSparkles size={14} />{module.group}</div>
            <h1>{module.title}<span>.</span></h1>
            <p className="max-w-2xl text-sm leading-relaxed">{module.summary}</p>
          </div>
          <div className="shrink-0 border-l border-[#343147] pl-4 text-left md:text-right"><span className="block text-[9px] font-bold tracking-[1.2px] text-[#777489]">STELLARLAB FIELD GUIDE</span><strong className="mt-1 block font-mono text-lg font-medium text-[#d0c6ff]">{number}<span className="text-[#777489]"> / 13</span></strong></div>
        </header>
        {children}
        <RelatedModules current={slug} />
        <footer className="flex flex-col gap-2 py-7 text-[9px] font-semibold tracking-[1px] text-[#777489] sm:flex-row sm:items-center sm:justify-between"><span><IconSparkles className="mr-1 inline text-[#b5a4ff]" size={13} />STELLARLAB <i className="not-italic text-[#aaa6ba]">— A LITTLE CLOSER TO THE COSMOS</i></span><span>EDUCATIONAL MODEL · NOT LIVE OBSERVATIONAL DATA</span></footer>
      </div>
    </main>
  );
}

const FORMATION_STAGES = [
  { title: "Molecular cloud", time: "Before collapse", detail: "Cold gas and dust occupy a large, low-density region. Turbulence and magnetic fields help shape the cloud; gravity can win in locally dense pockets.", temperature: "~10–20 K", marker: "CLOUD" },
  { title: "Gravitational contraction", time: "~10⁵–10⁶ years", detail: "A sufficiently dense region contracts. As it shrinks, gravitational energy is converted to heat and the densest material gathers toward a centre.", temperature: "Rising", marker: "COLLAPSE" },
  { title: "Protostar + disk", time: "~10⁵ years", detail: "Infalling material forms a protostar and a rotating accretion disk. Outflows can carry away angular momentum and some of the surrounding gas.", temperature: "Core warms", marker: "PROTOSTAR" },
  { title: "Pre-main sequence", time: "~10⁶–10⁷ years", detail: "The young object continues contracting and becomes hotter. For a Sun-like star, hydrogen fusion begins once the core reaches the conditions needed for sustained fusion.", temperature: "Millions of K", marker: "IGNITION" },
  { title: "Main sequence", time: "Long-lived stable phase", detail: "Hydrogen fusion supplies energy in the core. The star settles into a balance between inward gravity and outward pressure from hot gas and radiation.", temperature: "Stable core", marker: "STAR" },
];

function StarFormationPage() {
  const [stage, setStage] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [densityExponent, setDensityExponent] = useState(3);
  useEffect(() => {
    if (!playing) return;
    if (stage >= FORMATION_STAGES.length - 1) { setPlaying(false); return; }
    const timer = window.setTimeout(() => setStage((current) => current + 1), 1800);
    return () => window.clearTimeout(timer);
  }, [playing, stage]);
  const density = 10 ** densityExponent;
  const rho = 2.8 * 1.6735575e-27 * density * 1e6;
  const freeFallMyr = Math.sqrt((3 * Math.PI) / (32 * 6.6743e-11 * rho)) / (365.25 * 24 * 3600 * 1e6);
  const current = FORMATION_STAGES[stage]!;
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,1.5fr)_minmax(280px,0.8fr)]">
    <Panel>
      <SectionKicker>FROM CLOUD TO STAR · INTERACTIVE SEQUENCE</SectionKicker>
      <div className="mt-5 grid gap-5 md:grid-cols-[minmax(0,1fr)_minmax(220px,0.85fr)] md:items-center">
        <div className="relative grid min-h-56 place-items-center overflow-hidden rounded-lg border border-[#292838] bg-[#0c0c17]">
          <div className="absolute inset-0 opacity-50" style={{ backgroundImage: "radial-gradient(circle at 50% 50%, #4b3f73 0, transparent 40%), radial-gradient(circle at 30% 30%, #373052 0, transparent 28%)" }} />
          <svg viewBox="0 0 320 220" className="relative w-full max-w-sm" role="img" aria-label={`Conceptual illustration of the ${current.title.toLowerCase()} stage of star formation`}>
            <circle cx="160" cy="110" r={stage < 2 ? 68 - stage * 8 : 50 - Math.min(stage - 2, 2) * 7} fill={stage < 2 ? "#6c5a96" : "#ad9df1"} opacity={stage < 2 ? 0.13 : 0.12} />
            <circle cx="160" cy="110" r={stage < 2 ? 46 - stage * 7 : 25 - Math.min(stage - 2, 2) * 2} fill={stage < 2 ? "#9385c7" : "#e4d9ff"} opacity={stage < 2 ? 0.24 : 0.72} />
            {stage >= 2 && <><ellipse cx="160" cy="110" rx="87" ry="22" fill="none" stroke="#b4a0ff" strokeWidth="1.5" opacity=".5" transform="rotate(-18 160 110)" /><circle cx="160" cy="110" r="8" fill="#fff0c1" /></>}
            {Array.from({ length: 14 }, (_, index) => <circle key={index} cx={32 + ((index * 53) % 256)} cy={22 + ((index * 31) % 176)} r={index % 4 === 0 ? 1.7 : 1} fill="#d8d3ea" opacity={index % 3 === 0 ? ".8" : ".35"} />)}
            <text x="160" y="202" fill="#8f89a4" textAnchor="middle" fontSize="9" letterSpacing="2">{current.marker} · CONCEPTUAL MODEL</text>
          </svg>
        </div>
        <div><span className="font-mono text-[10px] tracking-[1.1px] text-[#a69abe]">STAGE 0{stage + 1} / 05 · {current.time.toUpperCase()}</span><h2 className="mt-2 text-xl font-semibold tracking-tight text-[#f0edf9]">{current.title}</h2><p className="mt-2 text-sm leading-relaxed text-[#a9a5b7]">{current.detail}</p><p className="mt-4 text-xs text-[#c4b8ff]">Core condition: {current.temperature}</p></div>
      </div>
      <div className="mt-5 grid gap-2 sm:grid-cols-5" aria-label="Star formation timeline">{FORMATION_STAGES.map((item, index) => <button key={item.title} type="button" aria-pressed={stage === index} onClick={() => { setStage(index); setPlaying(false); }} className={`rounded-md border px-3 py-2 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff] ${stage === index ? "border-[#a493e7] bg-[#29233e] text-[#f0edf9]" : "border-[#292838] bg-[#10101a] text-[#9995a8] hover:border-[#5b5277]"}`}><span className="block font-mono text-[9px] text-[#aaa0d0]">0{index + 1}</span><span className="mt-1 block text-[11px] leading-snug">{item.title}</span></button>)}</div>
      <div className="mt-4 flex gap-2"><Button type="button" size="sm" onClick={() => { if (stage >= FORMATION_STAGES.length - 1) setStage(0); setPlaying((current) => !current); }} className="bg-[#b5a4ff] text-[#171321] hover:bg-[#d0c3ff]">{playing ? <IconPlayerPauseFilled size={15} className="mr-1.5" /> : <IconPlayerPlayFilled size={15} className="mr-1.5" />}{playing ? "Pause timeline" : "Play timeline"}</Button><Button type="button" variant="outline" size="sm" onClick={() => { setPlaying(false); setStage(0); }} className="border-[#4c4563] bg-[#171522] text-[#e0d9f0] hover:bg-[#242036]"><IconRefresh size={14} className="mr-1.5" />Restart</Button></div>
    </Panel>
    <Panel>
      <SectionKicker>COLLAPSE TIMESCALE</SectionKicker>
      <h2 className="mt-4 text-lg font-semibold text-[#efedf9]">Density changes the clock</h2>
      <p className="mt-1 text-xs leading-relaxed text-[#9793a6]">Set a representative molecular-hydrogen number density to estimate the idealized free-fall time.</p>
      <div className="mt-5"><RangeField id="cloud-density" label="Number density" value={densityExponent} min={2} max={6} step={0.1} format={(value) => `${(10 ** value).toExponential(1)} cm⁻³`} onChange={setDensityExponent} /></div>
      <div className="mt-5 rounded-md border border-[#332e49] bg-[#181523] p-4"><span className="text-[10px] font-bold tracking-[1px] text-[#9792a9]">IDEAL FREE-FALL TIME</span><strong className="mt-1 block font-mono text-2xl font-medium text-[#d3c8ff]">{freeFallMyr.toFixed(2)} <span className="text-sm">Myr</span></strong><p className="mt-2 font-mono text-xs text-[#aaa5bb]">t<sub>ff</sub> = √(3π / 32 Gρ)</p></div>
      <Note>Assumes a uniform, pressure-free sphere with ρ ≈ 2.8 m<sub>H</sub> n<sub>H₂</sub> (helium included). Real clouds are turbulent, magnetized, and structured, so this is a reference timescale—not a star-formation forecast.</Note>
      <div className="mt-4 flex items-center gap-2 text-xs text-[#9b96aa]"><IconClock size={15} className="text-[#b5a4ff]" /> Next: compare a star’s temperature and luminosity on the <Link className="text-[#c9bcff] underline decoration-[#66598e] underline-offset-2" to="/hr-diagram">H–R diagram</Link>.</div>
    </Panel>
  </div>;
}

const HR_POINTS = [
  { name: "Red dwarf", temp: 3200, luminosity: 0.02, region: "Cool, faint main sequence" },
  { name: "Sun-like star", temp: 5772, luminosity: 1, region: "Main sequence" },
  { name: "Vega-like star", temp: 9600, luminosity: 40, region: "Hot main sequence" },
  { name: "Blue giant", temp: 18000, luminosity: 10000, region: "Hot, luminous giant" },
  { name: "Red giant", temp: 3900, luminosity: 120, region: "Cool, luminous giant" },
  { name: "Red supergiant", temp: 3600, luminosity: 100000, region: "Cool, very luminous supergiant" },
  { name: "White dwarf", temp: 12000, luminosity: 0.01, region: "Hot, compact remnant" },
] as const;

function hrX(temperature: number) { return 46 + (Math.log10(40000) - Math.log10(Math.max(2500, Math.min(40000, temperature)))) / (Math.log10(40000) - Math.log10(2500)) * 446; }
function hrY(luminosity: number) { return 24 + (6 - Math.log10(Math.max(1e-4, Math.min(1e6, luminosity)))) / 10 * 226; }

function HRDiagramPage() {
  const [selected, setSelected] = useState(1);
  const star = HR_POINTS[selected]!;
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,1.55fr)_minmax(270px,0.7fr)]">
    <Panel>
      <div className="flex flex-wrap items-start justify-between gap-3"><div><SectionKicker>STELLAR POPULATIONS · SELECT A POINT</SectionKicker><h2 className="mt-3 text-lg font-semibold text-[#efedf9]">Temperature and luminosity</h2></div><div className="flex items-center gap-2 text-[10px] text-[#9995a8]"><span className="h-2 w-2 rounded-full bg-[#b7a8ff]" />REFERENCE POINTS</div></div>
      <div className="mt-4 overflow-x-auto"><svg viewBox="0 0 530 300" className="min-w-[420px] w-full" role="img" aria-label="Interactive Hertzsprung–Russell diagram. Luminosity increases upward; temperature decreases from left to right.">
        {[24, 69, 114, 159, 204, 249].map((y, index) => <g key={y}><line x1="46" x2="492" y1={y} y2={y} stroke="#302d40" strokeDasharray="3 5" /><text x="40" y={y + 3} fill="#838095" textAnchor="end" fontSize="9">{["10⁶", "10⁴", "10²", "1", "10⁻²", "10⁻⁴"][index]}</text></g>)}
        {[46, 157, 269, 380, 492].map((x, index) => <g key={x}><line x1={x} x2={x} y1="24" y2="250" stroke="#242233" strokeDasharray="3 5" /><text x={x} y="268" fill="#858196" textAnchor="middle" fontSize="9">{["40k", "20k", "10k", "5k", "2.5k"][index]}</text></g>)}
        <text x="52" y="44" fill="#706b82" fontSize="9" letterSpacing="1">SUPERGIANTS</text><text x="361" y="91" fill="#706b82" fontSize="9" letterSpacing="1">GIANTS</text><text x="55" y="225" fill="#706b82" fontSize="9" letterSpacing="1">WHITE DWARFS</text>
        <path d="M 77 49 C 135 78 196 123 253 157 S 381 201 467 234" fill="none" stroke="#a99afb" strokeWidth="18" opacity=".08" /><path d="M 77 49 C 135 78 196 123 253 157 S 381 201 467 234" fill="none" stroke="#a99afb" strokeWidth="1.5" strokeDasharray="4 5" opacity=".6" />
        {HR_POINTS.map((point, index) => <g key={point.name} role="button" tabIndex={0} aria-label={`Select ${point.name}, about ${point.temp.toLocaleString()} kelvin and ${point.luminosity} solar luminosities`} aria-pressed={selected === index} onClick={() => setSelected(index)} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); setSelected(index); } }} className="cursor-pointer outline-none"><circle cx={hrX(point.temp)} cy={hrY(point.luminosity)} r={selected === index ? 12 : 8} fill="#b6a6ff" opacity={selected === index ? ".18" : ".1"} /><circle cx={hrX(point.temp)} cy={hrY(point.luminosity)} r={selected === index ? 5 : 3.5} fill={selected === index ? "#eee8ff" : "#ad9cf6"} stroke={selected === index ? "#fff" : "#c2b5ff"} strokeWidth="1.5" /></g>)}
        <text x="269" y="290" fill="#9a96a9" textAnchor="middle" fontSize="10">EFFECTIVE TEMPERATURE (K) · HOTTER ←</text>
        <text x="13" y="140" fill="#9a96a9" textAnchor="middle" fontSize="9" transform="rotate(-90 13 140)">LUMINOSITY (L☉) · LOG SCALE</text>
      </svg></div>
      <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">{HR_POINTS.map((point, index) => <button key={point.name} type="button" aria-pressed={selected === index} onClick={() => setSelected(index)} className={`rounded border px-2 py-2 text-left text-[11px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff] ${selected === index ? "border-[#8d7ac8] bg-[#211d31] text-[#f0edf9]" : "border-[#292838] bg-[#10101a] text-[#a7a2b4] hover:border-[#5b5277]"}`}>{point.name}</button>)}</div>
      <Note>Axes are logarithmic; temperature runs hot-to-cool from left to right. Points are rounded illustrative reference parameters for teaching—not a live catalogue or a fit to observational data.</Note>
    </Panel>
    <Panel>
      <SectionKicker>SELECTED REGION</SectionKicker><h2 className="mt-4 text-xl font-semibold text-[#efedf9]">{star.name}</h2><p className="mt-1 text-sm text-[#aaa5b9]">{star.region}</p>
      <div className="mt-5 grid gap-3"><Metric label="Effective temperature" value={`${star.temp.toLocaleString()} K`} /><Metric label="Luminosity" value={`${star.luminosity.toLocaleString()} L☉`} /></div>
      <div className="mt-5 rounded-md border border-[#302c42] bg-[#171522] p-4"><h3 className="text-xs font-semibold text-[#d9d3e9]">How to read the diagram</h3><p className="mt-2 text-xs leading-relaxed text-[#a8a4b6]">A star’s location combines its surface temperature and total energy output. The main sequence runs from hot, luminous stars at upper left to cool, faint stars at lower right. Giants are luminous for their temperature; white dwarfs are hot but dim because they are small.</p></div>
      <Link to="/spectroscopy" className="mt-5 inline-flex items-center gap-2 text-sm text-[#c8bdff] underline decoration-[#655a8a] underline-offset-4">Measure temperature from light <IconArrowRight size={15} /></Link>
    </Panel>
  </div>;
}

function Metric({ label, value }: { label: string; value: string }) {
  return <div className="flex items-center justify-between gap-3 rounded-md border border-[#292838] bg-[#10101a] px-3 py-3"><span className="text-xs text-[#9995a8]">{label}</span><strong className="text-right font-mono text-sm font-medium text-[#e1dbf2]">{value}</strong></div>;
}

function BinaryStarsPage() {
  const [massA, setMassA] = useState("1.0");
  const [massB, setMassB] = useState("0.7");
  const [axis, setAxis] = useState("2.0");
  const [phase, setPhase] = useState(0);
  const [playing, setPlaying] = useState(false);
  const aMass = Number(massA), bMass = Number(massB), separation = Number(axis);
  const valid = [aMass, bMass, separation].every((value) => Number.isFinite(value) && value > 0 && value <= 1e5);
  const total = valid ? aMass + bMass : 0;
  const period = valid ? Math.sqrt(separation ** 3 / total) : 0;
  const radiusA = valid ? separation * bMass / total : 0;
  const radiusB = valid ? separation * aMass / total : 0;
  useEffect(() => {
    if (!playing) return;
    const timer = window.setInterval(() => setPhase((current) => (current + 0.025) % (Math.PI * 2)), 40);
    return () => window.clearInterval(timer);
  }, [playing]);
  const positionA = valid ? { x: 160 + 100 * (radiusA / separation) * Math.cos(phase), y: 105 + 42 * (radiusA / separation) * Math.sin(phase) } : { x: 115, y: 105 };
  const positionB = valid ? { x: 160 - 100 * (radiusB / separation) * Math.cos(phase), y: 105 - 42 * (radiusB / separation) * Math.sin(phase) } : { x: 205, y: 105 };
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,1.1fr)_minmax(300px,0.9fr)]">
    <Panel>
      <SectionKicker>NEWTONIAN TWO-BODY ORBIT</SectionKicker>
      <div className="mt-4 grid gap-3 sm:grid-cols-3"><NumberField id="binary-mass-a" label="Primary mass" unit="M☉" min={0.01} max={100000} value={massA} onChange={setMassA} /><NumberField id="binary-mass-b" label="Secondary mass" unit="M☉" min={0.01} max={100000} value={massB} onChange={setMassB} /><NumberField id="binary-axis" label="Relative semi-major axis" unit="AU" min={0.001} max={100000} value={axis} onChange={setAxis} /></div>
      <div className="mt-5 overflow-hidden rounded-lg border border-[#292838] bg-[#0c0c17]">
        <svg viewBox="0 0 320 210" className="w-full" role="img" aria-label={`Illustrative binary orbit, with masses ${valid ? `${aMass} and ${bMass} solar masses` : "not valid"}, around a shared centre of mass`}>
          <ellipse cx="160" cy="105" rx="100" ry="42" fill="none" stroke="#5a5078" strokeWidth="1" strokeDasharray="4 5" /><line x1="152" y1="105" x2="168" y2="105" stroke="#ddd3ff" strokeWidth="1" /><line x1="160" y1="97" x2="160" y2="113" stroke="#ddd3ff" strokeWidth="1" /><circle cx={positionA.x} cy={positionA.y} r={valid ? Math.min(18, 8 + Math.log10(aMass + 1) * 3) : 11} fill="#b4a1ff" opacity=".9" /><circle cx={positionB.x} cy={positionB.y} r={valid ? Math.min(16, 8 + Math.log10(bMass + 1) * 3) : 9} fill="#f2c989" opacity=".94" /><text x="160" y="178" fill="#858095" textAnchor="middle" fontSize="9" letterSpacing="1.5">COMMON CENTRE OF MASS</text><text x={positionA.x} y={positionA.y - 18} fill="#c9beea" textAnchor="middle" fontSize="9">A</text><text x={positionB.x} y={positionB.y - 16} fill="#e9d2aa" textAnchor="middle" fontSize="9">B</text>
        </svg>
      </div>
      <div className="mt-3 flex flex-wrap items-center justify-between gap-3"><p className="text-xs text-[#9995a8]">Orbital positions animate around the system barycentre.</p><div className="flex gap-2"><Button type="button" variant="outline" size="sm" onClick={() => { setPlaying(false); setPhase(0); }} className="border-[#4c4563] bg-[#171522] text-[#e0d9f0] hover:bg-[#242036]"><IconRefresh size={14} className="mr-1.5" />Restart</Button><Button type="button" variant="outline" size="sm" onClick={() => setPlaying((value) => !value)} aria-pressed={playing} className="border-[#4c4563] bg-[#171522] text-[#e0d9f0] hover:bg-[#242036]">{playing ? <IconPlayerPauseFilled size={14} className="mr-1.5" /> : <IconPlayerPlayFilled size={14} className="mr-1.5" />}{playing ? "Pause orbit" : "Animate orbit"}</Button></div></div>
    </Panel>
    <Panel>
      <SectionKicker>KEPLER’S THIRD LAW</SectionKicker><h2 className="mt-4 text-lg font-semibold text-[#efedf9]">A system’s orbit reveals its mass</h2>
      {valid ? <><div className="mt-4 rounded-md border border-[#332e49] bg-[#181523] p-4"><span className="text-[10px] font-bold tracking-[1px] text-[#9691a7]">RELATIVE ORBITAL PERIOD</span><strong className="mt-1 block font-mono text-2xl font-medium text-[#d3c8ff]">{period.toPrecision(4)} <span className="text-sm">years</span></strong><p className="mt-2 font-mono text-xs text-[#aaa5bb]">P² = a³ / (M<sub>A</sub> + M<sub>B</sub>)</p></div><div className="mt-3 grid gap-2 sm:grid-cols-2"><Metric label="A’s barycentric radius" value={`${radiusA.toPrecision(3)} AU`} /><Metric label="B’s barycentric radius" value={`${radiusB.toPrecision(3)} AU`} /></div><p className="mt-3 text-xs text-[#aaa5bb]">Mass ratio: M<sub>A</sub>/M<sub>B</sub> = { (aMass / bMass).toPrecision(3) } · the more massive star orbits closer to the barycentre.</p></> : <p role="alert" className="mt-4 rounded-md border border-[#744d68] bg-[#2a1825] p-3 text-sm text-[#ffd4dc]">Enter positive, finite masses and a positive orbital axis (each no greater than 100,000 in its stated unit).</p>}
      <Note>Uses the Newtonian two-body relation with a in AU, P in years, and both masses in M☉. The displayed orbit is a conceptual face-on ellipse, not an observed system; eccentricity and inclination are not modeled.</Note>
      <Link to="/calculators" className="mt-4 inline-flex items-center gap-2 text-sm text-[#c8bdff] underline decoration-[#655a8a] underline-offset-4">Open the Kepler and binary-mass calculators <IconArrowRight size={15} /></Link>
    </Panel>
  </div>;
}

const DEATH_PATHS = [
  { name: "White dwarf", range: "Low / intermediate initial mass", threshold: "Typically below ~8 M☉", outcome: "Outer layers drift away as a planetary nebula; the exposed carbon–oxygen core remains as a white dwarf. It cools over time and does not sustain core fusion.", color: "#c3baff", type: "compact" },
  { name: "Neutron star", range: "Massive star; surviving core is suitable", threshold: "Often around 8–20+ M☉", outcome: "Core collapse and a supernova can leave a neutron star when the remnant core does not exceed the maximum mass supported by neutron degeneracy and nuclear forces.", color: "#ffbd93", type: "compact" },
  { name: "Black hole", range: "Sufficiently massive collapsing core", threshold: "Massive progenitor; outcome varies", outcome: "If the collapsing core cannot be supported, it can form a black hole. Fallback, mass loss, metallicity, and binary interaction all affect the outcome.", color: "#9b8be8", type: "hole" },
];

function StellarDeathPage() {
  const [mass, setMass] = useState(12);
  const candidate = mass < 8 ? DEATH_PATHS[0]! : mass < 25 ? DEATH_PATHS[1]! : DEATH_PATHS[2]!;
  return <div className="grid gap-4">
    <Panel>
      <div className="grid gap-6 lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)] lg:items-center">
        <div><SectionKicker>THE ENDPOINT DEPENDS ON THE CORE</SectionKicker><h2 className="mt-4 text-xl font-semibold text-[#efedf9]">Change the birth mass</h2><p className="mt-2 max-w-xl text-sm leading-relaxed text-[#a9a5b7]">Set an illustrative zero-age mass to see a likely broad evolutionary channel. This is a teaching guide, not a deterministic remnant predictor.</p><div className="mt-5"><RangeField id="death-mass" label="Initial stellar mass" value={mass} min={0.5} max={40} step={0.5} format={(value) => `${value.toFixed(1)} M☉`} onChange={setMass} /></div></div>
        <div className="rounded-lg border border-[#292838] bg-[#0c0c17] p-5"><span className="text-[10px] font-bold tracking-[1.2px] text-[#8e899f]">LIKELY BROAD CHANNEL NEAR {mass.toFixed(1)} M☉</span><h3 className="mt-2 text-2xl font-semibold" style={{ color: candidate.color }}>{candidate.name}</h3><p className="mt-1 text-xs text-[#a9a4b7]">{candidate.threshold}</p><div className="my-5 flex items-center gap-2" aria-label="Simplified stellar-death sequence"><span className="rounded border border-[#39344c] bg-[#171522] px-2 py-2 text-[10px] text-[#ccc6dc]">FUEL EXHAUSTION</span><IconArrowRight size={15} className="text-[#8d86a0]" /><span className="rounded border border-[#39344c] bg-[#171522] px-2 py-2 text-[10px] text-[#ccc6dc]">CORE COLLAPSE / SHEDDING</span><IconArrowRight size={15} className="text-[#8d86a0]" /><span className="rounded border px-2 py-2 text-[10px]" style={{ borderColor: `${candidate.color}80`, color: candidate.color }}>{candidate.name.toUpperCase()}</span></div><p className="text-sm leading-relaxed text-[#b5b0c2]">{candidate.outcome}</p></div>
      </div>
    </Panel>
    <div className="grid gap-3 md:grid-cols-3">{DEATH_PATHS.map((path, index) => <Panel key={path.name} className="flex flex-col"><div className="flex items-center justify-between gap-3"><span className="font-mono text-[10px] tracking-[1px] text-[#858095]">OUTCOME 0{index + 1}</span><span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: path.color, boxShadow: `0 0 14px ${path.color}55` }} /></div><h3 className="mt-3 text-lg font-semibold" style={{ color: path.color }}>{path.name}</h3><p className="mt-1 text-xs text-[#9995a8]">{path.range}</p><p className="mt-4 flex-1 text-sm leading-relaxed text-[#b0acbd]">{path.outcome}</p><p className="mt-4 border-t border-[#302d40] pt-3 text-[11px] text-[#c3b8e8]">{path.threshold}</p></Panel>)}</div>
    <Note>Initial-mass boundaries are deliberately approximate. Metallicity, rotation, mass loss, binary mass transfer, and the final iron-core mass can change the route; a progenitor mass alone does not uniquely determine a remnant.</Note>
  </div>;
}

function BlackHolesPage() {
  const [mass, setMass] = useState(10);
  const [showScale, setShowScale] = useState(true);
  const [observerRadius, setObserverRadius] = useState(3);
  const [impactParameter, setImpactParameter] = useState(12);
  const solarMassKg = 1.98847e30;
  const c = 299792458;
  const radiusKm = 2 * 6.6743e-11 * mass * solarMassKg / (c * c) / 1000;
  const radiusEarths = radiusKm / 6371;
  const clockRate = Math.sqrt(1 - 1 / observerRadius);
  const lensingDegrees = (2 / impactParameter) * (180 / Math.PI);
  const rayBend = Math.min(36, lensingDegrees * 3);
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_minmax(300px,0.85fr)]">
    <Panel>
      <div className="flex flex-wrap items-start justify-between gap-3"><div><SectionKicker>EVENT HORIZON · SCHWARZSCHILD MODEL</SectionKicker><h2 className="mt-3 text-xl font-semibold text-[#efedf9]">How large is the horizon?</h2><p className="mt-1 text-sm text-[#a9a5b7]">Adjust the mass of an idealized, non-rotating black hole.</p></div><Button type="button" variant="ghost" size="sm" onClick={() => setShowScale((value) => !value)} aria-pressed={showScale} className="text-[#c9bcff] hover:bg-[#211d31]">{showScale ? "Hide scale" : "Show scale"}</Button></div>
      <div className="mt-5"><RangeField id="hole-mass" label="Black-hole mass" value={mass} min={1} max={100} step={1} format={(value) => `${value} M☉`} onChange={setMass} /></div>
      <div className="mt-5 grid gap-2 sm:grid-cols-2"><RangeField id="hole-observer-radius" label="Static observer radius" value={observerRadius} min={1.1} max={10} step={0.1} format={(value) => `${value.toFixed(1)} rₛ`} onChange={setObserverRadius} /><RangeField id="hole-lens-impact" label="Light impact parameter" value={impactParameter} min={5} max={30} step={1} format={(value) => `${value} rₛ`} onChange={setImpactParameter} /></div>
      <div className="mt-5 grid min-h-[220px] place-items-center overflow-hidden rounded-lg border border-[#292838] bg-[#0b0b13]">
        <svg viewBox="0 0 420 240" className="w-full max-w-xl" role="img" aria-label="Conceptual accretion disk surrounding a black hole; drawn to explain structure, not to scale">
          <defs><radialGradient id="hole-glow"><stop offset="0" stopColor="#0b0b13" /><stop offset=".45" stopColor="#0b0b13" /><stop offset=".57" stopColor="#ffa75f" /><stop offset=".68" stopColor="#b374cb" stopOpacity=".72" /><stop offset="1" stopColor="#554680" stopOpacity="0" /></radialGradient></defs>
          <ellipse cx="210" cy="118" rx="155" ry="39" fill="none" stroke="#615080" strokeWidth="18" opacity=".28" transform="rotate(-14 210 118)" /><ellipse cx="210" cy="118" rx="139" ry="25" fill="none" stroke="#f4aa68" strokeWidth="4" opacity=".75" transform="rotate(-14 210 118)" /><ellipse cx="210" cy="118" rx="115" ry="19" fill="none" stroke="#bd8de6" strokeWidth="2" opacity=".72" transform="rotate(-14 210 118)" /><path d={`M 30 45 C 110 45 126 ${52 + rayBend} 160 ${79 + rayBend} C 190 ${96 + rayBend} 230 ${96 + rayBend} 260 ${79 + rayBend} C 294 ${52 + rayBend} 310 45 390 45`} fill="none" stroke="#e9dcff" strokeWidth="1.5" opacity=".84" /><circle cx="30" cy="45" r="3" fill="#fff0c4" /><circle cx="390" cy="45" r="3" fill="#fff0c4" /><circle cx="210" cy="118" r="70" fill="url(#hole-glow)" opacity=".65" /><circle cx="210" cy="118" r={Math.max(7, Math.min(29, radiusKm / 3))} fill="#05050a" /><circle cx="210" cy="118" r={Math.max(10, Math.min(34, radiusKm / 2.7))} fill="none" stroke="#e1d8ff" strokeDasharray="3 4" strokeWidth="1.2" /><text x="210" y="194" fill="#8d879e" textAnchor="middle" fontSize="9" letterSpacing="1.4">LIGHT BENDING + ACCRETION · SCHEMATIC</text>
          {showScale && <g><line x1="55" x2="135" y1="216" y2="216" stroke="#ddd3ff" strokeWidth="2" /><line x1="55" x2="55" y1="211" y2="221" stroke="#ddd3ff" /><line x1="135" x2="135" y1="211" y2="221" stroke="#ddd3ff" /><text x="95" y="232" fill="#aaa4bb" textAnchor="middle" fontSize="9">VISUAL SCALE VARIES</text></g>}
        </svg>
      </div>
    </Panel>
    <Panel>
      <SectionKicker>CALCULATED INSTANTLY</SectionKicker><div className="mt-4 rounded-md border border-[#332e49] bg-[#181523] p-4"><span className="text-[10px] font-bold tracking-[1px] text-[#9691a7]">SCHWARZSCHILD RADIUS</span><strong className="mt-1 block font-mono text-2xl font-medium text-[#d3c8ff]">{radiusKm.toFixed(2)} <span className="text-sm">km</span></strong><p className="mt-2 font-mono text-xs text-[#aaa5bb]">r<sub>s</sub> = 2GM / c²</p></div>
      <div className="mt-3 grid gap-2"><Metric label="Earth radii (comparison)" value={`${radiusEarths.toFixed(5)} R⊕`} /><Metric label="Mass used" value={`${mass} M☉`} /><Metric label="Static clock rate vs. far away" value={`${clockRate.toFixed(4)}×`} /><Metric label="Weak-field light deflection" value={`${lensingDegrees.toFixed(2)}°`} /></div>
      <div className="mt-4 grid gap-2 sm:grid-cols-2"><div className="rounded-md border border-[#302c42] bg-[#11111b] p-3"><span className="font-mono text-xs text-[#ded7f2]">dτ/dt = √(1 − rₛ/r)</span><p className="mt-1 text-[10px] leading-relaxed text-[#a8a4b6]">Schwarzschild clock-rate ratio for a static observer.</p></div><div className="rounded-md border border-[#302c42] bg-[#11111b] p-3"><span className="font-mono text-xs text-[#ded7f2]">α ≈ 2rₛ/b</span><p className="mt-1 text-[10px] leading-relaxed text-[#a8a4b6]">Weak-field bending estimate at impact parameter b.</p></div></div>
      <p className="mt-4 text-sm leading-relaxed text-[#aaa5b8]">The event horizon is a boundary in spacetime, not a solid surface. In this idealized Schwarzschild solution, the radius scales linearly with mass.</p>
      <Note>Assumes an isolated, uncharged, non-rotating black hole. A static observer cannot hover at the horizon. The deflection formula is only a weak-field approximation; close light paths need full relativistic ray tracing. The disk illustration is schematic and carries no observational data.</Note>
      <Link to="/relativity" className="mt-4 inline-flex items-center gap-2 text-sm text-[#c8bdff] underline decoration-[#655a8a] underline-offset-4">Explore relativistic effects <IconArrowRight size={15} /></Link>
    </Panel>
  </div>;
}

const SPECTRAL_CLASSES = [
  { type: "O", temperature: 30000, colour: "#a7c7ff", feature: "Strong ionized helium; hydrogen lines are weaker." },
  { type: "B", temperature: 15000, colour: "#bcd3ff", feature: "Neutral helium lines are prominent; hydrogen lines are strong." },
  { type: "A", temperature: 9000, colour: "#e4e8ff", feature: "Balmer hydrogen lines are especially prominent." },
  { type: "F", temperature: 7000, colour: "#fff0d5", feature: "Hydrogen weakens; ionized calcium and metals become more visible." },
  { type: "G", temperature: 5800, colour: "#fff0ad", feature: "Metal lines strengthen; the solar spectrum is a familiar G-type example." },
  { type: "K", temperature: 4500, colour: "#ffc98d", feature: "Neutral metal lines and molecular features become stronger." },
  { type: "M", temperature: 3200, colour: "#ff9c7c", feature: "Molecular bands, especially titanium oxide in many stars, are important." },
] as const;
const LINE_OPTIONS = [
  { name: "Hydrogen Hα", wavelength: 656.28, short: "Hα" },
  { name: "Hydrogen Hβ", wavelength: 486.13, short: "Hβ" },
  { name: "Sodium D doublet", wavelength: 589.29, short: "Na D" },
  { name: "Calcium K", wavelength: 393.37, short: "Ca K" },
] as const;

function SpectroscopyPage() {
  const [classIndex, setClassIndex] = useState(4);
  const [lineIndex, setLineIndex] = useState(0);
  const [lineMode, setLineMode] = useState<"absorption" | "emission">("absorption");
  const spectral = SPECTRAL_CLASSES[classIndex]!;
  const selectedLine = LINE_OPTIONS[lineIndex]!;
  const curve = useMemo(() => {
    const points = Array.from({ length: 48 }, (_, index) => {
      const wavelength = 350 + index * (550 / 47);
      const metres = wavelength * 1e-9;
      const exponent = 1.4387769e-2 / (metres * spectral.temperature);
      const radiance = 1 / (metres ** 5 * Math.expm1(exponent));
      return { wavelength, radiance: Number.isFinite(radiance) ? radiance : 0 };
    });
    const maximum = Math.max(...points.map((point) => point.radiance));
    return points.map((point) => `${42 + ((point.wavelength - 350) / 550) * 390},${194 - (maximum ? point.radiance / maximum : 0) * 150}`).join(" ");
  }, [spectral.temperature]);
  const lineX = 42 + ((selectedLine.wavelength - 350) / 550) * 390;
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,1.2fr)_minmax(280px,0.8fr)]">
    <Panel>
      <SectionKicker>CONTINUUM + SPECTRAL FINGERPRINT</SectionKicker><div className="mt-4 flex flex-wrap items-end justify-between gap-3"><div><h2 className="text-xl font-semibold text-[#efedf9]">A star’s light, spread out</h2><p className="mt-1 text-xs text-[#9d98aa]">Choose a broad spectral class and a reference spectral line.</p></div><span className="rounded border border-[#39344c] bg-[#171522] px-2.5 py-1.5 font-mono text-xs text-[#d3c8ff]">CLASS {spectral.type}</span></div>
      <div className="mt-4 flex items-center gap-2" role="group" aria-label="Spectral line type">{(["absorption", "emission"] as const).map((mode) => <button key={mode} type="button" aria-pressed={lineMode === mode} onClick={() => setLineMode(mode)} className={`rounded border px-3 py-1.5 text-[10px] capitalize focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff] ${lineMode === mode ? "border-[#8978bb] bg-[#28233b] text-[#ece5ff]" : "border-[#302d40] text-[#9994a8] hover:border-[#5b5277]"}`}>{mode}</button>)}</div>
      <div className="mt-3 overflow-x-auto rounded-lg border border-[#292838] bg-[#0b0b13] p-2"><svg viewBox="0 0 460 240" className="min-w-[390px] w-full" role="img" aria-label={`Normalized blackbody continuum for a ${spectral.type}-class example at ${spectral.temperature} kelvin; ${selectedLine.name} reference wavelength shown as ${lineMode}`}>
        {[44, 94, 144, 194].map((y, index) => <g key={y}><line x1="42" x2="432" y1={y} y2={y} stroke="#2b2939" strokeDasharray="3 5" /><text x="35" y={y + 3} fill="#817c91" textAnchor="end" fontSize="8">{100 - index * 25}%</text></g>)}
        <polyline points={curve} fill="none" stroke={spectral.colour} strokeWidth="2.5" />
        <line x1={lineX} x2={lineX} y1={lineMode === "emission" ? 55 : 42} y2={lineMode === "emission" ? 194 : 194} stroke={lineMode === "emission" ? "#ffca88" : "#d8b5ff"} strokeWidth={lineMode === "emission" ? 2 : 1.5} strokeDasharray={lineMode === "emission" ? undefined : "4 4"} /><text x={Math.min(414, Math.max(58, lineX))} y="34" fill={lineMode === "emission" ? "#ffca88" : "#d8b5ff"} textAnchor="middle" fontSize="9">{selectedLine.short}</text>
        <text x="42" y="216" fill="#858095" fontSize="9">350 nm · NEAR UV</text><text x="432" y="216" fill="#858095" textAnchor="end" fontSize="9">900 nm · NEAR IR</text><text x="237" y="233" fill="#9a96a9" textAnchor="middle" fontSize="9">WAVELENGTH</text>
      </svg></div>
      <Note>The curve is a normalized Planck blackbody continuum. The selected rest wavelength is marked for context; the drawing does not synthesize a real stellar spectrum, line depth, Doppler shift, or instrument response.</Note>
    </Panel>
    <Panel>
      <SectionKicker>CLASSIFY THE CONTINUUM</SectionKicker><h2 className="mt-4 text-lg font-semibold text-[#efedf9]">Choose a spectral class</h2>
      <div className="mt-3 grid grid-cols-7 gap-1.5" role="group" aria-label="Spectral class">{SPECTRAL_CLASSES.map((item, index) => <button key={item.type} type="button" aria-pressed={classIndex === index} onClick={() => setClassIndex(index)} className={`rounded border py-2.5 font-mono text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff] ${classIndex === index ? "border-[#a493e7] bg-[#29233e]" : "border-[#292838] bg-[#10101a] hover:border-[#5b5277]"}`} style={{ color: item.colour }}>{item.type}</button>)}</div>
      <div className="mt-4 grid gap-2"><Metric label="Representative temperature" value={`${spectral.temperature.toLocaleString()} K`} /><div className="rounded-md border border-[#292838] bg-[#10101a] p-3"><span className="text-[10px] font-bold tracking-[1px] text-[#9691a7]">CLASS CLUE</span><p className="mt-2 text-sm leading-relaxed text-[#bbb6c8]">{spectral.feature}</p></div></div>
      <label htmlFor="spectral-line" className="mt-4 block text-xs font-medium text-[#c9c5d8]">Reference absorption line</label><select id="spectral-line" value={lineIndex} onChange={(event) => setLineIndex(Number(event.currentTarget.value))} className="mt-1.5 h-10 w-full rounded-md border border-[#343147] bg-[#0e0e18] px-3 text-sm text-[#ece8f4] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff]">{LINE_OPTIONS.map((line, index) => <option key={line.name} value={index}>{line.name} · {line.wavelength.toFixed(2)} nm</option>)}</select>
      <div className="mt-4 rounded-md border border-[#302c42] bg-[#171522] p-4"><h3 className="text-xs font-semibold text-[#d9d3e9]">What a spectrum can tell us</h3><p className="mt-2 text-xs leading-relaxed text-[#a8a4b6]">Continuum shape constrains temperature. Patterned absorption or emission lines identify atoms and ions; their shifts can also reveal radial motion. Abundances and conditions require calibrated spectral modeling.</p></div>
    </Panel>
  </div>;
}

const SOLAR_LAYERS = [
  { name: "Core", radius: "0–0.25 R☉", temperature: "~15 million K", detail: "Hydrogen fusion through the proton–proton chain supplies most of the Sun’s energy. The core is dense and hot; energy leaves chiefly as photons that are repeatedly absorbed and re-emitted." },
  { name: "Radiative zone", radius: "~0.25–0.70 R☉", temperature: "~2–7 million K", detail: "Energy is transported mainly by radiation through this stable region. A photon’s journey outward is a long random walk rather than a straight flight." },
  { name: "Convective zone", radius: "~0.70–1.00 R☉", temperature: "~2 million K to 5,800 K", detail: "Hot plasma rises and cooler plasma sinks, carrying energy by convection. The visible granulation pattern is the small-scale surface expression of this motion." },
  { name: "Photosphere", radius: "Visible surface", temperature: "~5,800 K", detail: "The photosphere is the layer from which most visible sunlight escapes. Sunspots are cooler, magnetically structured regions seen against it." },
  { name: "Chromosphere", radius: "Above photosphere", temperature: "~4,500 K upward", detail: "A thin atmospheric layer above the photosphere. Its temperature rises with height, and prominences trace magnetic structures extending from the solar surface." },
  { name: "Corona", radius: "Extended atmosphere", temperature: "~1–3 million K", detail: "The tenuous outer atmosphere is much hotter than the visible surface. Magnetic reconnection and wave heating are important candidate contributors to coronal heating." },
] as const;

function SolarResearchPage() {
  const [layerIndex, setLayerIndex] = useState(0);
  const [flareScale, setFlareScale] = useState(2);
  const layer = SOLAR_LAYERS[layerIndex]!;
  const flareEnergy = 10 ** (20 + flareScale);
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_minmax(300px,0.88fr)]">
    <Panel>
      <SectionKicker>SOLAR INTERIOR & ATMOSPHERE</SectionKicker><h2 className="mt-3 text-xl font-semibold text-[#efedf9]">Select a layer of the Sun</h2>
      <div className="mt-5 grid gap-5 md:grid-cols-[minmax(190px,0.75fr)_minmax(0,1fr)] md:items-center">
        <div className="grid place-items-center rounded-lg border border-[#292838] bg-[#0c0c17] p-5"><svg viewBox="0 0 260 250" className="w-full max-w-[270px]" role="img" aria-label={`Schematic cross-section of the Sun highlighting the ${layer.name}`}>
          {[{ r: 104, color: "#8b6047" }, { r: 92, color: "#d48c4c" }, { r: 72, color: "#f0b95f" }, { r: 54, color: "#e8cf71" }, { r: 28, color: "#fff0a8" }, { r: 13, color: "#fff7d0" }].map((circle, index) => <circle key={index} cx="130" cy="118" r={circle.r} fill={circle.color} opacity={layerIndex === 5 || layerIndex === 4 ? 0.4 + index * 0.06 : 0.24 + index * 0.1} stroke={5 - index === layerIndex ? "#fff4c0" : "none"} strokeWidth={5 - index === layerIndex ? 2.5 : 0} />)}
          <circle cx="130" cy="118" r="112" fill="none" stroke={layerIndex >= 4 ? "#b9a8ff" : "#715b77"} strokeWidth={layerIndex >= 4 ? 5 : 2} opacity=".7" /><circle cx="62" cy="111" r="7" fill="#6e493d" opacity=".68" /><circle cx="185" cy="162" r="5" fill="#7a4d3b" opacity=".6" />
          <path d="M 155 37 C 185 16, 204 30, 213 15" fill="none" stroke="#f3bd90" strokeWidth="2" opacity=".8" /><path d="M 162 36 C 190 7, 212 31, 227 13" fill="none" stroke="#b39aff" strokeWidth="1.5" opacity=".75" />
          <text x="130" y="242" fill="#8f89a4" textAnchor="middle" fontSize="9" letterSpacing="1.5">NOT TO SCALE · CONCEPTUAL</text>
        </svg></div>
        <div><span className="font-mono text-[10px] tracking-[1px] text-[#aba1c8]">LAYER 0{layerIndex + 1} / 06 · {layer.radius}</span><h3 className="mt-2 text-xl font-semibold text-[#efedf9]">{layer.name}</h3><p className="mt-1 text-sm text-[#c5b9f4]">Typical temperature: {layer.temperature}</p><p className="mt-3 text-sm leading-relaxed text-[#aaa5b8]">{layer.detail}</p></div>
      </div>
      <div className="mt-5 grid grid-cols-2 gap-2 sm:grid-cols-3">{SOLAR_LAYERS.map((item, index) => <button key={item.name} type="button" aria-pressed={layerIndex === index} onClick={() => setLayerIndex(index)} className={`rounded border px-3 py-2 text-left text-xs focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff] ${layerIndex === index ? "border-[#9b89df] bg-[#26213a] text-[#f0edf9]" : "border-[#292838] bg-[#10101a] text-[#a6a1b3] hover:border-[#5b5277]"}`}>{item.name}</button>)}</div>
    </Panel>
    <Panel>
      <SectionKicker>MAGNETIC ACTIVITY · CONCEPTUAL</SectionKicker><h2 className="mt-4 text-lg font-semibold text-[#efedf9]">Flare energy scale</h2><p className="mt-1 text-xs leading-relaxed text-[#9d98aa]">Explore an illustrative total radiated-energy scale; this control is not a flare forecast or event record.</p>
      <div className="mt-5"><RangeField id="flare-scale" label="Order of magnitude" value={flareScale} min={0} max={5} step={1} format={(value) => `10${["²⁰", "²¹", "²²", "²³", "²⁴", "²⁵"][value] ?? "²⁰"} J`} onChange={setFlareScale} /></div>
      <div className="mt-5 rounded-md border border-[#39334d] bg-[#171522] p-4"><div className="flex items-center gap-2 text-[10px] font-bold tracking-[1px] text-[#a49cb9]"><IconFlare size={15} className="text-[#ffc17f]" />ILLUSTRATIVE TOTAL ENERGY</div><strong className="mt-2 block font-mono text-2xl font-medium text-[#f2d2aa]">{flareEnergy.toExponential(0)} <span className="text-sm">J</span></strong><p className="mt-2 text-xs text-[#a8a3b4]">Solar flares span a broad range of energy estimates depending on the method and energy channel counted.</p></div>
      <div className="mt-4 rounded-md border border-[#302c42] bg-[#11111b] p-4"><h3 className="text-xs font-semibold text-[#d9d3e9]">What researchers measure</h3><ul className="mt-2 space-y-2 text-xs leading-relaxed text-[#a8a4b6]"><li>• Magnetic field structure and changes near active regions.</li><li>• Light across wavelengths before, during, and after an event.</li><li>• Solar-wind and energetic-particle conditions in the heliosphere.</li></ul></div>
      <Note>Layer dimensions and temperatures are rounded textbook ranges. The drawing is schematic; no live solar imagery, measurements, or alerts are included.</Note>
    </Panel>
  </div>;
}

const TELESCOPE_TYPES = [
  { name: "Refracting", band: "Visible / near infrared", description: "Lenses focus light to an eyepiece or detector. A closed tube is practical for many small optical instruments." },
  { name: "Reflecting", band: "Visible / infrared / ultraviolet", description: "Mirrors focus light and scale to large apertures without a massive objective lens." },
  { name: "Radio", band: "Radio wavelengths", description: "Antennas and dishes detect long-wavelength emission; arrays can combine signals for high angular resolution." },
  { name: "Infrared", band: "Infrared", description: "Sensitive infrared detectors study cool objects and wavelengths absorbed by Earth’s atmosphere, often from space." },
  { name: "Ultraviolet", band: "Ultraviolet", description: "UV observations trace hot stars and energetic processes; most UV astronomy requires instruments above the atmosphere." },
  { name: "X-ray", band: "X-ray", description: "X-rays reveal very hot gas and compact objects. Grazing-incidence optics focus them at shallow angles." },
  { name: "Gamma-ray", band: "Gamma rays", description: "Gamma-ray instruments use detector and indirect imaging techniques rather than ordinary lenses or mirrors." },
] as const;

function TelescopesPage() {
  const [aperture, setAperture] = useState("20");
  const [wavelength, setWavelength] = useState("550");
  const [focalLength, setFocalLength] = useState("1000");
  const [eyepieceLength, setEyepieceLength] = useState("25");
  const [kindIndex, setKindIndex] = useState(1);
  const telescope = TELESCOPE_TYPES[kindIndex]!;
  const focal = Number(focalLength), eyepiece = Number(eyepieceLength);
  const opticsValid = Number.isFinite(focal) && focal > 0 && focal <= 100000 && Number.isFinite(eyepiece) && eyepiece > 0 && eyepiece <= 10000;
  const d = Number(aperture) / 100;
  const lambda = Number(wavelength) * 1e-9;
  const valid = Number.isFinite(d) && d > 0 && d <= 1000 && Number.isFinite(lambda) && lambda > 0 && lambda <= 1e-2;
  const resolutionArcsec = valid ? 1.22 * lambda / d * 206264.806 : 0;
  const area = valid ? Math.PI * (d / 2) ** 2 : 0;
  const humanEyeArea = area / (Math.PI * (0.007 / 2) ** 2);
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)]">
    <Panel>
      <SectionKicker>APERTURE · RESOLUTION · LIGHT</SectionKicker><h2 className="mt-4 text-xl font-semibold text-[#efedf9]">Tune a simple telescope model</h2><p className="mt-1 text-sm leading-relaxed text-[#a9a5b7]">A larger aperture collects more light and, in the ideal diffraction limit, resolves finer angular detail.</p>
      <label htmlFor="telescope-type" className="mt-5 block text-xs font-medium text-[#c9c5d8]">Instrument type</label><select id="telescope-type" value={kindIndex} onChange={(event) => setKindIndex(Number(event.currentTarget.value))} className="mt-1.5 h-10 w-full rounded-md border border-[#343147] bg-[#0e0e18] px-3 text-sm text-[#ece8f4] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff]">{TELESCOPE_TYPES.map((item, index) => <option key={item.name} value={index}>{item.name} · {item.band}</option>)}</select><p className="mt-2 text-xs leading-relaxed text-[#a5a0b3]">{telescope.description}</p>
      <div className="mt-5 grid gap-3 sm:grid-cols-2"><NumberField id="telescope-aperture" label="Clear aperture" unit="cm" min={0.01} max={100000} value={aperture} onChange={setAperture} /><NumberField id="telescope-wavelength" label="Observed wavelength" unit="nm" min={1} max={1e7} value={wavelength} onChange={setWavelength} /><NumberField id="telescope-focal-length" label="Telescope focal length" unit="mm" min={0.01} max={100000} value={focalLength} onChange={setFocalLength} /><NumberField id="telescope-eyepiece-length" label="Eyepiece focal length" unit="mm" min={0.01} max={10000} value={eyepieceLength} onChange={setEyepieceLength} /></div>
      {valid ? <div className="mt-5 grid gap-2"><Metric label="Diffraction-limited resolution" value={`${resolutionArcsec.toPrecision(4)} arcsec`} /><Metric label="Geometric collecting area" value={`${area.toPrecision(4)} m²`} /><Metric label="Area vs 7 mm pupil" value={`${humanEyeArea.toPrecision(3)}×`} /></div> : <p role="alert" className="mt-4 rounded-md border border-[#744d68] bg-[#2a1825] p-3 text-sm text-[#ffd4dc]">Enter finite positive values within the supported ranges (aperture ≤ 1,000 m, wavelength ≤ 1 cm).</p>}
      {opticsValid ? <div className="mt-2 grid gap-2 sm:grid-cols-2"><Metric label="Focal ratio" value={`f/${(focal / (Number(aperture) * 10)).toFixed(2)}`} /><Metric label="Eyepiece magnification" value={`${(focal / eyepiece).toFixed(1)}×`} /></div> : <p role="alert" className="mt-2 text-xs text-[#ffd4dc]">Focal lengths must be finite and positive within their supported ranges.</p>}
      <Note>Uses θ ≈ 1.22 λ/D for a circular unobstructed aperture and A = π(D/2)². Values assume ideal optics and no atmospheric seeing, obstruction, detector, or tracking limits; the pupil comparison is geometric only.</Note>
    </Panel>
    <Panel>
      <SectionKicker>WHY APERTURE MATTERS</SectionKicker><div className="mt-4 grid min-h-52 place-items-center rounded-lg border border-[#292838] bg-[#0c0c17] p-4"><svg viewBox="0 0 460 205" className="w-full max-w-xl" role="img" aria-label={`Illustration comparing a ${aperture || "unknown"} centimeter telescope aperture with a small telescope aperture`}>
        <circle cx="130" cy="100" r={Math.max(15, Math.min(75, Number(aperture) / 5 || 15))} fill="#2b2541" stroke="#bcabff" strokeWidth="2" /><circle cx="130" cy="100" r={Math.max(5, Math.min(55, Number(aperture) / 7 || 5))} fill="#b8a6ff" opacity=".6" /><path d="M 250 74 Q 304 100 250 126" fill="none" stroke="#8679b3" strokeWidth="2" strokeDasharray="4 5" /><path d="M 250 65 Q 335 100 250 135" fill="none" stroke="#bcaeff" strokeWidth="1" opacity=".7" /><circle cx="359" cy="92" r="5" fill="#fff1c2" /><circle cx="378" cy="108" r="3" fill="#c8bbff" /><circle cx="397" cy="92" r="2" fill="#c8bbff" /><text x="130" y="190" fill="#9a96a9" textAnchor="middle" fontSize="9">COLLECTING APERTURE</text><text x="362" y="157" fill="#9a96a9" textAnchor="middle" fontSize="9">DISTANT SOURCES</text>
      </svg></div>
      <div className="mt-4 grid gap-3 sm:grid-cols-2"><div className="rounded-md border border-[#292838] bg-[#10101a] p-4"><IconTelescope size={19} className="text-[#c3b6ff]" /><h3 className="mt-3 text-sm font-semibold text-[#e6e1ef]">Light gathering</h3><p className="mt-1 text-xs leading-relaxed text-[#a5a0b3]">Collecting area grows with the square of diameter, so doubling D gives four times the geometric area.</p></div><div className="rounded-md border border-[#292838] bg-[#10101a] p-4"><IconChartDots3 size={19} className="text-[#c3b6ff]" /><h3 className="mt-3 text-sm font-semibold text-[#e6e1ef]">Angular resolution</h3><p className="mt-1 text-xs leading-relaxed text-[#a5a0b3]">At a fixed wavelength, doubling D halves the ideal Rayleigh angular separation.</p></div></div>
    </Panel>
  </div>;
}

function RelativityPage() {
  const [beta, setBeta] = useState(0.8);
  const [properHours, setProperHours] = useState("24");
  const [restLength, setRestLength] = useState("100");
  const [position, setPosition] = useState("1000000");
  const [coordinateSeconds, setCoordinateSeconds] = useState("0.005");
  const tau = Number(properHours), length = Number(restLength), x = Number(position), t = Number(coordinateSeconds);
  const valid = Number.isFinite(tau) && tau >= 0 && tau <= 1e9 && Number.isFinite(length) && length > 0 && length <= 1e12 && Number.isFinite(x) && Math.abs(x) <= 1e15 && Number.isFinite(t) && Math.abs(t) <= 1e9 && beta >= 0 && beta < 1;
  const gamma = valid ? 1 / Math.sqrt(1 - beta * beta) : 0;
  const transformedPosition = gamma * (x - beta * 299792458 * t);
  const transformedTime = gamma * (t - beta * x / 299792458);
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,0.85fr)_minmax(0,1.15fr)]">
    <Panel>
      <SectionKicker>SPECIAL RELATIVITY · INERTIAL FRAMES</SectionKicker><h2 className="mt-4 text-xl font-semibold text-[#efedf9]">Set the relative speed</h2><p className="mt-1 text-sm leading-relaxed text-[#a9a5b7]">The speed fraction β = v/c sets the Lorentz factor γ. At everyday speeds, γ is almost exactly one.</p>
      <div className="mt-5"><RangeField id="relativity-speed" label="Speed relative to Earth" value={beta} min={0} max={0.99} step={0.01} format={(value) => `${value.toFixed(2)} c`} onChange={setBeta} /></div>
      <div className="mt-5 grid gap-3 sm:grid-cols-2"><NumberField id="ship-time" label="Traveller proper time" unit="hours" min={0} max={1e9} value={properHours} onChange={setProperHours} /><NumberField id="rest-length" label="Rest length of object" unit="m" min={0.001} max={1e12} value={restLength} onChange={setRestLength} /><NumberField id="frame-position" label="Event position x" unit="m" value={position} onChange={setPosition} /><NumberField id="frame-time" label="Event time t" unit="s" value={coordinateSeconds} onChange={setCoordinateSeconds} /></div>
      <Note>Assumes constant relative speed in special relativity, with inertial observers and no gravitational effects. The Lorentz transform uses the selected event coordinates in the Earth frame; acceleration, turnaround, and clock synchronization are not modeled.</Note>
    </Panel>
    <Panel>
      <SectionKicker>FRAME COMPARISON</SectionKicker>{valid ? <><div className="mt-4 rounded-md border border-[#332e49] bg-[#181523] p-4"><span className="text-[10px] font-bold tracking-[1px] text-[#9691a7]">LORENTZ FACTOR</span><strong className="mt-1 block font-mono text-2xl font-medium text-[#d3c8ff]">γ = {gamma.toFixed(4)}</strong><p className="mt-2 font-mono text-xs text-[#aaa5bb]">γ = 1 / √(1 − v²/c²)</p></div><div className="mt-3 grid gap-2"><Metric label="Earth-frame coordinate time" value={`${(tau * gamma).toFixed(3)} h`} /><Metric label="Contracted length along motion" value={`${(length / gamma).toFixed(3)} m`} /><Metric label="Speed" value={`${(beta * 299792.458).toFixed(1)} km/s`} /></div><div className="mt-3 rounded-md border border-[#302c42] bg-[#11111b] p-4"><span className="text-[10px] font-bold tracking-[1px] text-[#9691a7]">LORENTZ-TRANSFORMED EVENT</span><p className="mt-2 font-mono text-xs leading-relaxed text-[#ded7f2]">x′ = γ(x − vt) = {transformedPosition.toPrecision(5)} m<br/>t′ = γ(t − vx/c²) = {transformedTime.toPrecision(5)} s</p></div><div className="mt-5 rounded-md border border-[#302c42] bg-[#11111b] p-4"><div className="flex items-center justify-between gap-2 text-[10px] text-[#9e99ad]"><span>REST LENGTH</span><span>EARTH-FRAME LENGTH</span></div><div className="mt-3 flex h-12 items-center justify-center rounded border border-[#8172b4] bg-[#332c4d] text-xs text-[#eee9ff]" style={{ width: `${Math.max(10, 100 / gamma)}%`, minWidth: "10%" }}>L = L₀ / γ</div></div></> : <p role="alert" className="mt-4 rounded-md border border-[#744d68] bg-[#2a1825] p-3 text-sm text-[#ffd4dc]">Enter finite non-negative time and positive length, and keep the speed below light speed.</p>}</Panel>
  </div>;
}

const GALAXY_TYPES = [
  { name: "Spiral", symbol: "S", description: "A flattened rotating disk with spiral arms and a central bulge. Gas and dust are concentrated in the disk, where star formation can continue.", stars: "Mixed ages", gas: "Usually present", activity: "Often ongoing in arms", shape: "spiral" },
  { name: "Barred spiral", symbol: "SB", description: "A spiral galaxy whose central bulge is crossed by a bar-shaped stellar structure. The bar can help redistribute gas toward central regions.", stars: "Mixed ages", gas: "Usually present", activity: "Often in disk and arms", shape: "barred" },
  { name: "Elliptical", symbol: "E", description: "A smooth, rounded to elongated stellar system with little visible disk structure. Many ellipticals contain older stellar populations and relatively little cold gas.", stars: "Often older-dominated", gas: "Often low", activity: "Often low", shape: "elliptical" },
  { name: "Irregular", symbol: "Irr", description: "A system without a regular large-scale spiral or elliptical outline. Interactions, small mass, and uneven gas distribution can contribute to irregular structure.", stars: "Varied", gas: "Varied; can be abundant", activity: "Can be patchy", shape: "irregular" },
] as const;

type GalaxyType = (typeof GALAXY_TYPES)[number];
function GalaxyGlyph({ galaxy, id }: { galaxy: GalaxyType; id: string }) {
  if (galaxy.shape === "elliptical") return <svg viewBox="0 0 220 150" className="w-full" role="img" aria-label={`Schematic ${galaxy.name} galaxy`}><defs><radialGradient id={id}><stop stopColor="#fff1c7" /><stop offset=".3" stopColor="#e5bd8a" /><stop offset="1" stopColor="#6b5876" stopOpacity="0" /></radialGradient></defs><ellipse cx="110" cy="72" rx="73" ry="46" fill={`url(#${id})`} /><ellipse cx="110" cy="72" rx="47" ry="27" fill="none" stroke="#f4dfb2" opacity=".38" transform="rotate(-18 110 72)" /></svg>;
  if (galaxy.shape === "irregular") return <svg viewBox="0 0 220 150" className="w-full" role="img" aria-label="Schematic irregular galaxy"><path d="M52 56 Q74 25 94 48 T133 39 Q161 50 151 75 T170 102 Q143 118 124 97 T84 109 Q54 96 64 78Z" fill="#ad9ae5" opacity=".26" stroke="#c0aff5" strokeWidth="1.5" />{[[79,60],[105,47],[135,67],[89,92],[127,99],[151,82]].map(([cx, cy], index) => <circle key={index} cx={cx} cy={cy} r={index % 2 ? 4 : 6} fill={index % 2 ? "#f3d398" : "#d7c3ff"} opacity=".8" />)}</svg>;
  return <svg viewBox="0 0 220 150" className="w-full" role="img" aria-label={`Schematic ${galaxy.name} galaxy`}><ellipse cx="110" cy="74" rx="88" ry="28" fill="none" stroke="#8075b0" strokeWidth="2" transform="rotate(-16 110 74)" /><path d="M49 65 C70 38 100 42 111 68 C122 92 145 105 174 87" fill="none" stroke="#d5c4ff" strokeWidth="6" opacity=".55" strokeLinecap="round" /><path d="M44 82 C67 108 96 101 108 77 C124 52 148 43 177 59" fill="none" stroke="#b1a0e8" strokeWidth="5" opacity=".48" strokeLinecap="round" /><circle cx="110" cy="74" r="14" fill="#ffe1a0" opacity=".9" />{galaxy.shape === "barred" && <rect x="88" y="69" width="44" height="10" rx="5" fill="#fff0c4" transform="rotate(-16 110 74)" />}</svg>;
}

function GalaxiesPage() {
  const [leftIndex, setLeftIndex] = useState(0);
  const [rightIndex, setRightIndex] = useState(2);
  const [enclosedMass, setEnclosedMass] = useState(1.1e11);
  const [orbitalRadius, setOrbitalRadius] = useState(8);
  const left = GALAXY_TYPES[leftIndex]!, right = GALAXY_TYPES[rightIndex]!;
  const circularSpeed = Math.sqrt(4.30091e-6 * enclosedMass / orbitalRadius);
  const maximumSpeed = Math.sqrt(4.30091e-6 * enclosedMass / 2);
  const orbitalPeriodMyr = 2 * Math.PI * orbitalRadius / circularSpeed * 977.792;
  const rotationCurve = Array.from({ length: 29 }, (_, index) => {
    const radius = index + 2;
    const speed = Math.sqrt(4.30091e-6 * enclosedMass / radius);
    return `${40 + ((radius - 2) / 28) * 435},${78 - (speed / maximumSpeed) * 58}`;
  }).join(" ");
  return <div className="grid gap-4">
    <Panel><SectionKicker>MORPHOLOGY · A USEFUL FIRST CLASSIFICATION</SectionKicker><h2 className="mt-3 text-xl font-semibold text-[#efedf9]">Choose two galaxy forms to compare</h2><p className="mt-1 max-w-3xl text-sm leading-relaxed text-[#a9a5b7]">Morphology describes visible structure. It offers clues, not a complete history: environment, dust, viewing angle, and past interactions matter too.</p></Panel>
    <Panel><SectionKicker>OUR HOME GALAXY · BARRED SPIRAL</SectionKicker><h2 className="mt-3 text-lg font-semibold text-[#efedf9]">A map of the Milky Way</h2><p className="mt-1 text-xs leading-relaxed text-[#9d98aa]">We observe our own galaxy from inside its disk, so its structure is reconstructed from stellar positions, motions, and light through dust.</p><div className="mt-4 grid items-center gap-3 md:grid-cols-[minmax(0,1fr)_minmax(220px,.8fr)]"><div className="rounded-md border border-[#292838] bg-[#0c0c17] p-3"><svg viewBox="0 0 460 150" className="w-full" role="img" aria-label="Schematic top-down diagram of the barred spiral Milky Way and the Sun’s approximate location"><ellipse cx="226" cy="74" rx="190" ry="57" fill="none" stroke="#74689d" strokeWidth="1" opacity=".55"/><ellipse cx="226" cy="74" rx="153" ry="41" fill="none" stroke="#aa9be0" strokeWidth="2" opacity=".7"/><path d="M 171 70 C 128 37 95 50 70 70 M 281 78 C 323 111 356 97 382 77 M 170 80 C 126 112 91 99 68 78 M 281 68 C 323 35 357 47 384 69" fill="none" stroke="#c6b7f0" strokeWidth="7" strokeLinecap="round" opacity=".45"/><rect x="195" y="68" width="62" height="13" rx="7" fill="#f1cc8d" transform="rotate(-12 226 74)"/><circle cx="315" cy="56" r="5" fill="#fff0c0"/><line x1="315" x2="270" y1="56" y2="45" stroke="#e7dfff" strokeDasharray="3 3"/><text x="319" y="43" fill="#cfc6e2" fontSize="9">SUN · ~8.2 kpc</text><text x="226" y="143" fill="#89839b" textAnchor="middle" fontSize="8">TOP-DOWN STRUCTURE · SCHEMATIC, NOT TO SCALE</text></svg></div><div className="grid gap-2"><Metric label="Broad classification" value="Barred spiral"/><Metric label="Sun’s galactocentric radius" value="~8.2 kpc"/><Metric label="Major components" value="Disk · bulge · halo"/></div></div><Note>Milky Way values are rounded reference descriptions; the diagram is schematic rather than a measured map. Distances depend on the adopted reference and measurement method.</Note></Panel>
    <div className="grid gap-3 lg:grid-cols-2">{[left, right].map((galaxy, side) => <Panel key={`${side}-${galaxy.name}`}><label htmlFor={`galaxy-select-${side}`} className="text-xs font-medium text-[#c9c5d8]">{side === 0 ? "Galaxy A" : "Galaxy B"}</label><select id={`galaxy-select-${side}`} value={side === 0 ? leftIndex : rightIndex} onChange={(event) => side === 0 ? setLeftIndex(Number(event.currentTarget.value)) : setRightIndex(Number(event.currentTarget.value))} className="mt-1.5 h-10 w-full rounded-md border border-[#343147] bg-[#0e0e18] px-3 text-sm text-[#ece8f4] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff]">{GALAXY_TYPES.map((item, index) => <option key={item.name} value={index}>{item.name} · {item.symbol}</option>)}</select><div className="mt-3 rounded-lg border border-[#292838] bg-[#0c0c17] px-3"><GalaxyGlyph galaxy={galaxy} id={`galaxy-gradient-${side}`} /></div><h3 className="mt-3 text-lg font-semibold text-[#efedf9]">{galaxy.name} <span className="font-mono text-xs text-[#a79acb]">{galaxy.symbol}</span></h3><p className="mt-2 min-h-16 text-sm leading-relaxed text-[#aaa5b8]">{galaxy.description}</p><div className="mt-4 grid grid-cols-3 gap-2"><Metric label="Stellar ages" value={galaxy.stars} /><Metric label="Cold gas" value={galaxy.gas} /><Metric label="Star formation" value={galaxy.activity} /></div></Panel>)}</div>
    <Panel><SectionKicker>GALACTIC DYNAMICS · CIRCULAR-ORBIT ESTIMATE</SectionKicker><h2 className="mt-3 text-lg font-semibold text-[#efedf9]">Enclosed mass shapes orbital speed</h2><p className="mt-1 max-w-3xl text-xs leading-relaxed text-[#9d98aa]">Adjust an enclosed mass and galactocentric radius to estimate a circular speed in a simplified spherical mass model.</p><div className="mt-5 grid gap-5 md:grid-cols-2"><RangeField id="galaxy-enclosed-mass" label="Enclosed mass" value={enclosedMass} min={1e10} max={5e11} step={1e10} format={(value) => `${(value / 1e10).toFixed(0)} × 10¹⁰ M☉`} onChange={setEnclosedMass} /><RangeField id="galaxy-orbital-radius" label="Galactocentric radius" value={orbitalRadius} min={2} max={30} step={0.5} format={(value) => `${value.toFixed(1)} kpc`} onChange={setOrbitalRadius} /></div><div className="mt-4 grid gap-2 sm:grid-cols-2"><Metric label="Circular speed" value={`${circularSpeed.toFixed(1)} km/s`} /><Metric label="Orbital period" value={`${orbitalPeriodMyr.toFixed(1)} Myr`} /></div><div className="mt-4 overflow-hidden rounded-md border border-[#292838] bg-[#0c0c17] p-3"><svg viewBox="0 0 500 100" className="w-full" role="img" aria-label={`Conceptual galactic rotation curve with a circular speed of ${circularSpeed.toFixed(1)} kilometres per second at ${orbitalRadius} kiloparsecs`}><line x1="40" x2="475" y1="78" y2="78" stroke="#484257"/><line x1="40" x2="40" y1="15" y2="78" stroke="#484257"/><polyline points={rotationCurve} fill="none" stroke="#a99afb" strokeWidth="2"/><line x1={40 + ((orbitalRadius - 2) / 28) * 435} x2={40 + ((orbitalRadius - 2) / 28) * 435} y1="20" y2="78" stroke="#e4d6ff" strokeDasharray="3 4"/><circle cx={40 + ((orbitalRadius - 2) / 28) * 435} cy={78 - (circularSpeed / maximumSpeed) * 58} r="5" fill="#e1d5ff"/><text x="40" y="94" fill="#878195" fontSize="8">GALACTOCENTRIC RADIUS →</text><text x="475" y="17" fill="#878195" fontSize="8" textAnchor="end">SCHEMATIC ROTATION CURVE</text></svg></div><Note>Uses v = √(GM/r) with G = 4.30091 × 10⁻⁶ kpc (km/s)² M☉⁻¹. Assumes enclosed mass M and a circular orbit; real galaxies have disks, bulges, dark-matter distributions, and non-circular motions. Illustrative model, not a Milky Way measurement.</Note></Panel>
    <Note>Class-level descriptions are qualitative generalizations and the graphics are schematic. They do not depict named galaxies, catalogue measurements, or a specific formation history.</Note>
  </div>;
}

const COSMIC_ERAS = [
  { name: "Early expansion", age: "< 10⁻³² s", detail: "Inflation is a leading framework for an early period of extremely rapid expansion. Its physical mechanism remains an open question; this timeline marks an approximate model era." },
  { name: "First seconds", age: "~1 s", detail: "As the Universe expanded and cooled, light nuclei began to form. Big Bang nucleosynthesis continued for the first several minutes." },
  { name: "First atoms", age: "~380,000 years", detail: "Electrons combined with nuclei to form neutral atoms. The Universe became transparent to radiation, leaving the cosmic microwave background as a relic signal." },
  { name: "First stars", age: "~100–200 million years", detail: "The first stars formed in dark-matter halos from primordial gas. The exact timing and properties depend on how early structure grew." },
  { name: "Growing galaxies", age: "First billion years", detail: "Small structures assembled and merged into larger galaxies. Star formation, gas flows, and feedback shaped their subsequent evolution." },
  { name: "Cosmic present", age: "~13.8 billion years", detail: "The observable Universe has expanded and cooled for roughly 13.8 billion years in the standard cosmological model." },
] as const;

function CosmologyPage() {
  const [eraIndex, setEraIndex] = useState(2);
  const [hubble, setHubble] = useState(70);
  const [distance, setDistance] = useState("100");
  const era = COSMIC_ERAS[eraIndex]!;
  const d = Number(distance);
  const valid = Number.isFinite(d) && d > 0 && d <= 300;
  const recessional = valid ? hubble * d : 0;
  const expansion = [18, 26, 37, 52, 71, 92][eraIndex]!;
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,1.15fr)_minmax(280px,0.85fr)]">
    <Panel>
      <SectionKicker>13.8 BILLION YEARS · STANDARD COSMOLOGICAL MODEL</SectionKicker><h2 className="mt-3 text-xl font-semibold text-[#efedf9]">A timeline of cosmic change</h2>
      <div className="mt-5 grid gap-2 sm:grid-cols-3">{COSMIC_ERAS.map((item, index) => <button key={item.name} type="button" aria-pressed={eraIndex === index} onClick={() => setEraIndex(index)} className={`rounded-md border p-3 text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff] ${eraIndex === index ? "border-[#9c89df] bg-[#252039]" : "border-[#292838] bg-[#10101a] hover:border-[#5b5277]"}`}><span className="block font-mono text-[10px] text-[#a99cdc]">0{index + 1} · {item.age}</span><span className="mt-1 block text-xs font-medium text-[#e7e2f0]">{item.name}</span></button>)}</div>
      <div className="mt-4 rounded-lg border border-[#302c42] bg-[#11111b] p-4"><div className="flex items-center gap-2 text-[10px] font-bold tracking-[1px] text-[#a69cbd]"><IconClock size={14} />SELECTED ERA · {era.age}</div><h3 className="mt-2 text-lg font-semibold text-[#efedf9]">{era.name}</h3><p className="mt-2 text-sm leading-relaxed text-[#aaa5b8]">{era.detail}</p></div>
      <div className="mt-5 overflow-hidden rounded-lg border border-[#292838] bg-[#0b0b13] p-3"><div className="flex items-center justify-between gap-2 text-[10px] text-[#9893a8]"><span>ILLUSTRATIVE SCALE FACTOR</span><span>EXPANDING SPACE</span></div><svg viewBox="0 0 460 120" className="mt-2 w-full" role="img" aria-label={`Conceptual expansion illustration at timeline stage ${era.name}`}><path d="M20 60H440" stroke="#51496a" strokeWidth="1" strokeDasharray="3 6" /><g fill="#d4c8ff">{[-140,-100,-60,-20,20,60,100,140].map((offset, index) => <circle key={index} cx={230 + offset * expansion / 70} cy={60 + (index % 2 ? 5 : -5)} r={index === 3 ? 4 : 2.7} opacity={index === 3 ? 1 : .66} />)}</g><circle cx="230" cy="60" r={Math.max(14, Math.min(42, expansion / 2))} fill="none" stroke="#ab9bf2" strokeWidth="1" /><text x="230" y="110" fill="#89839a" textAnchor="middle" fontSize="9">FIXED COMOVING MARKERS · SCHEMATIC ONLY</text></svg></div>
      <div className="mt-4 rounded-md border border-[#302c42] bg-[#11111b] p-4"><div className="text-[10px] font-bold tracking-[1px] text-[#a69cbd]">A CLASSIC COSMOLOGICAL QUESTION</div><h3 className="mt-2 text-sm font-semibold text-[#e6e1ef]">Why is the night sky dark?</h3><p className="mt-1 text-xs leading-relaxed text-[#aaa5b8]">In an infinitely old, static universe filled uniformly with stars, every line of sight would eventually end on a stellar surface. The observed dark night sky is consistent with the Universe’s finite age and evolving expansion; the full explanation also involves cosmic history and wavelength.</p></div>
      <Note>Era dates are rounded educational landmarks in the standard hot Big Bang picture. Inflation’s details and the exact onset of first-star formation remain uncertain; this is not a precision chronology.</Note>
    </Panel>
    <Panel>
      <SectionKicker>LOW-REDSHIFT HUBBLE LAW</SectionKicker><h2 className="mt-3 text-lg font-semibold text-[#efedf9]">Simple expansion estimate</h2><p className="mt-1 text-xs leading-relaxed text-[#9d98aa]">Use v ≈ H₀d for a nearby galaxy’s idealized recession speed.</p>
      <div className="mt-4"><RangeField id="hubble-constant" label="Hubble parameter H₀" value={hubble} min={50} max={90} step={1} format={(value) => `${value} km/s/Mpc`} onChange={setHubble} /></div>
      <div className="mt-4"><NumberField id="cosmic-distance" label="Distance" unit="Mpc" min={0.001} max={300} value={distance} onChange={setDistance} /></div>
      {valid ? <div className="mt-4 rounded-md border border-[#332e49] bg-[#181523] p-4"><span className="text-[10px] font-bold tracking-[1px] text-[#9691a7]">RECESSIONAL SPEED ESTIMATE</span><strong className="mt-1 block font-mono text-2xl font-medium text-[#d3c8ff]">{recessional.toLocaleString()} <span className="text-sm">km/s</span></strong><p className="mt-2 font-mono text-xs text-[#aaa5bb]">v ≈ H₀d</p></div> : <p role="alert" className="mt-3 text-sm text-[#ffd4dc]">Distance must be finite, positive, and no more than 300 Mpc.</p>}
      <Note>The linear law is a low-redshift approximation, with no peculiar velocity. Large distances require a cosmological distance–redshift model; this control does not fit H₀ to observations.</Note>
      <Link to="/galaxies" className="mt-4 inline-flex items-center gap-2 text-sm text-[#c8bdff] underline decoration-[#655a8a] underline-offset-4">Explore galaxy structure <IconArrowRight size={15} /></Link>
    </Panel>
  </div>;
}

type CalcField = { key: string; label: string; unit: string; min?: number; max?: number; step?: number | "any" };
type Calculation = { value: number; unit: string; secondary?: { value: number; unit: string; label: string }; substitution: string };
type CalculatorDefinition = {
  id: string;
  name: string;
  short: string;
  formula: string;
  assumption: string;
  defaults: Record<string, string>;
  fields: CalcField[];
  calculate: (values: Record<string, number>) => Calculation;
};
const SOLAR_TEMPERATURE_K = 5772;
const SOLAR_LUMINOSITY_W = 3.828e26;
const SOLAR_RADIUS_M = 6.957e8;
const SOLAR_MASS_KG = 1.98847e30;
const G = 6.6743e-11;
const SIGMA = 5.670374419e-8;
const C = 299792458;
const calc = (id: string, name: string, short: string, formula: string, assumption: string, defaults: Record<string, string>, fields: CalcField[], calculate: (values: Record<string, number>) => Calculation): CalculatorDefinition => ({ id, name, short, formula, assumption, defaults, fields, calculate });
function inputNumber(values: Record<string, number>, key: string): number {
  const value = values[key];
  if (value === undefined) throw new Error(`Missing calculator input: ${key}`);
  return value;
}

const CALCULATORS: CalculatorDefinition[] = [
  calc("luminosity", "Luminosity from radius and temperature", "L from R, T", "L / L☉ = (R / R☉)² (T / T☉)⁴", "Blackbody surface; solar reference T☉ = 5,772 K. Returns relative luminosity.", { radius: "1", temperature: "5772" }, [{ key: "radius", label: "Radius", unit: "R☉", min: 1e-6, max: 1e6 }, { key: "temperature", label: "Effective temperature", unit: "K", min: 1, max: 1e9 }], (values) => { const radius = inputNumber(values, "radius"), temperature = inputNumber(values, "temperature"); return { value: radius ** 2 * (temperature / SOLAR_TEMPERATURE_K) ** 4, unit: "L☉", substitution: `(${radius} R☉ / R☉)² × (${temperature} K / 5,772 K)⁴` }; }),
  calc("wien", "Wien peak wavelength", "Wien’s law", "λmax = b / T", "Ideal blackbody; Wien displacement constant b = 2.897771955 × 10⁻³ m·K. Peak wavelength depends on the chosen spectral representation.", { temperature: "5772" }, [{ key: "temperature", label: "Temperature", unit: "K", min: 1, max: 1e9 }], (values) => { const temperature = inputNumber(values, "temperature"); return { value: 2.897771955e6 / temperature, unit: "nm", substitution: `2.897771955 × 10⁶ nm·K / ${temperature} K` }; }),
  calc("stefan", "Stefan–Boltzmann luminosity", "Stefan–Boltzmann", "L = 4πR²σT⁴", "Spherical blackbody; radius in solar radii, temperature in kelvin. Reports watts and solar luminosities.", { radius: "1", temperature: "5772" }, [{ key: "radius", label: "Radius", unit: "R☉", min: 1e-6, max: 1e6 }, { key: "temperature", label: "Temperature", unit: "K", min: 1, max: 1e9 }], (values) => { const radius = inputNumber(values, "radius"), temperature = inputNumber(values, "temperature"); const watts = 4 * Math.PI * (radius * SOLAR_RADIUS_M) ** 2 * SIGMA * temperature ** 4; return { value: watts, unit: "W", secondary: { value: watts / SOLAR_LUMINOSITY_W, unit: "L☉", label: "Solar luminosities" }, substitution: `4π(${radius} × 6.957 × 10⁸ m)²σ(${temperature} K)⁴` }; }),
  calc("parallax", "Distance from parallax", "Parallax", "d (pc) = 1 / p (arcsec)", "Geometric parallax; input is milliarcseconds. Assumes the measured parallax is positive and its uncertainty is small enough for direct inversion.", { parallax: "10" }, [{ key: "parallax", label: "Parallax", unit: "mas", min: 1e-6, max: 1e9 }], (values) => { const parallax = inputNumber(values, "parallax"), pc = 1000 / parallax; return { value: pc, unit: "pc", secondary: { value: pc * 3.26156, unit: "ly", label: "Light-years" }, substitution: `1 / (${parallax} mas / 1,000 mas per arcsec)` }; }),
  calc("distance-modulus", "Distance from magnitude", "Magnitude distance", "m − M = 5 log₁₀(d / 10 pc)", "Assumes no extinction or reddening. Apparent and absolute magnitudes must use the same photometric band.", { apparent: "10", absolute: "5" }, [{ key: "apparent", label: "Apparent magnitude m", unit: "mag", min: -100, max: 1000 }, { key: "absolute", label: "Absolute magnitude M", unit: "mag", min: -100, max: 1000 }], (values) => { const apparent = inputNumber(values, "apparent"), absolute = inputNumber(values, "absolute"), distancePc = 10 ** ((apparent - absolute + 5) / 5); return { value: distancePc, unit: "pc", secondary: { value: distancePc * 3.26156, unit: "ly", label: "Light-years" }, substitution: `10 pc × 10^[(${apparent} − ${absolute}) / 5]` }; }),
  calc("kepler", "Orbital period from semi-major axis", "Kepler period", "P² = a³ / (M₁ + M₂)", "Newtonian two-body orbit; a in AU, total mass in solar masses, period in years.", { axis: "1", mass: "1" }, [{ key: "axis", label: "Relative semi-major axis", unit: "AU", min: 1e-6, max: 1e6 }, { key: "mass", label: "Total mass", unit: "M☉", min: 1e-6, max: 1e6 }], (values) => { const axis = inputNumber(values, "axis"), mass = inputNumber(values, "mass"); return { value: Math.sqrt(axis ** 3 / mass), unit: "years", substitution: `√(${axis}³ AU³ / ${mass} M☉)` }; }),
  calc("binary-mass", "Total binary mass", "Binary mass", "M₁ + M₂ = a³ / P²", "Newtonian two-body orbit using the relative semi-major axis in AU and orbital period in years. Does not infer individual component masses.", { axis: "2", period: "2" }, [{ key: "axis", label: "Relative semi-major axis", unit: "AU", min: 1e-6, max: 1e6 }, { key: "period", label: "Orbital period", unit: "years", min: 1e-6, max: 1e6 }], (values) => { const axis = inputNumber(values, "axis"), period = inputNumber(values, "period"); return { value: axis ** 3 / period ** 2, unit: "M☉", substitution: `${axis}³ AU³ / ${period}² years²` }; }),
  calc("escape-speed", "Newtonian escape speed", "Escape speed", "vₑ = √(2GM / R)", "Surface escape speed for a spherical, non-rotating body in Newtonian gravity; mass in solar masses and radius in solar radii.", { mass: "1", radius: "1" }, [{ key: "mass", label: "Mass", unit: "M☉", min: 1e-8, max: 1e8 }, { key: "radius", label: "Radius", unit: "R☉", min: 1e-8, max: 1e8 }], (values) => { const mass = inputNumber(values, "mass"), radius = inputNumber(values, "radius"); return { value: Math.sqrt(2 * G * mass * SOLAR_MASS_KG / (radius * SOLAR_RADIUS_M)) / 1000, unit: "km/s", substitution: `√[2G(${mass} M☉) / (${radius} R☉)] / 1,000` }; }),
  calc("schwarzschild", "Schwarzschild radius", "Schwarzschild", "rₛ = 2GM / c²", "Idealized, uncharged, non-rotating black hole; input mass in solar masses.", { mass: "10" }, [{ key: "mass", label: "Mass", unit: "M☉", min: 1e-12, max: 1e12 }], (values) => { const mass = inputNumber(values, "mass"); return { value: 2 * G * mass * SOLAR_MASS_KG / (C ** 2) / 1000, unit: "km", substitution: `2G(${mass} M☉) / c²` }; }),
  calc("hubble", "Hubble-law recession speed", "Hubble law", "v ≈ H₀d", "Low-redshift linear approximation; ignores peculiar velocity and does not replace a cosmological distance–redshift relation.", { hubble: "70", distance: "100" }, [{ key: "hubble", label: "Hubble parameter H₀", unit: "km/s/Mpc", min: 50, max: 90 }, { key: "distance", label: "Distance", unit: "Mpc", min: 1e-6, max: 300 }], (values) => { const hubble = inputNumber(values, "hubble"), distance = inputNumber(values, "distance"); return { value: hubble * distance, unit: "km/s", substitution: `${hubble} km/s/Mpc × ${distance} Mpc` }; }),
];

function formatResult(value: number) {
  if (!Number.isFinite(value)) return "Out of range";
  if (value === 0) return "0";
  if (Math.abs(value) >= 1e6 || Math.abs(value) < 1e-3) return value.toExponential(4);
  return value.toLocaleString(undefined, { maximumSignificantDigits: 6 });
}

function CalculatorsPage() {
  const [selected, setSelected] = useState(0);
  const definition = CALCULATORS[selected]!;
  const [values, setValues] = useState<Record<string, string>>(() => ({ ...CALCULATORS[0]!.defaults }));
  const parsed: Record<string, number> = {};
  let validationError = "";
  for (const field of definition.fields) {
    const raw = values[field.key];
    if (raw === undefined || raw.trim() === "") { validationError = `Enter a value for ${field.label}.`; break; }
    const numeric = Number(raw);
    if (!Number.isFinite(numeric)) { validationError = `${field.label} must be a finite number.`; break; }
    if (field.min !== undefined && numeric < field.min) { validationError = `${field.label} must be at least ${field.min}.`; break; }
    if (field.max !== undefined && numeric > field.max) { validationError = `${field.label} must be no more than ${field.max}.`; break; }
    parsed[field.key] = numeric;
  }
  let result: Calculation | undefined;
  if (!validationError) {
    try { result = definition.calculate(parsed); } catch { validationError = "These values cannot be calculated. Check the input ranges."; }
    if (result && (!Number.isFinite(result.value) || (result.secondary && !Number.isFinite(result.secondary.value)))) validationError = "The result is outside the supported numeric range. Choose smaller or larger inputs.";
  }
  function chooseCalculator(index: number) {
    setSelected(index);
    setValues({ ...CALCULATORS[index]!.defaults });
  }
  return <div className="grid gap-4 lg:grid-cols-[minmax(210px,0.52fr)_minmax(0,1.48fr)]">
    <Panel className="p-4"><SectionKicker>10 FORMULA TOOLS</SectionKicker><h2 className="mb-3 mt-3 text-base font-semibold text-[#efedf9]">Choose a calculator</h2><div className="grid gap-1.5" role="tablist" aria-label="Astrophysics calculators">{CALCULATORS.map((item, index) => <button key={item.id} id={`calc-tab-${item.id}`} type="button" role="tab" aria-selected={selected === index} aria-controls="calculator-panel" onClick={() => chooseCalculator(index)} className={`flex min-h-10 items-center justify-between gap-2 rounded px-3 py-2 text-left text-xs focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff] ${selected === index ? "border border-[#76689d] bg-[#26213a] text-[#f0edf9]" : "border border-transparent text-[#aaa5b8] hover:border-[#38334b] hover:bg-[#151420]"}`}><span>{item.name}</span><IconChevronRight size={14} className="shrink-0 opacity-60" /></button>)}</div></Panel>
    <Panel id="calculator-panel" role="tabpanel" aria-labelledby={`calc-tab-${definition.id}`}>
      <div className="flex flex-wrap items-start justify-between gap-3"><div><SectionKicker>ASTROPHYSICS CALCULATOR {String(selected + 1).padStart(2, "0")} / 10</SectionKicker><h2 className="mt-3 text-xl font-semibold text-[#efedf9]">{definition.name}</h2></div><Button type="button" variant="ghost" size="sm" onClick={() => setValues({ ...definition.defaults })} className="text-[#bcb1de] hover:bg-[#211d31]"><IconRefresh size={15} className="mr-1.5" />Reset values</Button></div>
      <div className="mt-5 grid gap-3 sm:grid-cols-2">{definition.fields.map((field) => <NumberField key={field.key} id={`calc-${field.key}`} label={field.label} unit={field.unit} {...(field.min !== undefined ? { min: field.min } : {})} {...(field.max !== undefined ? { max: field.max } : {})} step={field.step ?? "any"} value={values[field.key] ?? ""} onChange={(value) => setValues((current) => ({ ...current, [field.key]: value }))} />)}</div>
      <div className="mt-5 grid gap-3 md:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)]">
        <div className="rounded-md border border-[#332e49] bg-[#181523] p-4"><span className="text-[10px] font-bold tracking-[1px] text-[#9691a7]">RESULT</span>{validationError ? <p role="alert" className="mt-2 text-sm leading-relaxed text-[#ffd4dc]">{validationError}</p> : <><strong className="mt-2 block break-words font-mono text-2xl font-medium text-[#d3c8ff]">{formatResult(result!.value)} <span className="text-sm">{result!.unit}</span></strong>{result!.secondary && <p className="mt-2 text-xs text-[#aaa5b8]">{result!.secondary.label}: <strong className="font-mono text-[#d9d0f2]">{formatResult(result!.secondary.value)} {result!.secondary.unit}</strong></p>}<p className="mt-3 break-words font-mono text-[11px] leading-relaxed text-[#a9a3b9]">{result!.substitution}</p></>}</div>
        <div className="rounded-md border border-[#292838] bg-[#10101a] p-4"><span className="text-[10px] font-bold tracking-[1px] text-[#9691a7]">FORMULA</span><p className="mt-2 font-mono text-sm text-[#ded7f2]">{definition.formula}</p><p className="mt-3 text-xs leading-relaxed text-[#a8a4b6]">{definition.assumption}</p></div>
      </div>
      <Note>Inputs are checked for finite values and documented physical ranges. Results may be approximate even when the arithmetic is exact; read each assumption before applying a formula to real measurements.</Note>
    </Panel>
  </div>;
}

const LEARNING_PATHS = [
  { title: "How stars are born", intro: "Trace collapse, equilibrium, and where stars sit once fusion is established.", links: ["star-formation", "hr-diagram", "spectroscopy"] as ModuleSlug[] },
  { title: "Measure a star", intro: "Connect spectra and diagrams with the physical quantities that can be inferred.", links: ["spectroscopy", "telescopes", "calculators"] as ModuleSlug[] },
  { title: "When stars end", intro: "Follow mass-dependent evolution toward compact stellar remnants.", links: ["stellar-death", "binary-stars", "black-holes"] as ModuleSlug[] },
  { title: "From galaxies to the Universe", intro: "Move outward from galaxy structure to expansion and cosmic history.", links: ["galaxies", "cosmology", "relativity"] as ModuleSlug[] },
];

function LearningCentrePage() {
  const [activePath, setActivePath] = useState(0);
  const path = LEARNING_PATHS[activePath]!;
  return <div className="grid gap-4 lg:grid-cols-[minmax(0,1.3fr)_minmax(260px,0.7fr)]">
    <Panel>
      <SectionKicker>SELF-GUIDED LEARNING PATHS</SectionKicker><h2 className="mt-3 text-xl font-semibold text-[#efedf9]">Choose a route through the cosmos</h2><p className="mt-1 text-sm leading-relaxed text-[#a9a5b7]">Each path connects short interactive modules. Start anywhere; follow the links to build a wider picture.</p>
      <div className="mt-5 grid gap-2 sm:grid-cols-2">{LEARNING_PATHS.map((item, index) => <button key={item.title} type="button" aria-pressed={activePath === index} onClick={() => setActivePath(index)} className={`rounded-md border p-3 text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff] ${activePath === index ? "border-[#9c89df] bg-[#252039]" : "border-[#292838] bg-[#10101a] hover:border-[#5b5277]"}`}><span className="font-mono text-[10px] text-[#a99cdc]">PATH 0{index + 1}</span><span className="mt-1 block text-sm font-semibold text-[#e9e5f1]">{item.title}</span><span className="mt-1 block text-xs leading-relaxed text-[#9d98aa]">{item.intro}</span></button>)}</div>
      <div className="mt-5 rounded-lg border border-[#302c42] bg-[#11111b] p-4"><div className="flex items-center gap-2 text-[10px] font-bold tracking-[1px] text-[#a69cbd]"><IconBook2 size={15} />PATH SEQUENCE</div><div className="mt-3 grid gap-2">{path.links.map((slug, index) => { const module = MODULE_BY_SLUG[slug]; return <Link key={slug} to={`/${slug}`} className="group flex items-center gap-3 rounded-md border border-[#292838] bg-[#0e0e18] px-3 py-3 transition-colors hover:border-[#6a5e92] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff]"><span className="grid h-7 w-7 shrink-0 place-items-center rounded-full border border-[#5e527e] font-mono text-[10px] text-[#c8bcff]">{index + 1}</span><span className="min-w-0 flex-1"><span className="block text-sm font-medium text-[#e8e3f0]">{module.title}</span><span className="block text-xs text-[#9893a7]">{module.summary}</span></span><IconArrowRight size={16} className="shrink-0 text-[#988abf] transition-transform group-hover:translate-x-0.5" /></Link>; })}</div></div>
    </Panel>
    <Panel>
      <SectionKicker>QUICK REFERENCE</SectionKicker><h2 className="mt-3 text-lg font-semibold text-[#efedf9]">A few useful anchors</h2><div className="mt-4 grid gap-2"><Metric label="Solar effective temperature" value="~5,772 K" /><Metric label="Solar mass" value="~1.989 × 10³⁰ kg" /><Metric label="Solar radius" value="~6.957 × 10⁸ m" /><Metric label="Age of Universe" value="~13.8 Gyr" /></div><div className="mt-4 rounded-md border border-[#302c42] bg-[#171522] p-4"><div className="flex items-center gap-2 text-xs font-semibold text-[#e0daed]"><IconWorld size={16} className="text-[#b5a4ff]" />Model before measurement</div><p className="mt-2 text-xs leading-relaxed text-[#aaa5b8]">Values and diagrams in this learning centre are educational approximations. When using real research data, keep uncertainties, units, selection effects, and model assumptions visible.</p></div><Link to="/calculators" className="mt-5 inline-flex items-center gap-2 text-sm text-[#c8bdff] underline decoration-[#655a8a] underline-offset-4">Open all ten calculators <IconArrowRight size={15} /></Link>
    </Panel>
  </div>;
}

function NotFoundModule({ slug }: { slug: string }) {
  return <main className="observatory min-h-full"><div className="page-wrap max-w-[1000px]"><header className="intro"><div><div className="eyebrow"><IconSparkles size={14} />STELLARLAB FIELD GUIDE</div><h1>Module not found<span>.</span></h1><p>The requested module is not part of this field guide.</p></div></header><Panel><div className="flex items-start gap-3"><IconInfoCircle size={20} className="mt-0.5 shrink-0 text-[#b5a4ff]" /><div><h2 className="font-semibold text-[#efedf9]">No module for “{slug || "(empty path)"}”</h2><p className="mt-1 text-sm text-[#a9a5b7]">Choose one of the available learning modules below.</p></div></div><div className="mt-5 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">{MODULES.map((module) => <Link key={module.slug} to={`/${module.slug}`} className="rounded-md border border-[#292838] bg-[#10101a] px-3 py-3 text-sm text-[#ddd8e8] hover:border-[#6a5e92] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#b5a4ff]">{module.title}</Link>)}</div></Panel><footer className="py-7 text-[9px] font-semibold tracking-[1px] text-[#777489]">STELLARLAB · EDUCATIONAL FIELD GUIDE</footer></div></main>;
}

function ModuleContent({ slug }: { slug: ModuleSlug }) {
  switch (slug) {
    case "star-formation": return <StarFormationPage />;
    case "hr-diagram": return <HRDiagramPage />;
    case "binary-stars": return <BinaryStarsPage />;
    case "stellar-death": return <StellarDeathPage />;
    case "black-holes": return <BlackHolesPage />;
    case "spectroscopy": return <SpectroscopyPage />;
    case "solar-research": return <SolarResearchPage />;
    case "telescopes": return <TelescopesPage />;
    case "relativity": return <RelativityPage />;
    case "galaxies": return <GalaxiesPage />;
    case "cosmology": return <CosmologyPage />;
    case "calculators": return <CalculatorsPage />;
    case "learning-centre": return <LearningCentrePage />;
  }
}

export default function ModulePage({ slug }: { slug: string }) {
  if (!isModuleSlug(slug)) return <NotFoundModule slug={slug} />;
  return <ModuleFrame slug={slug}><ModuleContent slug={slug} /></ModuleFrame>;
}
