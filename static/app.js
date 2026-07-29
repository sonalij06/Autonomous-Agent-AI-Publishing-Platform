const AGENTS = {
  BloggerOrchestrator: {icon:'🤖',label:'Orchestrator'},
  ResearchAgent:       {icon:'🔍',label:'Research Agent'},
  PlannerLoop:         {icon:'🔄',label:'Planner Loop'},
  BlogPlannerAgent:    {icon:'📋',label:'Blog Planner'},
  OutlineCheckerAgent: {icon:'✅',label:'Outline Checker'},
  WriterLoop:          {icon:'🔄',label:'Writer Loop'},
  BlogWriterAgent:     {icon:'✍️',label:'Blog Writer'},
  ContentCheckerAgent: {icon:'📝',label:'Content Checker'},
  SEOAgent:            {icon:'🔎',label:'SEO Agent'},
  ImageSuggesterAgent: {icon:'🖼️',label:'Image Suggester'},
};
const ORDER = Object.keys(AGENTS);

let jobId = null, timer = null;
const $=id=>document.getElementById(id);

// ── Form submit ──────────────────────────────────────────────────────
$('form').addEventListener('submit', async e=>{
  e.preventDefault();
  const body = {
    topic: $('topic').value.trim(),
    audience: $('audience').value.trim()||'general readers',
    tone: $('tone').value,
    export_format: $('fmt').value,
  };
  setLoading(true); resetUI();
  try {
    const r = await fetch('/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    if(!r.ok) throw new Error(await r.text());
    const j = await r.json();
    jobId = j.job_id;
    $('progressCard').classList.remove('hidden');
    buildPipeline();
    poll();
  } catch(err){ alert('Error: '+err.message); setLoading(false); }
});

// ── Polling ──────────────────────────────────────────────────────────
function poll(){
  if(timer) clearInterval(timer);
  timer = setInterval(async()=>{
    if(!jobId) return;
    try{
      const r = await fetch(`/api/jobs/${jobId}`);
      if(!r.ok) return;
      const job = await r.json();
      updatePipeline(job);
      if(job.status==='completed'||job.status==='failed'){
        clearInterval(timer);
        setLoading(false);
        if(job.status==='completed') showResult(job);
        else $('barLabel').textContent='❌ Failed: '+(job.error||'');
        loadHistory();
      }
    }catch(e){}
  },2000);
}

// ── Pipeline UI ──────────────────────────────────────────────────────
function buildPipeline(){
  $('pipeline').innerHTML = ORDER.map(n=>{
    const m = AGENTS[n];
    return `<div class="step pending" id="s-${n}">
      <span class="step-icon">${m.icon}</span>
      <div class="step-info"><div class="step-name">${m.label}</div><div class="step-msg">Waiting…</div></div>
      <span class="step-badge s-pending">Pending</span></div>`;
  }).join('');
}

function updatePipeline(job){
  let done=0;
  (job.agent_progress||[]).forEach(ap=>{
    const el=$(`s-${ap.agent_name}`);
    if(!el) return;
    el.className=`step ${ap.status}`;
    el.querySelector('.step-badge').className=`step-badge s-${ap.status}`;
    el.querySelector('.step-badge').textContent=ap.status;
    if(ap.message) el.querySelector('.step-msg').textContent=ap.message;
    if(ap.status==='completed') done++;
  });
  const pct=Math.round((done/ORDER.length)*100);
  $('bar').style.width=pct+'%';
  $('barLabel').textContent=job.status==='running'?`Running… ${done}/${ORDER.length} agents done`
    :job.status==='completed'?'✅ All agents finished!':'❌ Pipeline failed';
}

// ── Result ───────────────────────────────────────────────────────────
function showResult(job){
  $('resultCard').classList.remove('hidden');
  $('blogView').innerHTML = renderMd(job.content||'');
  $('seoView').textContent = JSON.stringify(job.seo_metadata||{},null,2);
  renderImages(job.image_suggestions||{});
  renderLog(job.agent_progress||[]);
  const btns=$('exportBtns'); btns.innerHTML='';
  if(job.export_urls?.markdown) btns.append(dlBtn(job.job_id,'markdown','📄 .md'));
  if(job.export_urls?.html)     btns.append(dlBtn(job.job_id,'html','🌐 .html'));
  $('resultCard').scrollIntoView({behavior:'smooth',block:'start'});
}

function dlBtn(id,fmt,label){
  const a=document.createElement('a');
  a.href=`/api/download/${id}/${fmt}`;
  a.download=`blog.${fmt==='markdown'?'md':fmt}`;
  a.className='btn-sm btn-dl'; a.textContent=label;
  return a;
}

function renderImages(data){
  const c=$('imgView');
  if(!data||!Object.keys(data).length){c.innerHTML='<p class="empty">No image suggestions.</p>';return;}
  let h='';
  if(data.hero_image) h+=imgCard('🖼️ Hero Image',data.hero_image);
  if(data.social_share_image) h+=imgCard('📱 OG Social Image',data.social_share_image);
  (data.sections||[]).forEach((s,i)=>h+=imgCard(`Section ${i+1}`,s));
  c.innerHTML=h||'<p class="empty">'+esc(JSON.stringify(data))+'</p>';
}

function imgCard(title,s){
  const q=s.search_query||s.description||'';
  return `<div class="img-card">
    <h4>${title}${s.image_type?` <span style="font-weight:400;color:var(--muted)">(${esc(s.image_type)})</span>`:''}
    </h4>
    <p><span class="lbl">Description:</span> ${esc(s.description||'—')}</p>
    ${s.alt_text?`<p><span class="lbl">Alt text:</span> ${esc(s.alt_text)}</p>`:''}
    ${q?`<a class="unsplash" href="https://unsplash.com/s/photos/${encodeURIComponent(q)}" target="_blank">🔍 Unsplash: "${esc(q)}"</a>`:''}
  </div>`;
}

function renderLog(progress){
  $('logView').innerHTML=progress.map(ap=>`
    <div class="log-entry ${ap.status}">
      <div class="log-name">${AGENTS[ap.agent_name]?.icon||'⚙️'} ${AGENTS[ap.agent_name]?.label||ap.agent_name}
        <span style="color:var(--muted);font-weight:400"> — ${ap.status}</span></div>
      <div class="log-preview">${esc(ap.output_preview||ap.message||'(no output)')}</div>
    </div>`).join('')||'<p class="empty">No logs.</p>';
}

// ── Tabs ─────────────────────────────────────────────────────────────
document.querySelectorAll('.tab').forEach(t=>t.addEventListener('click',()=>{
  document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(x=>x.classList.remove('active'));
  t.classList.add('active');
  document.getElementById('tab-'+t.dataset.tab)?.classList.add('active');
}));

// ── History ──────────────────────────────────────────────────────────
async function loadHistory(){
  try{
    const r=await fetch('/api/jobs'); if(!r.ok) return;
    const jobs=await r.json();
    const c=$('historyList');
    if(!jobs.length){c.innerHTML='<p class="empty">No blogs yet.</p>';return;}
    c.innerHTML=jobs.map(j=>`
      <div class="h-item">
        <div>
          <div class="h-topic">${esc(j.topic)}</div>
          <div class="h-meta">${j.job_id.slice(0,8)}… · <span class="badge b-${j.status}">${j.status}</span></div>
        </div>
        <div class="h-actions">
          ${j.status==='completed'?`
            <button class="btn-sm" onclick="viewJob('${j.job_id}')">👁 View</button>
            <a class="btn-sm btn-dl" href="/api/download/${j.job_id}/markdown" download="blog.md">📄 MD</a>
            <a class="btn-sm btn-dl" href="/api/download/${j.job_id}/html" download="blog.html">🌐 HTML</a>
          `:''}
        </div>
      </div>`).join('');
  }catch(e){}
}

async function viewJob(id){
  try{
    const r=await fetch(`/api/jobs/${id}`); if(!r.ok) return;
    const job=await r.json();
    jobId=id; resetUI();
    $('progressCard').classList.remove('hidden');
    buildPipeline(); updatePipeline(job);
    if(job.status==='completed') showResult(job);
    window.scrollTo({top:0,behavior:'smooth'});
  }catch(e){}
}

// ── Helpers ──────────────────────────────────────────────────────────
function setLoading(on){
  $('submitBtn').disabled=on;
  $('btnText').classList.toggle('hidden',on);
  $('btnLoad').classList.toggle('hidden',!on);
}
function resetUI(){
  $('progressCard').classList.add('hidden');
  $('resultCard').classList.add('hidden');
  $('pipeline').innerHTML='';
  $('bar').style.width='0%';
  $('barLabel').textContent='Initializing…';
}
function esc(s){
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function renderMd(md){
  return '<p>'+esc(md)
    .replace(/^### (.+)$/gm,'</p><h3>$1</h3><p>')
    .replace(/^## (.+)$/gm,'</p><h2>$1</h2><p>')
    .replace(/^# (.+)$/gm,'</p><h1>$1</h1><p>')
    .replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>')
    .replace(/\*(.+?)\*/g,'<em>$1</em>')
    .replace(/`(.+?)`/g,'<code>$1</code>')
    .replace(/^&gt; (.+)$/gm,'</p><blockquote>$1</blockquote><p>')
    .replace(/^- (.+)$/gm,'<li>$1</li>')
    .replace(/\n\n/g,'</p><p>')+'</p>';
}

// ── Init ─────────────────────────────────────────────────────────────
loadHistory();
