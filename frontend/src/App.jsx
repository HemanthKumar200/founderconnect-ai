import { useEffect, useState } from 'react'
import { BrowserRouter, NavLink, Route, Routes, useNavigate, useParams, useLocation } from 'react-router-dom'
import { LayoutDashboard, UserRound, Search, Users, Mail, Send, Settings as SettingsIcon, LogOut, Menu, X, Upload, ExternalLink, Building2, MapPin, ArrowRight, CheckCircle2, Copy, Download, Sparkles } from 'lucide-react'
import axios from 'axios'

const api = axios.create({
  baseURL: (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, ''),
  withCredentials: true,
})

const nav = [
  ['Overview','/app','',LayoutDashboard], ['My Profile','/app/profile','',UserRound], ['Discover','/app/discover','',Search],
  ['Recommendations','/app/recommendations','',Users], ['Email Studio','/app/email','',Mail], ['Outreach','/app/outreach','',Send],
]

function Shell({children}) {
  const [open,setOpen]=useState(false)
  return <div className="app-shell">
    <aside className={open?'sidebar open':'sidebar'}>
      <button className="close-mobile" onClick={()=>setOpen(false)}><X/></button>
      <NavLink to="/" className="brand"><div className="brand-mark">FC</div><span>FounderConnect <b>AI</b></span></NavLink>
      <nav>{nav.map(([label,path,,Icon])=>{const ItemIcon=Icon||LayoutDashboard; return <NavLink key={path} to={path} end={path==='/app'} className={({isActive})=>isActive?'nav-item active':'nav-item'}><ItemIcon size={19}/>{label}</NavLink>})}</nav>
      <div className="sidebar-bottom"><NavLink to="/app/settings" className="nav-item"><SettingsIcon size={19}/>Settings</NavLink></div>
    </aside>
    <main className="main"><header className="topbar"><button className="menu" onClick={()=>setOpen(true)}><Menu/></button><div className="topbar-title">FounderConnect AI</div><div className="avatar">FD</div></header><div className="content">{children}</div></main>
  </div>
}

function Landing(){
  const navigate=useNavigate()
  return <div className="landing">
    <header className="landing-nav"><div className="brand"><div className="brand-mark">FC</div><span>FounderConnect <b>AI</b></span></div><button className="btn ghost" onClick={()=>navigate('/app')}>Sign in</button></header>
    <section className="hero-section"><div className="hero-copy"><div className="eyebrow">FOR STUDENTS &amp; EARLY-CAREER TALENT</div><h1>Connect with the right founders,<br/><span>not just more founders.</span></h1><p>Discover relevant Indian startup founders and create thoughtful, evidence-based outreach using your profile and resume.</p><div className="hero-actions"><button className="btn primary" onClick={()=>navigate('/app/profile')}>Build your profile <ArrowRight size={18}/></button><button className="btn secondary" onClick={()=>navigate('/app/discover')}>Explore startups</button></div><div className="trust"><CheckCircle2 size={16}/>Privacy-first <span/><CheckCircle2 size={16}/>No paid AI required</div></div>
    <div className="hero-card"><div className="mini-card top"><div className="founder-avatar">RK</div><div><b>Rajesh Kumar</b><small>Co-founder · FinTech startup</small></div><div className="score">92%</div></div><div className="mini-card"><div className="match-dot"/></div><div className="email-preview"><b>Hi Rajesh,</b><p>I am particularly interested in your work in digital payments and scalable financial infrastructure...</p><div className="preview-footer"><span>Evidence-based</span><span>Personalised</span></div></div></div></section>
    <section className="steps"><h2>From profile to meaningful outreach</h2><div className="step-grid">{[['01','Create your profile','Upload a resume or enter your background manually.'],['02','Discover relevant founders','Get ranked recommendations based on real startup data.'],['03','Craft and track outreach','Generate, edit, save and safely test each email.']].map(([n,t,d])=><div className="step" key={n}><div className="step-number">{n}</div><h3>{t}</h3><p>{d}</p></div>)}</div></section>
  </div>
}

