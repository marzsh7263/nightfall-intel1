import React, { useEffect, useMemo, useState } from 'react';
import {
  Activity, Search, Image, Globe, ShieldCheck, FileText, Terminal,
  Menu, X, ExternalLink, Download, LoaderCircle, LockKeyhole, Radar,
  Database, Github, ChevronRight, AlertTriangle, CheckCircle2
} from 'lucide-react';

const API = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');
const nav = [
  ['Overview', Activity], ['Public Search', Search], ['Image Lab', Image],
  ['Username Research', Radar], ['Domain Intel', Globe],
  ['Exposure Monitor', ShieldCheck], ['Reports', FileText]
];

function Starfield() {
  const stars = useMemo(() => Array.from({length: 95}, (_,i) => ({
    left: `${(i * 37.17) % 100}%`, top: `${(i * 61.73) % 100}%`,
    delay: `${(i % 13) * -.7}s`, duration: `${3 + (i % 7)}s`,
    size: i % 9 === 0 ? 2 : 1
  })), []);
  const [pointer, setPointer] = useState({x: 50, y: 50});
  return <div className="space" onPointerMove={e => setPointer({
    x: e.clientX / window.innerWidth * 100, y: e.clientY / window.innerHeight * 100
  })} style={{'--px':`${pointer.x}%`,'--py':`${pointer.y}%`}}>
    <div className="nebula" />
    {stars.map((s,i)=><i key={i} className="star" style={{left:s.left,top:s.top,animationDelay:s.delay,animationDuration:s.duration,width:s.size,height:s.size}} />)}
    <div className="gridglow" />
  </div>;
}

