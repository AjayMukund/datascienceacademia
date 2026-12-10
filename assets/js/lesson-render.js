/* ════════════════════════════════════════════════════════════════════════════
   DSA lesson renderer — shared by the portal lesson page (student/lesson.html) and the
   app lesson page (student/app-lesson.html, shown inside the Android app).
   Turns a window.DSA_LESSON_CONTENT entry into HTML; styles live in portal.css (.tl-*).
════════════════════════════════════════════════════════════════════════════ */
/* ── Text lesson renderer ──────────────────────────────────────────────── */
function buildTextLesson(key, lesson){
  const content = window.DSA_LESSON_CONTENT && window.DSA_LESSON_CONTENT[key];
  if(!content) return `<div class="tl-wrap"><p style="color:var(--fog2);">Content not found for key: <code>${key}</code></p></div>`;
  const weekLabel = lesson._module ? `<span class="tl-meta-week">${lesson._module}</span>` : '';
  // practice notebook: content.colab = repo path of the .ipynb (opens in Google Colab straight from GitHub)
  const colab = content.colab ? `<a class="tl-colab" href="https://colab.research.google.com/github/AjayMukund/datascienceacademia/blob/main/${content.colab}" target="_blank" rel="noopener">▶ Practise in Google Colab</a>` : '';
  // practice files: content.practice = site path of a download (e.g. the Power BI practice zip)
  const practice = content.practice ? `<a class="tl-colab" href="../${content.practice}" download><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5M12 15V3"/></svg> Practice files</a>` : '';
  return `<div class="tl-wrap">
    <div class="tl-meta">${weekLabel}${(content.duration_mins||lesson.duration_mins)?`<span class="tl-meta-dur"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg> ${content.duration_mins||lesson.duration_mins} min</span>`:''}${colab}${practice}</div>
    ${(content.sections||[]).map(renderTLSection).join('')}
  </div>`;
}
function renderTLSection(s){
  if(s.type==='text') return s.body;
  if(s.type==='figure'){   // diagram or chart: src is relative to the site root
    return `<figure class="tl-fig${s.wide?' tl-fig-wide':''}"><img src="../${s.src}" alt="${escHtml(s.alt||'')}" loading="lazy" decoding="async">${s.caption?`<figcaption>${s.caption}</figcaption>`:''}</figure>`;
  }
  if(s.type==='mistakes'){ // common beginner mistakes: items = [{wrong, right, why}]
    return `<div class="tl-mistakes"><div class="tl-mistakes-label">Common mistakes</div>${(s.items||[]).map(m=>`<div class="tl-mistake">${m.title?`<div class="tl-mistake-title">${m.title}</div>`:''}<div class="tl-mistake-pair${Math.max(...(m.wrong+'\n'+m.right).split('\n').map(l=>l.length))>34?' tl-mistake-stack':''}"><div class="tl-mk-bad"><span class="tl-mk-sign">✗</span><pre><code>${highlight(escHtml(m.wrong),s.lang||'python')}</code></pre></div><div class="tl-mk-good"><span class="tl-mk-sign">✓</span><pre><code>${highlight(escHtml(m.right),s.lang||'python')}</code></pre></div></div><p>${m.why}</p></div>`).join('')}</div>`;
  }
  if(s.type==='resources'){ // "Go deeper": items = [{title, url, kind}]
    return `<div class="tl-resources"><div class="tl-resources-label">Go deeper</div><ul>${(s.items||[]).map(r=>`<li><a href="${r.url}" target="_blank" rel="noopener">${r.title}</a>${r.kind?`<span class="tl-res-kind">${r.kind}</span>`:''}${r.note?`<div class="tl-res-note">${r.note}</div>`:''}</li>`).join('')}</ul></div>`;
  }
  if(s.type==='tip')  return `<div class="tl-tip"><strong><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18h6M10 22h4"/><path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.61 4.61 0 0 1 8.91 14"/></svg> Tip &nbsp;</strong>${s.body}</div>`;
  if(s.type==='warn') return `<div class="tl-warn"><strong><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3z"/><path d="M12 9v4M12 17h.01"/></svg> Watch out &nbsp;</strong>${s.body}</div>`;
  if(s.type==='code'){
    const id='c'+Math.random().toString(36).slice(2,7);
    const lang=s.lang||'python';
    const out=s.out?`<div class="tl-output"><div class="tl-output-label">Output</div><pre class="tl-output-text">${escHtml(s.out.replace(/^\n+|\s+$/g,''))}</pre></div>`:'';
    return `<div class="tl-code"><div class="tl-code-header"><span class="tl-code-lang">${lang}</span><button class="tl-code-copy" onclick="copyCode('${id}')">Copy</button></div><pre id="${id}"><code>${highlight(escHtml(s.src),lang)}</code></pre></div>${out}`;
  }
  if(s.type==='exercise'){
    const hid='h'+Math.random().toString(36).slice(2,7);
    const sid='s'+Math.random().toString(36).slice(2,7);
    const lang=s.lang||'python';
    const sol=s.solution?`<button class="tl-solution-toggle" onclick="var el=document.getElementById('${sid}');el.classList.toggle('open');this.textContent=el.classList.contains('open')?'Hide Solution':'Show Solution'">Show Solution</button><div class="tl-solution-body" id="${sid}"><div class="tl-code" style="margin-top:.75rem;"><div class="tl-code-header"><span class="tl-code-lang">solution</span></div><pre><code>${highlight(escHtml(s.solution),lang)}</code></pre></div></div>`:'';
    // Older courses keep the task in `hint` and have no `body`: show it as the task, not behind a button.
    const task=s.body||s.hint||'';
    const hint=s.body?(s.hint||''):'';
    const taskHtml=task?(/^\s*</.test(task)?task:`<p class="tl-exercise-task">${task}</p>`):'';
    const hintBtn=hint?`<button class="tl-hint-toggle" onclick="var el=document.getElementById('${hid}');el.classList.toggle('open');this.textContent=el.classList.contains('open')?'Hide Hint':'Show Hint'">Show Hint</button>`:'';
    return `<div class="tl-exercise"><div class="tl-exercise-label"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5z"/></svg> Exercise</div><div class="tl-exercise-title">${s.title||'Practice'}</div>${taskHtml}<div class="tl-exercise-hint">${hintBtn}${sol}<div class="tl-hint-body" id="${hid}">${hint}</div></div></div>`;
  }
  return '';
}
function escHtml(t){return (t||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
/* Single-pass syntax colouring (Nov 2026). The old chained .replace() version re-matched words such as "class"
   inside the <span class="…"> tags it had just inserted, which printed `class="cm">` into every commented line. */
const HL={
  py:{kw:new Set('def class return import from as if elif else for while in not and or is None True False try except finally raise with pass break continue lambda yield global nonlocal del assert async await match case'.split(' ')),
      bi:new Set('print len range type int float str bool list dict set tuple input open enumerate zip map filter sorted reversed sum min max abs round isinstance hasattr getattr setattr super any all iter next format repr object property staticmethod classmethod'.split(' ')),
      re:/(#[^\n]*)|("""[\s\S]*?"""|'''[\s\S]*?'''|[rbfuRBFU]{0,2}"(?:\\.|[^"\\\n])*"|[rbfuRBFU]{0,2}'(?:\\.|[^'\\\n])*')|(\b\d[\d_]*(?:\.\d+)?(?:[eE][+-]?\d+)?\b)|([A-Za-z_][A-Za-z0-9_]*)/g},
  sql:{kw:new Set('select from where group by order having limit offset insert into values update set delete create alter drop table index view constraint add column primary key foreign references default unique not null check serial inner left right full outer cross join on using as with recursive case when then else end and or in exists between like is distinct asc desc over partition rows range unbounded preceding following current row nulls explain analyze refresh materialized concurrently union all except intersect returning if replace temp temporary begin commit rollback grant'.split(' ')),
      bi:new Set('count sum avg min max coalesce nullif cast round trunc abs now date_trunc extract row_number rank dense_rank ntile lag lead first_value last_value nth_value generate_series string_agg array_agg upper lower length substring concat date strftime julianday ifnull iif'.split(' ')),
      re:/(--[^\n]*|\/\*[\s\S]*?\*\/)|('(?:''|[^'])*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_][A-Za-z0-9_]*)/g, ci:true},
  dax:{kw:new Set('var return in let each if then else and or not true false asc desc skip dense'.split(' ')),
      bi:new Set('calculate calculatetable filter all allexcept allselected removefilters values distinct related relatedtable sum sumx average averagex min max minx maxx count counta countrows distinctcount divide rankx topn switch selectedvalue hasonevalue isinscope isblank blank userelationship crossfilter totalytd totalmtd totalqtd datesytd datesinperiod datesbetween dateadd sameperiodlastyear previousmonth previousquarter parallelperiod calendar calendarauto addcolumns selectcolumns summarize summarizecolumns datatable format year month quarter day date eomonth today lookupvalue userprincipalname username iferror coalesce keepfilters'.split(' ')),
      re:/(\/\/[^\n]*|--[^\n]*|\/\*[\s\S]*?\*\/)|("(?:""|[^"])*")|(\b\d+(?:\.\d+)?\b)|([A-Za-z_][A-Za-z0-9_.]*)/g, ci:true},
  calc:{kw:new Set('if then elseif else end case when and or not in fixed include exclude true false null'.split(' ')),
      bi:new Set('sum avg min max count countd attr median percentile stdev var datediff datetrunc datepart datename dateadd dateparse makedate today now year quarter month week day zn ifnull isnull iif lookup running_sum running_avg rank rank_dense index first last size total window_sum window_avg window_max window_min window_percentile str int float left right mid len contains startswith endswith find replace upper lower proper trim split round abs sqrt log ln power div username'.split(' ')),
      re:/(\/\/[^\n]*)|("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_][A-Za-z0-9_]*)/g, ci:true},
  r:{kw:new Set('if else repeat while function for in next break return TRUE FALSE NULL Inf NaN NA NA_integer_ NA_real_ NA_character_ library require'.split(' ')),
      bi:new Set('c print cat paste paste0 sprintf length mean median sd var sum min max range round seq seq_along rep data.frame list matrix factor levels apply sapply lapply vapply mapply ifelse is.na which names table nrow ncol dim head tail summary str class typeof as.numeric as.integer as.character unique sort order rev set.seed rnorm runif rbinom rpois pnorm qnorm dnorm t.test chisq.test aov lm cor cor.test predict tibble filter select mutate arrange summarise summarize group_by ungroup case_when if_else across n left_join inner_join full_join anti_join pivot_longer pivot_wider ggplot aes geom_point geom_line geom_col geom_bar geom_histogram geom_boxplot geom_violin geom_density labs theme facet_wrap facet_grid ggsave read_csv write_csv readRDS saveRDS'.split(' ')),
      re:/(#[^\n]*)|("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|(\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?L?\b)|([A-Za-z_.][A-Za-z0-9_.]*)/g},
  text:{kw:new Set(),bi:new Set(),re:/(?!)/g},
  conf:{kw:new Set('FROM RUN COPY ADD CMD ENTRYPOINT ENV ARG WORKDIR EXPOSE USER HEALTHCHECK LABEL VOLUME AS if then else elif fi for do done in case esac export function resource variable output provider module data locals terraform true false null'.split(' ')),
      bi:new Set('pip python git dvc docker kubectl curl uv uvicorn pytest mlflow terraform helm vllm echo cd mkdir'.split(' ')),
      re:/(#[^\n]*)|("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_][A-Za-z0-9_-]*)/g},
  excel:{kw:new Set('true false'.split(' ')),
      bi:new Set('sum sumif sumifs count counta countblank countif countifs average averageif averageifs median min max if ifs iferror ifna and or not switch vlookup hlookup xlookup index match xmatch filter sort sortby unique sequence take vstack hstack let textjoin concat concatenate left right mid len find search trim clean upper lower proper substitute replace text value date year month day weekday weeknum isoweeknum today now datedif edate eomonth networkdays workday round roundup rounddown sumproduct offset indirect isblank isnumber istext iserror getpivotdata'.split(' ')),
      re:/(\$?[A-Z]{1,3}\$?\d+(?=\b))|("(?:""|[^"])*")|(\b\d+(?:\.\d+)?%?)|([A-Za-z_][A-Za-z0-9_.]*)/g, ci:true}
};
function highlight(c, lang){
  const raw=c.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');   // callers pass escaped text
  const g=HL[lang]||(/^(yaml|yml|bash|sh|shell|toml|dockerfile|hcl|ini)$/.test(lang)?HL.conf:HL.py);
  let out='',last=0,m;g.re.lastIndex=0;
  while((m=g.re.exec(raw))){
    out+=escHtml(raw.slice(last,m.index));
    const tok=escHtml(m[0]);
    if(m[1])out+=`<span class="cm">${tok}</span>`;
    else if(m[2])out+=`<span class="st">${tok}</span>`;
    else if(m[3])out+=`<span class="nm">${tok}</span>`;
    else{const w=g.ci?m[4].toLowerCase():m[4];out+=g.kw.has(w)?`<span class="kw">${tok}</span>`:g.bi.has(w)?`<span class="bi">${tok}</span>`:tok;}
    last=g.re.lastIndex;
  }
  return out+escHtml(raw.slice(last));
}
/* Tap a lesson figure to see it full size (figures are 760 px wide — too small to read when shrunk onto a phone) */
document.addEventListener('click', e => {
  const img = e.target.closest('.tl-fig img');
  if (!img) return;
  const ov = document.createElement('div');
  ov.className = 'tl-fig-zoom';
  ov.setAttribute('role', 'dialog');
  ov.setAttribute('aria-label', img.alt || 'Figure');
  ov.innerHTML = `<button type="button" class="tl-fig-zoom-close" aria-label="Close">✕</button><div class="tl-fig-zoom-scroll"><img src="${img.getAttribute('src')}" alt="${escHtml(img.alt || '')}"></div>`;
  const close = () => { ov.remove(); document.removeEventListener('keydown', onKey); };
  const onKey = ev => { if (ev.key === 'Escape') close(); };
  ov.addEventListener('click', ev => { if (ev.target === ov || ev.target.closest('.tl-fig-zoom-close')) close(); });
  document.addEventListener('keydown', onKey);
  document.body.appendChild(ov);
  ov.querySelector('.tl-fig-zoom-close').focus();
});
function copyCode(id){
  const el=document.getElementById(id);if(!el)return;
  navigator.clipboard.writeText(el.textContent).then(()=>{
    const btn=el.closest('.tl-code')?.querySelector('.tl-code-copy');
    if(btn){btn.textContent='Copied!';setTimeout(()=>btn.textContent='Copy',1800);}
  });
}
