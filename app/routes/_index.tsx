import { useEffect, useMemo, useState } from "react";
import { IconArrowRight, IconChartDots3, IconChevronRight, IconCircleFilled, IconPlayerPauseFilled, IconPlayerPlayFilled, IconRefresh, IconSparkles, IconSun, IconTelescope } from "@tabler/icons-react";

export function meta() {
  return [{ title: "Stellar Evolution Lab" }, { name: "description", content: "Explore the life cycle of a star." }];
}

type Stage = { name: string; short: string; description: string; temp: number; luminosity: number; color: string; size: number };

function getModel(mass: number) {
  const massive = mass >= 8;
  const fate = mass >= 25 ? "Black hole" : massive ? "Neutron star" : "White dwarf";
  const luminosity = Math.pow(mass, mass < 0.43 ? 2.3 : 3.5);
  const temp = Math.min(40000, Math.max(2600, 5778 * Math.pow(mass, 0.48)));
  const life = 10 * Math.pow(mass, -2.5);
  const stages: Stage[] = [
    { name: "Stellar nebula", short: "NEBULA", description: "A cloud of gas and dust begins to collapse under its own gravity.", temp: 3200, luminosity: Math.max(0.1, luminosity * 0.2), color: "nebula", size: 1.15 },
    { name: "Protostar", short: "PROTOSTAR", description: "As the cloud contracts, its core heats up and a young star takes shape.", temp: Math.max(3000, temp * 0.7), luminosity: Math.max(0.1, luminosity * 1.5), color: "proto", size: 0.8 },
    { name: "Main sequence", short: "MAIN SEQUENCE", description: "Hydrogen fuses into helium in the core. The star is in its longest and most stable phase.", temp, luminosity, color: mass > 2 ? "blue" : mass < 0.6 ? "red" : "yellow", size: 1 },
    { name: mass < 0.35 ? "Slow evolution" : massive ? "Red supergiant" : "Red giant", short: mass < 0.35 ? "RED DWARF" : massive ? "SUPERGIANT" : "RED GIANT", description: mass < 0.35 ? "This small red dwarf uses its fuel slowly and is not expected to become a red giant." : massive ? "The core runs low on hydrogen and the star expands into a vast red supergiant." : "Hydrogen in the core runs low. The outer layers expand and cool into a red giant.", temp: mass < 0.35 ? temp * 1.15 : massive ? 3500 : 3800, luminosity: mass < 0.35 ? luminosity * 1.5 : Math.max(100, luminosity * (massive ? 8 : 500)), color: mass < 0.35 ? "red" : "giant", size: mass < 0.35 ? 0.8 : 1.55 },
    { name: mass < 0.35 ? "Cooling core" : massive ? "Supernova" : "Planetary nebula", short: mass < 0.35 ? "COOLING" : massive ? "SUPERNOVA" : "NEBULA", description: mass < 0.35 ? "After trillions of years, the star is expected to exhaust its fuel and slowly cool." : massive ? "The core collapses, triggering a powerful explosion that scatters elements into space." : "The star sheds its outer layers, leaving a glowing shell of gas around its core.", temp: mass < 0.35 ? temp * 1.5 : massive ? 11000 : 18000, luminosity: mass < 0.35 ? luminosity * 0.5 : massive ? 1000000 : 1000, color: mass < 0.35 ? "red" : "nebula", size: mass < 0.35 ? 0.65 : 1.35 },
    { name: fate, short: fate.toUpperCase(), description: fate === "Black hole" ? "The collapsed core forms a black hole, where gravity is strong enough to trap light." : fate === "Neutron star" ? "The collapsed core remains as an incredibly dense neutron star." : "The exposed core cools slowly over time as a dense white dwarf.", temp: fate === "Black hole" ? 3000 : fate === "Neutron star" ? 30000 : 15000, luminosity: fate === "Black hole" ? 0.0001 : fate === "Neutron star" ? 0.01 : 0.001, color: fate === "Black hole" ? "blackhole" : "white", size: 0.48 },
  ];
  return { fate, life, stages, temp, luminosity };
}
function lifespan(n: number) { return n >= 1 ? `${n >= 100 ? Math.round(n) : n.toFixed(1)} billion years` : n >= 0.001 ? `${(n * 1000).toFixed(n < 0.1 ? 1 : 0)} million years` : `${Math.round(n * 1e9).toLocaleString()} years`; }
function number(n: number) { return n >= 1000 ? n.toLocaleString(undefined, { maximumFractionDigits: 0 }) : n >= 1 ? n.toFixed(1) : n.toPrecision(2); }
function plotX(t: number) { return 54 + (Math.log10(40000) - Math.log10(Math.min(40000, Math.max(2500, t)))) / (Math.log10(40000) - Math.log10(2500)) * 374; }
function plotY(l: number) { return 30 + (6 - Math.log10(Math.min(1e6, Math.max(1e-4, l)))) / 10 * 222; }