function PageHeader({title,subtitle,action}){return <div className="page-header"><div><h1>{title}</h1>{subtitle&&<p>{subtitle}</p>}</div>{action}</div>}
function Notice({children,type='success'}){return children?<div className={'notice '+type}>{children}</div>:null}

function Dashboard(){
  const [data,setData]=useState(null)
  useEffect(()=>{api.get('/dashboard/').then(r=>setData(r.data))},[])
  if(!data)return <div className="loading">Loading dashboard...</div>
  return <><PageHeader title="Overview" subtitle="Your FounderConnect workspace"/><div className="stats"><Stat title="Total startups" value={data.total_startups} icon={Building2}/><Stat title="Recommended founders" value={data.recommended_founders} icon={Users}/><Stat title="Saved drafts" value={data.saved_drafts} icon={Mail}/><Stat title="Outreach activity" value={data.outreach_activity} icon={Send}/></div>
  <div className="dashboard-grid"><section className="panel"><div className="panel-head"><h3>Profile completion</h3><b>{data.profile_completion}%</b></div><div className="progress"><span style={{width:data.profile_completion+'%'}}/></div><p>Complete your profile to improve founder relevance.</p><NavLink className="text-link" to="/app/profile">Update profile <ArrowRight size={15}/></NavLink></section><section className="panel"><h3>Quick actions</h3><div className="quick-grid"><NavLink to="/app/discover"><Search/>Discover startups</NavLink><NavLink to="/app/recommendations"><Users/>View recommendations</NavLink><NavLink to="/app/email"><Mail/>Open email studio</NavLink></div></section></div>
  <section className="panel recent"><h3>Recent activity</h3>{data.recent_activity.length?<table><tbody>{data.recent_activity.map(o=><tr key={o.id}><td>{o.startup}</td><td>{o.subject}</td><td><span className={'badge '+o.status.toLowerCase().replace(' ','-')}>{o.status}</span></td></tr>)}</tbody></table>:<div className="empty">No outreach activity yet.</div>}</section></>
}
function Stat({title,value,icon:Icon}){return <div className="stat"><div className="stat-icon"><Icon size={20}/></div><div><span>{title}</span><b>{value}</b></div></div>}

function Profile(){
  const [profile,setProfile]=useState(null);const [notice,setNotice]=useState('')
  useEffect(()=>{api.get('/profile/').then(r=>{
    const data=r.data
    ;['skills','preferred_roles','preferred_locations'].forEach(key=>{
      if(typeof data[key]==='string') data[key]=data[key].split(',').map(v=>v.trim()).filter(Boolean)
      if(!Array.isArray(data[key])) data[key]=[]
    })
    setProfile(data)
  })},[])
  if(!profile)return <div className="loading">Loading profile...</div>
  const set=(k,v)=>setProfile(p=>({...p,[k]:v}))
  const save=async()=>{await api.post('/profile/',profile);setNotice('Profile saved successfully.')}
  const upload=async(e)=>{
    const file=e.target.files?.[0];if(!file)return
    const form=new FormData();form.append('resume',file)
    try{const r=await api.post('/profile/parse-resume/',form);setProfile(p=>({...p,...r.data.extracted}));setNotice('Resume text extracted. Review and edit the fields below.')}catch(err){setNotice(err.response?.data?.error||'Resume could not be processed')}
  }
  return <><PageHeader title="My Profile" subtitle="Build a strong profile for better founder matches"/><Notice>{notice}</Notice><div className="profile-grid"><section className="panel upload-panel"><h3>Resume</h3><label className="dropzone"><Upload/><b>Upload PDF resume</b><span>PDF, up to 3 MB</span><input type="file" accept=".pdf,application/pdf" onChange={upload}/></label><div className="divider"/><h3>Personal information</h3><Field label="Full name" value={profile.name} onChange={v=>set('name',v)}/><Field label="Email" value={profile.email} onChange={v=>set('email',v)}/><Field label="College" value={profile.college} onChange={v=>set('college',v)}/><Field label="Graduation year" value={profile.graduation_year} onChange={v=>set('graduation_year',v)}/></section>
  <section className="panel"><h3>Experience &amp; interests</h3><Field label="Education" value={profile.education} textarea onChange={v=>set('education',v)}/><Field label="Experience" value={profile.experience} textarea onChange={v=>set('experience',v)}/><Field label="Projects" value={profile.projects} textarea onChange={v=>set('projects',v)}/><Field label="Interests" value={profile.interests} onChange={v=>set('interests',v)}/>
  <label>Skills</label><div className="tags">{(profile.skills||[]).map(s=><span className="tag" key={s}>{s}<button onClick={()=>set('skills',profile.skills.filter(x=>x!==s))}>×</button></span>)}</div><Field label="Add skills (comma separated)" value={(profile.skills||[]).join(', ')} onChange={v=>set('skills',v)}/>
  <Field label="Preferred roles" value={(profile.preferred_roles||[]).join(', ')} onChange={v=>set('preferred_roles',v)}/><Field label="Preferred locations" value={(profile.preferred_locations||[]).join(', ')} onChange={v=>set('preferred_locations',v)}/><button className="btn primary" onClick={save}>Save profile</button></section></div></>
}
function Field({label,value='',textarea=false,onChange}){return <label className="field">{label}{textarea?<textarea value={value||''} onChange={e=>onChange(e.target.value)}/>:<input value={value||''} onChange={e=>onChange(e.target.value)}/>}</label>}

