import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { getJobs, matchCV } from './services/api'
import type { Area, Filters, Job, Match } from './services/api'
import './App.css'

const areas: Record<Area, string> = { tech: 'Tecnologia', marketing: 'Marketing', design: 'Design' }
const modes = { remote: 'Remoto', hybrid: 'Híbrido', onsite: 'Presencial', unknown: 'Não informado' }
const regions = [['PE','Pernambuco'],['SC','Santa Catarina'],['RJ','Rio de Janeiro'],['SP','São Paulo'],['MG','Minas Gerais'],['PR','Paraná'],['RS','Rio Grande do Sul'],['CE','Ceará'],['BA','Bahia'],['DF','Distrito Federal']]
const hubs = [{code:'PE',title:'Recife e Pernambuco',description:'Explore oportunidades no ecossistema pernambucano.',mark:'PE',color:'mint'},{code:'SC',title:'Florianópolis e SC',description:'Descubra vagas nas empresas catarinenses.',mark:'SC',color:'violet'},{code:'SP',title:'São Paulo',description:'Oportunidades em tecnologia, marketing e design.',mark:'SP',color:'blue'},{code:'RJ',title:'Rio de Janeiro',description:'Encontre novas oportunidades no estado.',mark:'RJ',color:'gold'}]
function Icon({name}: {name:'search'|'pin'|'arrow'|'file'}) {
  return <svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">{name==='search'?<><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4"/></>:name==='pin'?<><path d="M20 10c0 6-8 11-8 11S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/></>:name==='file'?<><path d="M6 3h8l4 4v14H6zM14 3v5h4M9 12h6M9 16h6"/></>:<path d="m9 6 6 6-6 6"/>}</svg>
}
function App() {
  const [q,setQ]=useState('')
  const [region,setRegion]=useState('')
  const [area,setArea]=useState<Area|''>('')
  const [filters,setFilters]=useState<Filters>({})
  const [jobs,setJobs]=useState<Job[]>([])
  const [total,setTotal]=useState(0)
  const [counts,setCounts]=useState<Record<string,number>>({})
  const [loading,setLoading]=useState(true)
  const [error,setError]=useState('')
  const [offset,setOffset]=useState(0)
  const [file,setFile]=useState<File|null>(null)
  const [matches,setMatches]=useState<Match[]|null>(null)
  const [cvSkills,setCvSkills]=useState<string[]>([])
  const [matchError,setMatchError]=useState('')
  const [matching,setMatching]=useState(false)
  const [matchTotal,setMatchTotal]=useState(0)
  const [matchMethod,setMatchMethod]=useState('')
  const [detail,setDetail]=useState<Job|null>(null)
  const [saved,setSaved]=useState<string[]>(()=>{try {const value:unknown=JSON.parse(localStorage.getItem('jobradar.saved')||'[]');return Array.isArray(value)?value.filter((v):v is string=>typeof v==='string'):[]} catch{return []}})
  const resultsRef=useRef<HTMLElement>(null)
  const cvRef=useRef<HTMLElement>(null)
  const matchRequest=useRef<AbortController|null>(null)
  useEffect(()=>{
    const controller=new AbortController()
    getJobs({...filters,limit:12,offset},controller.signal).then(data=>{setJobs(data.items);setTotal(data.total);setError('')}).catch((err:Error)=>{if(!controller.signal.aborted){setError(err.message);setJobs([]);setTotal(0)}}).finally(()=>{if(!controller.signal.aborted)setLoading(false)})
    return ()=>controller.abort()
  },[filters,offset])
  useEffect(()=>{
    const controller=new AbortController()
    Promise.allSettled(hubs.map(async hub=>[hub.code,(await getJobs({region:hub.code,limit:1},controller.signal)).total] as const)).then(results=>{if(!controller.signal.aborted)setCounts(Object.fromEntries(results.flatMap(r=>r.status==='fulfilled'?[r.value]:[])))})
    return ()=>controller.abort()
  },[])
  useEffect(()=>()=>matchRequest.current?.abort(),[])
  function search(next:Filters) {
    matchRequest.current?.abort()
    setMatching(false);setMatches(null);setMatchError('');setLoading(true);setOffset(0);setFilters(next)
    resultsRef.current?.scrollIntoView({behavior:'smooth'})
  }
  function submit(event:FormEvent) {event.preventDefault();search({q:q.trim(),region:region||undefined,area:area||undefined})}
  function chooseHub(code:string){setRegion(code);search({q:q.trim(),region:code,area:area||undefined})}
  function chooseArea(value:Area|''){setArea(value);search({...filters,area:value||undefined})}
  function remote(){setRegion('');search({q:q.trim(),area:area||undefined,modality:'remote',brazil_remote:true})}
  function reset(){setQ('');setRegion('');setArea('');search({})}
  function toggleSaved(id:string){const next=saved.includes(id)?saved.filter(x=>x!==id):[...saved,id];setSaved(next);try{localStorage.setItem('jobradar.saved',JSON.stringify(next))}catch{/* browser storage unavailable */}}
  async function analyze(event:FormEvent) {
    event.preventDefault()
    if(!file)return
    if(file.size>5*1024*1024){setMatchError('O arquivo deve ter até 5 MB.');return}
    matchRequest.current?.abort()
    const controller=new AbortController();matchRequest.current=controller
    setMatching(true);setMatchError('');setMatches(null)
    try {const result=await matchCV(file,{...filters,limit:100},controller.signal);if(!controller.signal.aborted){setMatches(result.items);setCvSkills(result.cv_skills);setMatchTotal(result.total);setMatchMethod(result.method);resultsRef.current?.scrollIntoView({behavior:'smooth'})}}
    catch(err){if(!controller.signal.aborted)setMatchError(err instanceof Error?err.message:'Não foi possível analisar.')}
    finally{if(!controller.signal.aborted)setMatching(false)}
  }
  function row(job:Job,match?:Match){
    return <article className="job-row" key={job.id}><div className="job-identity"><span className="company-mark">{job.company.slice(0,2).toUpperCase()}</span><div><button className="job-title" onClick={()=>setDetail(job)}>{job.title}</button><p>{job.company} · {modes[job.modality]} · {job.location||'Local não informado'}{job.salary?' · '+job.salary:''}</p>{job.demo&&<span className="demo">Vaga fictícia</span>}{match&&<div className="match-info"><strong>{match.score===null?'Sem pontuação':match.score+'% de match'}</strong><span>Encontradas: {match.matched_skills.join(', ')||'Nenhuma'}</span><span>Não encontradas: {match.skills_not_found.join(', ')||'Nenhuma'}</span></div>}</div></div><div className="job-actions"><button className="outline" aria-pressed={saved.includes(job.id)} onClick={()=>toggleSaved(job.id)}>{saved.includes(job.id)?'Salva':'Salvar'}</button>{!job.demo&&/^https?:\/\//i.test(job.url)?<a className="dark" href={job.url} target="_blank" rel="noreferrer">Candidatar</a>:<button className="dark" onClick={()=>setDetail(job)}>Detalhes</button>}</div></article>
  }
  return <>
    <header className="topbar"><div className="nav-inner"><a className="brand" href="#" onClick={reset}>jobradar<span>:</span></a><nav aria-label="Navegação principal"><button className={!filters.modality?'active':''} onClick={reset}>Vagas</button><button className={filters.modality==='remote'?'active':''} onClick={remote}>Remoto</button><a href="#polos">Polos de tecnologia</a><a href="#curriculo">Compatibilidade</a></nav><button className="dark profile" onClick={()=>cvRef.current?.scrollIntoView({behavior:'smooth'})}>Meu currículo</button></div></header>
    <main>
      <section className="hero"><div className="decor" aria-hidden="true"><span className="float f1">PE</span><span className="float f2">⌘</span><span className="float f3">JS</span><span className="float f4">✳</span><span className="float f5">SC</span><span className="float f6">↗</span></div><div className="container hero-content"><p className="eyebrow">TECNOLOGIA, MARKETING E DESIGN</p><h1>Encontre o seu próximo passo:</h1><form className="search" onSubmit={submit}><label className="search-field"><Icon name="search"/><input aria-label="Cargo ou palavra-chave" placeholder="Cargo ou palavra-chave" value={q} maxLength={200} onChange={e=>setQ(e.target.value)}/></label><span className="search-divider"/><label className="search-field"><Icon name="pin"/><select aria-label="Localização" value={region} onChange={e=>setRegion(e.target.value)}><option value="">Localização</option>{regions.map(([code,name])=><option key={code} value={code}>{name}</option>)}</select></label><button className="dark search-button">Buscar</button></form></div></section>
      <div className="container content"><section id="polos"><h2>Principais polos contratando</h2><div className="hub-grid">{hubs.map(hub=><article className="hub-card" key={hub.code}><header><span className={'hub-mark '+hub.color}>{hub.mark}</span><div><h3>{hub.title}</h3><small>Brasil</small></div></header><div className="hub-body"><p>{hub.description}</p><span className="tag">Vagas por região</span></div><button className="hub-footer" onClick={()=>chooseHub(hub.code)}><span>{counts[hub.code]===undefined?'Explorar vagas':counts[hub.code]+' vagas no radar'}</span><Icon name="arrow"/></button></article>)}</div></section>
      <div className="lower-grid"><section ref={resultsRef} id="vagas"><div className="section-heading"><h2>{matches?'Vagas compatíveis':'Vagas no radar'}</h2><button className="text-link" onClick={reset}>Ver todas as vagas</button></div><div className="filters" aria-label="Área profissional">{([['','Todas'],...Object.entries(areas)] as [Area|'',string][]).map(([value,label])=><button key={value} aria-pressed={area===value} onClick={()=>chooseArea(value)}>{label}</button>)}</div>
      {matches!==null?<><p className="result-meta">{matchTotal} vagas analisadas · {cvSkills.length} habilidades no currículo{matchTotal>matches.length?' · Exibindo as primeiras '+matches.length:''}</p><p className="result-meta">{matchMethod}</p>{matches.length?matches.map(m=>row(m.job,m)):<p className="empty">Nenhuma vaga encontrada com esses filtros.</p>}</>:loading?<p className="empty" role="status">Carregando vagas…</p>:error?<div className="empty" role="alert">Não foi possível carregar as vagas. Verifique se a API está rodando. <button className="text-link" onClick={()=>search({...filters})}>Tentar novamente</button></div>:<><p className="result-meta">{total} oportunidades encontradas</p>{jobs.length?jobs.map(j=>row(j)):<p className="empty">Nenhuma vaga encontrada. Altere os filtros ou execute a coleta.</p>}<div className="pagination">{offset>0&&<button className="outline" onClick={()=>{setLoading(true);setOffset(Math.max(0,offset-12))}}>Anterior</button>}{offset+12<total&&<button className="outline" onClick={()=>{setLoading(true);setOffset(offset+12)}}>Próxima</button>}</div></>}
      </section><aside ref={cvRef} id="curriculo" className="resume"><Icon name="file"/><h3>Encontre vagas para seu perfil</h3><p>Compare suas habilidades com as vagas disponíveis no radar.</p><form onSubmit={analyze}><label className="file-label">Seu currículo<input type="file" accept=".pdf,.docx,.txt" onChange={e=>setFile(e.target.files?.[0]||null)}/></label><small>PDF, DOCX ou TXT · até 5 MB</small><button className="dark" disabled={!file||matching}>{matching?'Analisando…':'Analisar compatibilidade'}</button></form>{matchError&&<p role="alert">{matchError}</p>}</aside></div></div>
    </main><footer className="site-footer"><div className="container"><span className="brand">jobradar<span>:</span></span><p>Radar independente de oportunidades.</p></div></footer>
    {detail&&<div className="modal-backdrop" onClick={()=>setDetail(null)}><section role="dialog" aria-modal="true" aria-label="Detalhes da vaga" className="modal" onClick={e=>e.stopPropagation()}><button className="close" aria-label="Fechar detalhes" onClick={()=>setDetail(null)}>×</button><h2>{detail.title}</h2><p>{detail.company} · {detail.location} · {modes[detail.modality]}</p>{detail.demo&&<p className="demo">Vaga fictícia</p>}<p className="description">{detail.description}</p><div className="skills">{detail.skills.map(s=><span className="tag" key={s}>{s}</span>)}</div>{!detail.demo&&/^https?:\/\//i.test(detail.url)&&<a className="dark" href={detail.url} target="_blank" rel="noreferrer">Ver publicação original</a>}</section></div>}
  </>
}
export default App
