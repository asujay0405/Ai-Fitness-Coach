import { IconAtom, IconChevronDown, IconCommand, IconFlask, IconHome, IconSearch, IconX } from "@tabler/icons-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router";

const modules = [
  ["stellar-evolution", "Stellar evolution", "Stellar physics"],
  ["star-formation", "Star formation", "Stellar physics"],
  ["hr-diagram", "H–R diagram", "Stellar physics"],
  ["binary-stars", "Binary stars", "Stellar physics"],
  ["stellar-death", "Stellar death", "Stellar physics"],
  ["black-holes", "Black hole explorer", "Extreme objects"],
  ["spectroscopy", "Spectroscopy lab", "Observing"],
  ["solar-research", "Solar research", "Observing"],
  ["telescopes", "Telescope explorer", "Observing"],
  ["relativity", "Relativity lab", "Space & time"],
  ["galaxies", "Galaxy explorer", "Cosmic structure"],
  ["cosmology", "Cosmology", "Cosmic structure"],
  ["calculators", "Astrophysics calculators", "Tools"],
  ["learning-centre", "Learning centre", "Field guide"],
] as const;
export function StarLabNavigation() {
  const location = useLocation();
  const navigate = useNavigate();
  const searchInput = useRef<HTMLInputElement>(null);
  const exploreMenu = useRef<HTMLDetailsElement>(null);
  const mobileMenu = useRef<HTMLDetailsElement>(null);
  const [search, setSearch] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const results = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return [];
    return modules.filter(([, title, group]) => `${title} ${group}`.toLowerCase().includes(query)).slice(0, 6);
  }, [search]);
  const current = modules.find(([slug]) => `/${slug}` === location.pathname);
  const pageTitle = location.pathname === "/my-lab" ? "My laboratory" : current?.[1] ?? "Module not found";
  const closeSearch = () => { setSearch(""); setSearchOpen(false); };
  useEffect(() => {
    closeSearch();
    exploreMenu.current?.removeAttribute("open");
    mobileMenu.current?.removeAttribute("open");
  }, [location.pathname]);
  useEffect(() => {
    function focusSearch(event: KeyboardEvent) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setSearchOpen(true);
        searchInput.current?.focus();
      }
    }
    window.addEventListener("keydown", focusSearch);
    return () => window.removeEventListener("keydown", focusSearch);
  }, []);

  return <>
    <header className="sl-topbar">
      <Link to="/" className="sl-brand" aria-label="STELLALAB home"><span className="sl-brand-mark"><IconAtom size={22} stroke={1.5} /></span><span className="sl-brand-word">STELLALAB<small>ASTROPHYSICS EXPLORER</small></span></Link>
      <nav className="sl-primary-nav" aria-label="Primary navigation"><Link to="/" className={location.pathname === "/" ? "current" : ""}><IconHome size={15} />Home</Link><details ref={exploreMenu} className="sl-explore"><summary><IconAtom size={15} />Explore modules<IconChevronDown className="sl-chevron" size={13} /></summary><div className="sl-module-menu"><div className="sl-menu-heading">THE FIELD GUIDE <span>14 MODULES</span></div><div className="sl-menu-grid">{modules.map(([slug, title, group]) => <Link key={slug} to={`/${slug}`} onClick={closeSearch}><span>{title}</span><small>{group}</small></Link>)}</div><Link to="/learning-centre" className="sl-menu-footer" onClick={closeSearch}>Follow a learning path <IconChevronDown size={13} /></Link></div></details></nav>
      <div className="sl-top-actions"><div className={`sl-search-wrap ${searchOpen ? "is-open" : ""}`} onClick={() => { setSearchOpen(true); searchInput.current?.focus(); }}><IconSearch size={15} /><input ref={searchInput} type="search" aria-label="Search modules" placeholder="Search modules…" value={search} onFocus={() => setSearchOpen(true)} onChange={(event) => setSearch(event.currentTarget.value)} onKeyDown={(event) => { if (event.key === "Escape") closeSearch(); if (event.key === "Enter" && results[0]) { navigate(`/${results[0][0]}`); closeSearch(); } }} /><kbd><IconCommand size={11} /> K</kbd>{searchOpen && search.trim() && <div className="sl-search-results">{results.length ? results.map(([slug, title, group]) => <Link key={slug} to={`/${slug}`} onClick={closeSearch}><IconFlask size={15} /><span>{title}<small>{group}</small></span></Link>) : <span className="sl-no-results">No matching module</span>}</div>}</div><Link className="sl-lab-link" to="/my-lab"><IconFlask size={15} /><span>My lab</span></Link></div>
      <details ref={mobileMenu} className="sl-mobile-menu"><summary aria-label="Open module menu"><span /><span /><span /></summary><div>{modules.map(([slug, title]) => <Link key={slug} to={`/${slug}`}>{title}</Link>)}<Link to="/my-lab">My laboratory</Link></div></details>
    </header>
    {location.pathname !== "/" && <div className="sl-breadcrumb"><Link to="/">Home</Link><span>/</span><span aria-current="page">{pageTitle}</span><Link className="sl-back-home" to="/"><IconX size={12} /> Back to home</Link></div>}
  </>;
}