function Discover(){
  const [items,setItems]=useState([]),[search,setSearch]=useState(''),[industry,setIndustry]=useState('')
  const load=()=>api.get('/startups/',{params:{search,industry}}).then(r=>setItems(r.data))
  useEffect(()=>{load()},[])
  return <><PageHeader title="Discover Startups" subtitle="Explore genuine Indian startup data"/><div className="filters"><div className="searchbox"><Search size={18}/><input placeholder="Search startups or domains" value={search} onChange={e=>setSearch(e.target.value)} onKeyDown={e=>e.key==='Enter'&&load()}/></div><select value={industry} onChange={e=>{setIndustry(e.target.value);api.get('/startups/',{params:{industry:e.target.value}}).then(r=>setItems(r.data))}}><option value="">All industries</option><option>FinTech</option><option>Developer Tools</option><option>HealthTech</option><option>Artificial Intelligence</option><option>Enterprise Software</option><option>Aerospace</option></select></div><div className="card-grid">{items.map(s=><article className="startup-card" key={s.id}><div className="startup-logo">{s.name.slice(0,2).toUpperCase()}</div><div className="startup-meta"><h3>{s.name}</h3><span className="industry">{s.industry}</span></div><p>{s.description}</p><div className="location"><MapPin size={15}/>{s.headquarters||'India'}</div><div className="card-foot"><span>{s.founder_count} founder</span><a href={s.website} target="_blank" rel="noreferrer">Website <ExternalLink size={14}/></a><a href={s.source_url} target="_blank" rel="noreferrer">Source</a></div></article>)}</div></>
}

function Recommendations(){
  const [items,setItems]=useState([]);const [loading,setLoading]=useState(true);const navigate=useNavigate()
  useEffect(()=>{api.post('/recommendations/',{}).then(r=>setItems(r.data)).finally(()=>setLoading(false))},[])
  if(loading)return <div className="loading">Calculating founder relevance...</div>
  return <><PageHeader title="Founder Recommendations" subtitle="Ranked dynamically from your profile"/><div className="notice">Scores are a relevance heuristic, not a hiring probability.</div><div className="recommendation-list">{items.map(f=><article className="founder-card" key={f.id}><div className="founder-avatar">{f.name.split(' ').map(x=>x[0]).join('').slice(0,2)}</div><div className="founder-main"><h3>{f.name}</h3><p>{f.designation} · {f.startup.name}</p><div className="reason"><b>Why recommended</b> {f.why_recommended}</div><div className="tags">{f.matching_skills.slice(0,5).map(s=><span className="tag" key={s}>{s}</span>)}</div></div><div className="founder-actions"><div className="score-ring">{Math.round(f.match_score)}%</div><button className="btn secondary" onClick={()=>navigate('/app/founder/'+f.id)}>View profile</button><button className="btn primary" onClick={()=>navigate('/app/email',{state:{founderId:f.id}})}>Generate email</button></div></article>)}</div></>
}

