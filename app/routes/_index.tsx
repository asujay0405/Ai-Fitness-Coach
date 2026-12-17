import { IconArrowRight, IconAtom, IconBook2, IconChartDots3, IconCompass, IconFlare, IconFlask, IconGalaxy, IconSparkles, IconStar, IconSun, IconTelescope, IconWorld } from "@tabler/icons-react";
import { Link } from "react-router";

export function meta() {
  return [{ title: "STELLALAB · Explore the universe" }, { name: "description", content: "Interactive astrophysics tools, stellar evolution, and a guided journey through the universe." }];
}

const modules = [
  { path: "/stellar-evolution", name: "Stellar evolution", group: "STELLAR PHYSICS", text: "Start with mass. Follow a star from its first light to its final remnant.", icon: IconStar, accent: "gold" },
  { path: "/star-formation", name: "Star formation", group: "STELLAR PHYSICS", text: "Watch molecular clouds collapse and protostars take shape.", icon: IconSparkles, accent: "violet" },
  { path: "/hr-diagram", name: "H–R diagram", group: "STELLAR PHYSICS", text: "Place a star among the populations that map our galaxy.", icon: IconChartDots3, accent: "blue" },
  { path: "/binary-stars", name: "Binary star lab", group: "STELLAR PHYSICS", text: "Set two stellar masses and watch their shared orbit unfold.", icon: IconAtom, accent: "gold" },
  { path: "/stellar-death", name: "Stellar death", group: "EXTREME OBJECTS", text: "Compare the quiet and explosive ends stars can reach.", icon: IconFlare, accent: "rose" },
  { path: "/black-holes", name: "Black hole explorer", group: "EXTREME OBJECTS", text: "Explore horizons, accretion, and extreme gravity.", icon: IconAtom, accent: "violet" },
  { path: "/spectroscopy", name: "Spectroscopy lab", group: "OBSERVATION", text: "Decode the temperature and fingerprints hidden in starlight.", icon: IconChartDots3, accent: "blue" },
  { path: "/solar-research", name: "Solar research", group: "OBSERVATION", text: "Explore our nearest star, layer by remarkable layer.", icon: IconSun, accent: "gold" },
  { path: "/telescopes", name: "Telescope explorer", group: "OBSERVATION", text: "Discover how aperture brings the distant universe into focus.", icon: IconTelescope, accent: "blue" },
  { path: "/relativity", name: "Relativity lab", group: "SPACE & TIME", text: "See how speed transforms time, distance, and perspective.", icon: IconCompass, accent: "violet" },
  { path: "/galaxies", name: "Galaxy explorer", group: "COSMIC STRUCTURE", text: "Compare the shapes and structures of island universes.", icon: IconGalaxy, accent: "blue" },
  { path: "/cosmology", name: "Cosmology", group: "COSMIC STRUCTURE", text: "Travel from the early Universe to the cosmic present.", icon: IconWorld, accent: "violet" },
];

export default function HomeRoute() {
  return <main className="observatory sl-home">
    <section className="sl-hero">
      <div className="sl-hero-stars" />
      <div className="sl-hero-content"><span className="sl-hero-eyebrow"><span /> YOUR WINDOW INTO THE COSMOS</span><h1>Look closer.<br />Think <em>cosmically.</em></h1><p>Explore the physics of stars, galaxies and the Universe through interactive tools built for curious minds.</p><div className="sl-hero-actions"><Link className="sl-button-primary" to="/stellar-evolution">Explore stellar evolution <IconArrowRight size={16} /></Link><Link className="sl-button-quiet" to="/learning-centre"><IconBook2 size={16} /> Find your learning path</Link></div><div className="sl-hero-foot"><span><i /> INTERACTIVE SCIENCE</span><span><i /> 14 EXPLORATION MODULES</span><span><i /> BUILT FOR CURIOSITY</span></div></div>
      <div className="sl-hero-celestial"><div className="sl-hero-orbit sl-hero-orbit-a"/><div className="sl-hero-orbit sl-hero-orbit-b"/><div className="sl-hero-planet"><span /></div><span className="sl-hero-satellite">✦</span><div className="sl-celestial-label"><span>FIELD NOTE 001</span><strong>Somewhere,<br />a star is born.</strong><small>STELLAR NURSERIES · 01</small></div></div>
      <div className="sl-hero-index"><span>01</span><i /> HOME</div>
    </section>
    <div className="sl-home-body">
      <section className="sl-discovery"><div className="sl-section-intro"><div><span className="sl-home-kicker">A UNIVERSE OF QUESTIONS</span><h2>Choose where to begin<span>.</span></h2></div><Link to="/learning-centre">Explore the field guide <IconArrowRight size={15}/></Link></div><p className="sl-section-desc">Each lab is its own place to experiment, visualize, and understand.</p>
        <div className="sl-module-grid">{modules.map((module, index) => { const Icon = module.icon; return <Link key={module.path} to={module.path} className={`sl-module-card accent-${module.accent}`}><div className="sl-card-top"><span className="sl-card-icon"><Icon size={19} stroke={1.5}/></span><span className="sl-card-index">{String(index + 1).padStart(2,"0")}</span></div><span className="sl-card-group">{module.group}</span><h3>{module.name}</h3><p>{module.text}</p><span className="sl-card-explore">Explore module <IconArrowRight size={14}/></span></Link>;})}</div>
      </section>
      <section className="sl-feature-row"><article className="sl-discovery-feature"><div><span className="sl-home-kicker">TODAY’S COSMIC CURIOSITY</span><h2>A teaspoon of neutron-star matter would weigh billions of tonnes on Earth.</h2><p>Neutron stars compress more mass than the Sun into a sphere roughly the size of a city. Their extreme density comes from matter pushed beyond ordinary atomic structure.</p><Link to="/stellar-death">Explore stellar remnants <IconArrowRight size={15}/></Link></div><div className="sl-neutron-art" aria-hidden="true"><div className="sl-neutron-orbit"/><div className="sl-neutron-star"/><span>~20 KM</span></div><small>EDUCATIONAL REFERENCE · APPROXIMATE SCALE</small></article>
        <article className="sl-calculator-feature"><span className="sl-home-kicker">THE FIELD KIT</span><IconFlask className="sl-calculator-icon" size={25}/><h2>Bring the equations to life.</h2><p>Ten scientific calculators with units, working formulas, and their assumptions in view.</p><Link to="/calculators" className="sl-button-primary">Open the calculators <IconArrowRight size={16}/></Link><div className="sl-calc-shortcuts"><Link to="/calculators">Wien’s law <span>λmax = b / T</span></Link><Link to="/calculators">Schwarzschild radius <span>rs = 2GM / c²</span></Link><Link to="/calculators">Hubble’s law <span>v ≈ H₀d</span></Link></div></article></section>
      <section className="sl-home-bottom"><div><span className="sl-home-kicker">THE NEXT DISCOVERY IS YOURS</span><h2>Start with a question.<br /><em>Leave with a universe.</em></h2></div><Link className="sl-button-outline" to="/learning-centre">Visit the learning centre <IconArrowRight size={16}/></Link></section>
    </div>
    <footer className="sl-home-footer"><Link to="/" className="sl-footer-brand"><IconAtom size={18}/> STELLALAB</Link><span>INTERACTIVE ASTROPHYSICS · AN EDUCATIONAL FIELD GUIDE</span><Link to="/learning-centre">About this field guide <IconArrowRight size={13}/></Link></footer>
  </main>;
}