function App() {
  const [page,setPage] = useState('Overview');
  const [mobile,setMobile] = useState(false);
  const [query,setQuery] = useState('');
  const [username,setUsername] = useState('');
  const [consent,setConsent] = useState(false);
  const [domain,setDomain] = useState('');
  const [domainConsent,setDomainConsent] = useState(false);
  const [file,setFile] = useState(null);
  const [result,setResult] = useState(null);
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState('');
  const [reports,setReports] = useState([]);

  async function callApi(path, options={}) {
    setBusy(true); setError(''); setResult(null);
    try {
      const response = await fetch(`${API}${path}`, options);
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Request failed');
      setResult(data);
      setReports(old => [{id:Date.now(), title:path.replace('/api/',''), data, time:new Date().toISOString()}, ...old].slice(0,20));
    } catch(e) { setError(e.message || 'Unable to reach API. Check backend and API URL.'); }
    finally { setBusy(false); }
  }
  const post = (path, body) => callApi(path, {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)
  });
  function download(data, filename='nightfall-report.json') {
    const blob = new Blob([JSON.stringify(data,null,2)], {type:'application/json'});
    const url = URL.createObjectURL(blob); const a = document.createElement('a');
    a.href=url; a.download=filename; a.click(); URL.revokeObjectURL(url);
  }
  function renderResult() {
    if (!result) return null;
    return <section className="result-panel">
      <div className="result-head"><div><span className="eyebrow">RESEARCH OUTPUT</span><h3>Analysis complete</h3></div>
        <button className="icon-btn" onClick={()=>download(result)} title="Download JSON"><Download size={17}/></button></div>
      <pre>{JSON.stringify(result,null,2)}</pre>
    </section>;
  }
  function run() {
    if (page==='Public Search') {
      if(query.trim().length<2) return setError('Enter at least two characters.');
      post('/api/search',{query,count:10});
    } else if(page==='Username Research') {
      if(!consent) return setError('Confirm you have authorization to research this username.');
      post('/api/username',{username,consent_confirmed:consent,count:10});
    } else if(page==='Domain Intel') {
      post('/api/domain',{domain});
    } else if(page==='Exposure Monitor') {
      if(!domainConsent) return setError('Confirm you own or administer this domain.');
      post('/api/exposure',{domain,authorization_confirmed:domainConsent});
    }
  }
  const current = nav.find(n=>n[0]===page);
  return <><Starfield/><div className="app-shell">
    <aside className={`sidebar ${mobile?'show':''}`}>
      <div className="brand"><div className="brand-mark"><Radar size={23}/></div><div><b>NIGHTFALL<span> INTEL</span></b><small>PUBLIC RESEARCH SYSTEM</small></div><button className="close-mobile" onClick={()=>setMobile(false)}><X/></button></div>
      <div className="side-label">WORKSPACE</div>
      {nav.map(([label,Icon])=><button key={label} className={`nav-item ${page===label?'active':''}`} onClick={()=>{setPage(label);setResult(null);setError('');setMobile(false)}}><Icon size={17}/><span>{label}</span>{page===label&&<ChevronRight size={15}/>}</button>)}
      <div className="sidebar-bottom"><div className="secure-note"><LockKeyhole size={16}/><span>Privacy-first research<br/><b>Local processing where possible</b></span></div><small>BUILD 1.0.0 · NIGHTFALL INTEL</small></div>
    </aside>
    <main className="main">
      <header className="topbar"><button className="mobile-menu" onClick={()=>setMobile(true)}><Menu/></button><div className="crumb">NIGHTFALL <span>/</span> {page.toUpperCase()}</div><div className="top-status"><i/> SYSTEM READY</div></header>
      <div className="content">
        <section className="hero">
          <div><div className="eyebrow"><span className="pulse"/> PUBLIC INFORMATION WORKSPACE</div><h1>{page==='Overview'?'See the public web.':page}</h1><p>{page==='Overview'?'A privacy-conscious workspace for researching public sources, domains and digital exposure.':'Research public information responsibly with traceable sources and exportable evidence.'}</p></div>
          <div className="hero-orb"><Radar size={47}/><span/></div>
        </section>
        {page==='Overview' ? <>
          <div className="stats">
            <Stat icon={Search} label="SEARCH PROVIDER" value="Brave API" note="Configure API key"/>
            <Stat icon={Globe} label="DOMAIN INTEL" value="DNS · RDAP" note="Live lookups"/>
            <Stat icon={Image} label="IMAGE LAB" value="Metadata" note="In-memory processing"/>
            <Stat icon={ShieldCheck} label="EXPOSURE" value="HIBP domain" note="Verified domains only"/>
          </div>
          <div className="section-title"><div><span className="eyebrow">RESEARCH MODULES</span><h2>Choose a workspace</h2></div></div>
          <div className="module-grid">{nav.slice(1).map(([label,Icon],i)=><button className="module-card" key={label} onClick={()=>{setPage(label);setResult(null)}}><div className="module-icon"><Icon size={21}/></div><h3>{label}</h3><p>{['Search indexed public web results.','Inspect metadata without facial recognition.','Search public results for an authorized username.','Review DNS, registration, TLS and headers.','Check verified-domain breach exposure.','Review and export research evidence.'][i]}</p><span>OPEN MODULE <ChevronRight size={14}/></span></button>)}</div>
          <div className="notice"><ShieldCheck size={18}/><p><b>Privacy by design</b><br/>No facial identification, private-account access, credential disclosure or private-person tracking.</p></div>
        </> : page==='Public Search' ? <ToolCard title="Public web search" desc="Search indexed public webpages through your configured search provider."><label>Search query</label><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search public websites, topics or organizations"/><Action busy={busy} onClick={run}>Search public web</Action></ToolCard>
        : page==='Username Research' ? <ToolCard title="Consent-based username research" desc="Search public search-engine results for a username you are authorized to research. Matches do not prove account ownership."><label>Username</label><input value={username} onChange={e=>setUsername(e.target.value)} placeholder="e.g. example_user"/><label className="check"><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)}/> I have the subject's consent or other lawful authorization.</label><Action busy={busy} onClick={run}>Search public results</Action></ToolCard>
        : page==='Domain Intel' ? <ToolCard title="Domain intelligence" desc="Inspect public DNS records, RDAP registration events, TLS certificate information and common HTTP security headers."><label>Domain</label><input value={domain} onChange={e=>setDomain(e.target.value)} placeholder="example.com"/><Action busy={busy} onClick={run}>Analyze domain</Action></ToolCard>
        : page==='Exposure Monitor' ? <ToolCard title="Verified-domain exposure monitor" desc="Uses Have I Been Pwned domain search. You must own or administer the domain and complete verification with the provider. No passwords or account identifiers are displayed."><label>Verified domain</label><input value={domain} onChange={e=>setDomain(e.target.value)} placeholder="your-company.com"/><label className="check"><input type="checkbox" checked={domainConsent} onChange={e=>setDomainConsent(e.target.checked)}/> I own or administer this domain and have completed provider verification.</label><Action busy={busy} onClick={run}>Check domain exposure</Action></ToolCard>
        : page==='Image Lab' ? <ToolCard title="Image metadata inspection" desc="Read file properties and non-sensitive EXIF metadata. No face matching or identity lookup is performed. Files are processed in memory and not saved."><label>Select image (max 8 MB)</label><input type="file" accept="image/jpeg,image/png,image/webp,image/tiff" onChange={e=>setFile(e.target.files?.[0]||null)}/><Action busy={busy} onClick={()=>{if(!file)return setError('Choose an image first.');const fd=new FormData();fd.append('file',file);callApi('/api/image-metadata',{method:'POST',body:fd})}}>Inspect metadata</Action></ToolCard>
        : <div className="tool-card"><span className="eyebrow">EVIDENCE ARCHIVE</span><h2>Research reports</h2><p>Reports created during this browser session. Download an individual JSON record.</p>{reports.length===0?<div className="empty">No reports yet. Run a research module to create one.</div>:reports.map(r=><div className="report-row" key={r.id}><div><b>{r.title}</b><small>{new Date(r.time).toLocaleString()}</small></div><button className="icon-btn" onClick={()=>download(r.data,`nightfall-${r.title}-${r.id}.json`)}><Download size={16}/></button></div>)}</div>}
        {busy&&<div className="loading"><LoaderCircle className="spin"/> Running public-source checks…</div>}
        {error&&<div className="error"><AlertTriangle size={17}/>{error}</div>}
        {renderResult()}
        <footer><span>NIGHTFALL INTEL © 2026</span><span>RESPONSIBLE RESEARCH · PUBLIC SOURCES ONLY</span></footer>
      </div>
    </main>
  </div></>;
}
function Stat({icon:Icon,label,value,note}){return <div className="stat"><Icon/><small>{label}</small><b>{value}</b><span>{note}</span></div>}
function ToolCard({title,desc,children}){return <section className="tool-card"><span className="eyebrow">INTELLIGENCE MODULE</span><h2>{title}</h2><p>{desc}</p><div className="form-stack">{children}</div></section>}
function Action({busy,onClick,children}){return <button className="primary-btn" disabled={busy} onClick={onClick}>{busy?<LoaderCircle className="spin" size={16}/>:<Search size={16}/>} {children}</button>}
export default App;