function FounderProfile(){
  const {id}=useParams();const [founder,setFounder]=useState(null);const navigate=useNavigate()
  useEffect(()=>{api.get('/founders/'+id+'/').then(r=>setFounder(r.data))},[id])
  if(!founder)return <div className="loading">Loading founder...</div>
  return <><PageHeader title={founder.name} subtitle={founder.designation+' · '+founder.startup.name}/><div className="profile-detail-grid"><section className="panel"><h3>Professional profile</h3><p>{founder.biography}</p>{founder.professional_profile_url&&<a className="text-link" href={founder.professional_profile_url} target="_blank" rel="noreferrer">View professional profile <ExternalLink size={15}/></a>}<div className="source-box"><b>Data source</b><a href={founder.source_url} target="_blank" rel="noreferrer">{founder.source_url}</a><small>Checked {founder.source_checked_at}</small></div></section><section className="panel"><h3>{founder.startup.name}</h3><p>{founder.startup.description}</p><div className="tags">{founder.startup.technologies.map(t=><span className="tag" key={t}>{t}</span>)}</div><div className="email-status"><span>Email discovery status</span><b>{founder.email_verification_status}</b></div><button className="btn primary" onClick={()=>navigate('/app/email',{state:{founderId:founder.id}})}>Generate outreach <Sparkles size={16}/></button></section></div></>
}