export default function HomeRoute() {
  const [mass, setMass] = useState(1);
  const [input, setInput] = useState("1.0");
  const [stageIndex, setStageIndex] = useState(2);
  const [playing, setPlaying] = useState(false);
  const model = useMemo(() => getModel(mass), [mass]);
  const stage = model.stages[stageIndex]!;
  useEffect(() => {
    if (!playing) return;
    const timer = window.setInterval(() => setStageIndex((current) => { if (current >= 5) { setPlaying(false); return 5; } return current + 1; }), 2200);
    return () => window.clearInterval(timer);
  }, [playing]);
  function updateMass(value: number) {
    if (!Number.isFinite(value)) return;
    const next = Math.min(50, Math.max(0.1, value));
    setMass(next); setInput(next.toFixed(1)); setStageIndex(2); setPlaying(false);
  }
  function play() { if (playing) { setPlaying(false); return; } if (stageIndex >= 5) setStageIndex(0); setPlaying(true); }
  const points = model.stages.map((s) => `${plotX(s.temp)},${plotY(s.luminosity)}`).join(" ");
  return (
    <main className="observatory">
      <header className="topbar">
        <div className="brand"><span className="brand-mark"><IconSparkles size={21} stroke={1.6} /></span><span>stellar<span className="brand-light">lab</span><small>STELLAR EVOLUTION SIMULATOR</small></span></div>
        <div className="topbar-right"><span className="status-dot" /> INTERACTIVE SIMULATION <span className="top-divider" /> <IconTelescope size={17} stroke={1.5} /><span className="top-label">YOUR COSMIC LABORATORY</span></div>
      </header>
      <div className="page-wrap">
        <div className="intro"><div><div className="eyebrow"><IconSparkles size={14} /> EXPLORE THE UNIVERSE, ONE STAR AT A TIME</div><h1>Every star has a story<span>.</span></h1><p>From a cloud of dust to its final chapter. Discover how a star's mass shapes its entire life.</p></div><div className="intro-index"><span>THE STELLAR LAB</span><strong>01 <span>/</span> 03</strong></div></div>
        <div className="workspace">
          <section className="control-panel panel">
            <div className="section-kicker"><span className="section-number">01</span> SET THE CONDITIONS</div>
            <h2>Meet your star</h2><p className="muted description">It all starts with mass. Choose how much matter your star is born with.</p>
            <div className="mass-label"><label htmlFor="mass-input">Initial mass</label><span>SOLAR MASSES</span></div>
            <div className="mass-box"><input id="mass-input" type="number" min="0.1" max="50" step="0.1" value={input} onChange={(e) => setInput(e.target.value)} onBlur={() => updateMass(Number(input) || 0.1)} onKeyDown={(e) => { if (e.key === "Enter") updateMass(Number(input) || 0.1); }} /><span>M☉</span></div>
            <input aria-label="Initial mass in solar masses" className="mass-slider" type="range" min="0.1" max="50" step="0.1" value={mass} onChange={(e) => updateMass(Number(e.target.value))} style={{ background: `linear-gradient(to right, #a593ff ${((mass - 0.1) / 49.9) * 100}%, #323244 ${((mass - 0.1) / 49.9) * 100}%)` }} />
            <div className="slider-labels"><span>0.1 M☉</span><span>50 M☉</span></div>
            <div className="presets"><span>TRY A PRESET</span><div>{[{label:"Small", value:0.3},{label:"Sun-like",value:1},{label:"Massive",value:15}].map((p) => <button key={p.label} className={mass === p.value ? "active" : ""} onClick={() => updateMass(p.value)}>{p.label}</button>)}</div></div>
            <div className="sun-note"><span className="sun-note-icon"><IconSun size={19} /></span><p><strong>What's a solar mass?</strong><br />One solar mass is equal to the mass of our Sun.</p></div>
          </section>
          <section className="star-panel panel">
            <div className="star-panel-head"><div className="section-kicker"><span className="section-number">02</span> STELLAR EVOLUTION</div><span className="live-pill"><span /> SIMULATION</span></div>
            <div className="star-scene"><div className="scene-grid" /><div className="orbit orbit-one" /><div className="orbit orbit-two" /><div className="scene-cross cross-one">+</div><div className="scene-cross cross-two">+</div><div className={`star star-${stage.color}`} style={{ transform: `scale(${stage.size})` }}><div className="star-surface" /></div><div className="scene-caption"><span>FIG. 0{stageIndex + 1}</span><span>STELLAR OBJECT · {mass.toFixed(1)} M☉</span></div></div>
            <div className="star-info"><div><div className="current-label"><span /> CURRENT STAGE <span className="tiny-divider">/</span> 0{stageIndex + 1} OF 06</div><h2>{stage.name}</h2><p>{stage.description}</p></div><button className="play-button" onClick={play} aria-label={playing ? "Pause simulation" : "Play simulation"}>{playing ? <IconPlayerPauseFilled size={17} /> : <IconPlayerPlayFilled size={17} />}</button></div>
            <div className="progress-track"><div style={{width:`${stageIndex / 5 * 100}%`}} /></div><div className="progress-caption"><span>{playing ? "SIMULATION IN PROGRESS" : "EXPLORE THE TIMELINE BELOW"}</span><button onClick={() => { setStageIndex(0); setPlaying(false); }}><IconRefresh size={13} /> RESTART</button></div>
          </section>
          <section className="diagram-panel panel"><div className="section-kicker"><span className="section-number">03</span> THE BIG PICTURE</div><div className="diagram-title"><div><h2>H–R diagram</h2><p className="muted">Your star's place in the universe.</p></div><IconChartDots3 size={21} stroke={1.4} /></div>
            <div className="chart-wrap"><div className="chart-top"><span>LUMINOSITY <em>(L☉)</em></span><span>BRIGHTER ↑</span></div><svg viewBox="0 0 450 285" role="img" aria-label={`Hertzsprung-Russell diagram showing ${stage.name} at approximately ${Math.round(stage.temp)} kelvin and ${number(stage.luminosity)} solar luminosities`}>
              {[30,74,119,163,208,252].map((y,i)=><g key={y}><line x1="54" x2="428" y1={y} y2={y} stroke="#292a3c" strokeDasharray="2 5"/><text x="44" y={y+3} textAnchor="end" className="chart-tick">{["10⁶","10⁴","10²","1","10⁻²","10⁻⁴"][i]}</text></g>)}
              {[54,147,240,334,428].map((x)=><line key={x} x1={x} x2={x} y1="30" y2="252" stroke="#242536" strokeDasharray="2 5"/>)}
              <text x="79" y="60" className="chart-region">SUPERGIANTS</text><text x="330" y="105" className="chart-region">GIANTS</text><text x="68" y="225" className="chart-region">WHITE DWARFS</text><text x="210" y="173" transform="rotate(32 210 173)" className="chart-region main-seq">MAIN SEQUENCE</text>
              <path d="M 82 48 C 130 67, 171 112, 221 151 S 330 203, 401 239" fill="none" stroke="#a18cf9" strokeWidth="22" opacity=".09"/><polyline points={points} fill="none" stroke="#a99afb" strokeWidth="1.4" strokeDasharray="4 5" opacity=".55"/>
              <circle cx={plotX(stage.temp)} cy={plotY(stage.luminosity)} r="13" fill="#b9a7ff" opacity=".12"/><circle cx={plotX(stage.temp)} cy={plotY(stage.luminosity)} r="6" fill="#d6cbff" stroke="#fff" strokeWidth="1.5"/>
              <text x="54" y="273" className="chart-tick">40,000</text><text x="222" y="273" className="chart-tick">10,000</text><text x="398" y="273" className="chart-tick">2,500</text>
            </svg><div className="chart-bottom"><span>HOTTER</span><span>← TEMPERATURE (K) →</span><span>COOLER</span></div></div>
            <div className="diagram-legend"><span><i /> YOUR STAR</span><span><i /> EVOLUTIONARY PATH</span></div>
            <div className="outcome"><div><span>ESTIMATED LIFESPAN</span><strong>{lifespan(model.life)}</strong><small>Approximate main-sequence lifetime</small></div><IconArrowRight size={18} /><div><span>FINAL FATE</span><strong>{model.fate}</strong><small>Predicted stellar remnant</small></div></div>
          </section>
        </div>
        <section className="timeline panel"><div className="timeline-heading"><div><div className="section-kicker"><span className="section-number">04</span> A LIFE IN STAGES</div><h2>The stellar journey</h2></div><div className="timeline-hint">SELECT A STAGE TO EXPLORE <IconChevronRight size={15}/></div></div><div className="timeline-list">{model.stages.map((item, i) => <button key={i} className={`timeline-item ${i === stageIndex ? "selected" : ""} ${i < stageIndex ? "passed" : ""}`} onClick={() => { setStageIndex(i); setPlaying(false); }}><span className="timeline-line"/><span className="timeline-node">{i === stageIndex ? <IconCircleFilled size={8} /> : null}</span><span className="timeline-count">0{i+1}</span><strong>{item.name}</strong><span className="timeline-tag">{i === 0 ? "THE BEGINNING" : i === 5 ? "THE FINAL CHAPTER" : item.short}</span></button>)}</div></section>
        <footer><span>✳ &nbsp; STELLARLAB <i>—</i> A LITTLE CLOSER TO THE COSMOS</span><span>ILLUSTRATIVE MODEL · ACTUAL STELLAR EVOLUTION VARIES</span></footer>
      </div>
    </main>
  );
}