function EmailStudio(){
  const location=useLocation()
  const [founders,setFounders]=useState([]),[founderId,setFounderId]=useState(''),[tone,setTone]=useState('Professional'),[purpose,setPurpose]=useState('Internship opportunity'),[subject,setSubject]=useState(''),[body,setBody]=useState(''),[notice,setNotice]=useState(''),[evidence,setEvidence]=useState(null)
  useEffect(()=>{api.get('/founders/').then(r=>{setFounders(r.data);const preset=location.state?.founderId;if(preset)setFounderId(String(preset));else if(r.data[0])setFounderId(String(r.data[0].id))})},[location.state])
  useEffect(()=>{if(founderId)generate()},[founderId])
  const generate=async()=>{try{const r=await api.post('/emails/generate/',{founder_id:Number(founderId),tone,purpose});setSubject(r.data.subject);setBody(r.data.email_body);setEvidence(r.data.evidence);setNotice('Email generated from your profile and verified startup evidence.') }catch(e){setNotice('Could not generate the email.')}}
  const save=async()=>{await api.post('/outreach/',{founder_id:Number(founderId),subject,email_body:body,status:'Draft',match_score:80});setNotice('Draft saved to Outreach.')}
  const copy=()=>navigator.clipboard?.writeText('Subject: '+subject+'\n\n'+body).then(()=>setNotice('Email copied to clipboard.'))
  const download=()=>{const blob=new Blob(['Subject: '+subject+'\n\n'+body],{type:'text/plain'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='founderconnect-email.txt';a.click()}
  const testSend=async()=>{const recipient=prompt('Enter the configured TEST_RECIPIENT_EMAIL address:', '');if(!recipient)return;if(!window.confirm('Send this as a test email only to the configured recipient?'))return;try{const r=await api.post('/emails/test-send/',{recipient,subject,email_body:body});setNotice(r.data.message)}catch(e){setNotice(e.response?.data?.error||e.response?.data?.message||'Test send failed.')}}
  return <><PageHeader title="Email Studio" subtitle="Personalise, preview and save outreach"/><Notice>{notice}</Notice><div className="email-grid"><section className="panel"><label>Founder<select value={founderId} onChange={e=>setFounderId(e.target.value)}><option value="">Select founder</option>{founders.map(f=><option value={f.id} key={f.id}>{f.name} · {f.startup.name}</option>)}</select></label><div className="two-col"><label>Tone<select value={tone} onChange={e=>setTone(e.target.value)}><option>Professional</option><option>Friendly</option><option>Concise</option><option>Confident</option></select></label><label>Purpose<select value={purpose} onChange={e=>setPurpose(e.target.value)}><option>Internship opportunity</option><option>Full-time opportunity</option><option>Networking</option><option>Project collaboration</option></select></label></div><button className="btn primary full" onClick={generate}><Sparkles size={16}/>Generate / regenerate</button>{evidence&&<div className="evidence"><b>Personalisation evidence</b><p>{evidence.skills?.join(', ')||'Profile interests'} · {evidence.industry}</p><a href={evidence.founder_source} target="_blank" rel="noreferrer">Verified startup source</a></div>}</section>
  <section className="panel editor"><label>Subject<input value={subject} onChange={e=>setSubject(e.target.value)}/></label><label>Email<textarea value={body} onChange={e=>setBody(e.target.value)}/></label><div className="editor-actions"><button className="btn secondary" onClick={copy}><Copy size={16}/>Copy</button><button className="btn secondary" onClick={download}><Download size={16}/>Download</button><button className="btn secondary" onClick={testSend}>Test send</button><button className="btn primary" onClick={save}>Save draft</button></div></section></div></>
}

function Outreach(){
  const [items,setItems]=useState([]),[search,setSearch]=useState(''),[status,setStatus]=useState('')
  const load=()=>api.get('/outreach/',{params:{search,status}}).then(r=>setItems(r.data))
  useEffect(()=>{load()},[])
  const patch=async(o,status)=>{await api.patch('/outreach/'+o.id+'/',{status});load()}
  const archive=async(o)=>{if(window.confirm('Archive this outreach record?')){await api.delete('/outreach/'+o.id+'/');load()}}
  return <><PageHeader title="Outreach Tracker" subtitle="Manage saved drafts and activity"/><div className="filters"><div className="searchbox"><Search size={18}/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search founder, startup or subject"/></div><select value={status} onChange={e=>{setStatus(e.target.value);api.get('/outreach/',{params:{status:e.target.value}}).then(r=>setItems(r.data))}}><option value="">All statuses</option>{['Draft','Ready','Test Sent','Contacted','Replied','Follow-up','Archived'].map(s=><option key={s}>{s}</option>)}</select></div><section className="panel table-panel"><table><thead><tr><th>Founder</th><th>Startup</th><th>Subject</th><th>Status</th><th>Updated</th><th></th></tr></thead><tbody>{items.map(o=><tr key={o.id}><td>{o.founder}</td><td>{o.startup}</td><td>{o.subject}</td><td><select className="status-select" value={o.status} onChange={e=>patch(o,e.target.value)}>{['Draft','Ready','Test Sent','Contacted','Replied','Follow-up','Archived'].map(s=><option key={s}>{s}</option>)}</select></td><td>{new Date(o.updated_at).toLocaleDateString()}</td><td><button className="icon-button" title="Archive" onClick={()=>archive(o)}>×</button></td></tr>)}</tbody></table>{!items.length&&<div className="empty">No outreach records found.</div>}</section></>
}

function Settings(){
  const [notice,setNotice]=useState('')
  const removeData=async()=>{
    if(!window.confirm('Delete your profile and associated outreach records?')) return
    await api.delete('/profile/')
    setNotice('Stored profile and associated outreach data deleted.')
  }
  return <><PageHeader title="Settings" subtitle="Privacy and email configuration"/><Notice>{notice}</Notice><section className="panel settings-panel"><h3>Privacy</h3><p>FounderConnect keeps profile and outreach records associated with the current browser session. Data can be managed from this workspace.</p><h3>Test email</h3><p>Real founder sending is disabled. Test sending requires <code>TEST_RECIPIENT_EMAIL</code> and optional SMTP environment variables.</p><button className="btn secondary" onClick={removeData}>Delete stored profile data</button></section></>
}

export default function App(){return <BrowserRouter><Routes><Route path="/" element={<Landing/>}/><Route path="/app" element={<Shell><Dashboard/></Shell>}/><Route path="/app/profile" element={<Shell><Profile/></Shell>}/><Route path="/app/discover" element={<Shell><Discover/></Shell>}/><Route path="/app/recommendations" element={<Shell><Recommendations/></Shell>}/><Route path="/app/founder/:id" element={<Shell><FounderProfile/></Shell>}/><Route path="/app/email" element={<Shell><EmailStudio/></Shell>}/><Route path="/app/outreach" element={<Shell><Outreach/></Shell>}/><Route path="/app/settings" element={<Shell><Settings/></Shell>}/></Routes></BrowserRouter>}
