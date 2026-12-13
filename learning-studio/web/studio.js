const browserStorage = document.documentElement.dataset.storage === 'browser';
function currentRoute() {
  if (!browserStorage) return location.pathname+location.search;
  return location.hash.startsWith('#/') ? location.hash.slice(1) : '/';
}
// A copied link or a new tab needs the same static entry point as an ordinary click.
function studioLinks(scope) {
  if (!browserStorage) return;
  for (const link of scope.querySelectorAll('a[href^="/"]:not([data-exit])')) {
    if (link.origin!==location.origin || link.target) continue;
    link.dataset.route=link.pathname+link.search;
    link.href='#'+link.dataset.route;
  }
}
const pathOnly = () => currentRoute().split('?')[0];
function pushRoute(url) {
  if (url !== currentRoute()) history.pushState({}, '', browserStorage ? '#' + url : url);
}
const icons={
 home:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 orbit:'M3 15c-3-4 12-15 17-12s-7 17-15 17c-8-1-1-14 10-13 8 0 7 10-1 11-5 1-12-7-10-12',
 flag:'M5 21V4m0 1c5-5 9 5 15 0l-2 4 2 4c-6 5-10-5-15 0',
 brain:'M12 6c-1-4-6-4-7 0-3 1-3 5-1 7-3 4 1 8 5 7 2 1 3-1 3-3V6Zm0 0c1-4 6-4 7 0 3 1 3 5 1 7 3 4-1 8-5 7-2 1-3-1-3-3M5 6c0 2 1 3 3 3M4 14c2-1 3 0 4 1m11-9c0 2-1 3-3 3m4 5c-2-1-3 0-4 1',
 video:'M4 4h16a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z m6 4 5 3.5-5 3.5z',
 play:'m7 4 13 8-13 8z',book:'M2 5c4-2 7-1 10 1 3-2 6-3 10-1v14c-4-2-7-1-10 1-3-2-6-3-10-1zM12 6v14',
 path:'M5 5h11a4 4 0 0 1 0 8H8a3 3 0 0 0 0 6h11m-2-2 2 2-2 2',
 compass:'M12 3a9 9 0 1 1 0 18 9 9 0 0 1 0-18z m4 5-3 6-5 2 3-6z',
 brief:'M3 7h18v13H3z M8 7V4h8v3M3 12q9 5 18 0',chart:'M3 3v17h18M7 15v-4m5 4V7m5 8V4',
 note:'M5 3h15v18H5z M9 3v18m3-13h5m-5 4h4',backup:'M12 3v12m-4-4 4 4 4-4M4 16v4h16v-4',
 shield:'m12 2 8 3v6c0 5-3 8-8 11-5-3-8-6-8-11V5z M8 12l3 3 5-6',
 logout:'M10 4H5v16h5m-1-8h12m-4-4 4 4-4 4',cloud:'M6 17a4 4 0 0 1-1-8 6 6 0 0 1 11-2 5 5 0 0 1 2 10M9 16l2 2 4-5',
 menu:'M3 6h18M3 12h18M3 18h18',panel:'M3 4h18v16H3z M9 4v16',logic:'M2 8h5m-5 8h5m10-4h5M7 5h4a7 7 0 0 1 0 14H7z',
 bolt:'m14 2-9 12h6l-1 8 9-13h-6z',binary:'M2 8l2-2v12m11-10 2-2v12M9 6h2q1 0 1 1v10q0 1-1 1H9q-1 0-1-1V7q0-1 1-1z',
 chip:'M6 6h12v12H6z M9 3v3m6-3v3M9 18v3m6-3v3M3 9h3m-3 6h3m12-6h3m-3 6h3',pulse:'M2 15h4V7h6v9h6V8h4',result:'M3 17l5-5 4 3 8-9m-5 0h5v5'};
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
function icon(i){return '<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="'+icons[i]+'"/></svg>';}
all('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon));
const sections=[['STUDIO',[['/','Overview','home'],['/dynamic','NovaLearn','orbit'],['/quests','Ascension','flag'],['/cognition','Human DNA','brain'],['/rescue','Visual rescue','video'],['/practice','Arena','book']]],['WORKSPACE',[['/pathways','Learning paths','path'],['/interests','Career interests','compass'],['/coach','Evolution','brief'],['/coach/opportunities','Horizon','compass'],['/growth','Status Window','chart'],['/results','Practice results','result'],['/memory','Cortex','note'],['/backup','Backup','backup']]]];
$('#nav').innerHTML=sections.map(([label,links])=>'<p class="nav-label">'+label+'</p>'+links.map(([p,n,i])=>'<a class="navlink" href="'+p+'">'+icon(i)+n+'</a>').join('')).join('');
const topics=[['digital-logic','Digital logic','AND and NAND gate behavior','Digital circuits','logic','mint'],['ohm-law','Ohm’s law','Voltage, current and resistance','Circuit theory','bolt','amber'],['binary','Binary numbers','Place values and base conversion','Number systems','binary','purple'],['gpio','GPIO','Input and output pin direction','Embedded systems','chip','blue'],['frequency','Frequency','Periods and repeating signals','Signal fundamentals','pulse','rose']];
$('#concepts').innerHTML=topics.map(([s,t,d,c,i,color])=>'<div class="concept-row"><span class="tile '+color+'">'+icon(i)+'</span><div class="concept-copy"><strong>'+t+'</strong><small>'+d+'</small></div><span class="category">'+c+'</span><button data-open="'+s+'" aria-label="Open '+t+' lab">Open lab</button></div>').join('');
let worker,serial=0,visit=0,posting=false;const pending=new Map();
function rpc(data){
 if(!worker){worker=new Worker(browserStorage ? 'studio-worker.js' : '/engine.js');worker.onmessage=({data:r})=>{const cb=pending.get(r.id);if(!cb)return;pending.delete(r.id);r.error?cb.reject(Error(r.error)):cb.resolve(r);};worker.onerror=()=>{for(const cb of pending.values())cb.reject(Error('The learning engine could not load. Reload this page to try again.'));pending.clear();worker.terminate();worker=null;};}
 return new Promise((resolve,reject)=>{const id=++serial;pending.set(id,{resolve,reject});worker.postMessage({...data,id});});
}
function stats(s){if(!s)return;for(const b of all('#concepts button'))b.textContent=s.lessons.some(row=>row[1]===b.dataset.open)?'Resume lab':'Open lab';const box=$('#reviews');box.hidden=!s.due;if(s.due){box.textContent=s.due+' spaced review'+(s.due===1?' is':'s are')+' due. ';const a=document.createElement('a');a.href='/dynamic';a.textContent='Open reviews';box.append(a);studioLinks(box);}}
function menu(open){document.body.classList.toggle('open',open);$('#shade').hidden=!open;$('.menu').setAttribute('aria-expanded',String(open));if(!open&&document.activeElement?.closest('#side')&&matchMedia('(max-width:790px)').matches)$('.menu').focus();}
function nav(){let key='/'+(pathOnly().split('/')[1]||'');if(key==='/quiz')key='/practice';let name='Learning studio';for(const a of all('.navlink')){const current=(a.dataset.route||a.pathname)===(pathOnly()==='/coach/opportunities'?pathOnly():key);a.classList.toggle('current',current);if(current){a.setAttribute('aria-current','page');name=a.textContent;}else a.removeAttribute('aria-current');}$('#crumb').textContent=name;}
const statusLabel=$('#status'),activity=$('#activity');
function activityMode(on){$('#home').hidden=on;activity.hidden=!on;}
function problem(e){activityMode(true);const box=document.createElement('div');box.className='panel';const h=document.createElement('h2');h.textContent='Workspace needs attention';const p=document.createElement('p');p.textContent=e.message;const b=document.createElement('button');b.textContent='Reload workspace';b.onclick=()=>location.reload();box.append(h,p,b);activity.prepend(box);statusLabel.textContent=browserStorage?'Check device storage or network':'Check cloud connection';}
function decorate(){
 studioLinks(activity);
 fillNotebookDraft();
 for(const v of all('#activity video[src^="/rescue/video/"]'))v.src=v.getAttribute('src').replace('/rescue/video/',browserStorage?'learning-studio/web/videos/':'/videos/');
 for(const l of all('#activity label:not([for])')){const n=l.nextElementSibling;if(n?.matches('input,select,textarea')){if(!n.id)n.id='field-'+(++serial);l.htmlFor=n.id;}}
 for(const name of ['provider','consent','lookup']){const e=activity.querySelector('input[name='+name+']');if(e)e.disabled=true;}
 const topic=activity.querySelector('input[list="dynamic-topics"]');if(topic){
   const list=activity.querySelector('#dynamic-topics'),select=document.createElement('select');select.name='topic';select.required=true;select.setAttribute('aria-label','Concept');select.add(new Option('Choose a concept',''));
   for(const o of list.options)select.add(new Option(o.value,o.value));if(topic.value)select.value=[...select.options].find(o=>o.value.toLowerCase()===topic.value.toLowerCase())?.value||'';topic.replaceWith(select);}
}
async function route(url,method='GET',body='',historyMode='push'){
 const ticket=++visit,mutate=method==='POST';menu(false);
 try{
  if(!mutate){if(historyMode==='push')pushRoute(url);nav();if(url==='/'){activityMode(false);document.title='Learning studio · HUMANOVA';window.scrollTo(0,0);return;}activityMode(true);activity.innerHTML='<p class="loading" role="status">'+(browserStorage&&!worker?'Loading your learning engine… The first visit downloads about 14 MB.':'Opening your activity…')+'</p>';}
  else{posting=true;activity.setAttribute('aria-busy','true');statusLabel.textContent='Saving activity…';}
  const r=await rpc({command:'route',method,url,body});if(ticket!==visit)return;
  stats(r.summary);statusLabel.textContent=browserStorage?'Saved on this device':mutate&&r.view.status<400?'Saved to cloud':'Cloud connected';
  if(r.view.status===303){posting=false;return await route(r.view.location);}
  if(mutate&&r.view.status<400){
   const f=new URLSearchParams(body);const canonical=url==='/quiz'?'/results':['/dynamic/sim','/dynamic/check'].includes(url)?'/dynamic/view?id='+encodeURIComponent(f.get('id')):url.startsWith('/rescue/')?'/rescue?topic='+encodeURIComponent(f.get('topic')||''):null;
   if(canonical)pushRoute(canonical);
  }
  activityMode(true);nav();activity.innerHTML=r.view.html||'<p>Activity complete.</p>';document.title=(r.view.title||'Learning studio')+' · HUMANOVA';decorate();window.scrollTo(0,0);$('#main').focus({preventScroll:true});
 }catch(e){if(ticket===visit){if(!mutate)activity.replaceChildren();problem(e);}}
 finally{if(mutate){posting=false;activity.removeAttribute('aria-busy');}}
}
const questionCards = [
  {
    field: 'Storytelling',
    title: 'Can the same scene tell two different stories?',
    guide: 'A train leaves while someone stands on the platform. Write one sentence that makes this feel like a loss, and another that makes it feel like a relief.',
    hint: 'Keep the train and the platform. Change one detail about what the person was hoping for.'
  },
  {
    field: 'Everyday design',
    title: 'Could someone use your design in the dark?',
    guide: 'Pick an object you know well. Imagine two of its controls feel identical. How would you help someone tell them apart by touch?',
    hint: 'Choose a kettle, a backpack, or a remote. Try changing the shape of just one part.'
  },
  {
    field: 'History',
    title: 'What can an old photograph leave out?',
    guide: 'Imagine finding one photograph of a crowded market. Write down one thing the photograph shows and one question you would ask before describing life in that town.',
    hint: 'Think about the hour, the occasion, or who stood outside the frame.'
  },
  {
    field: 'Language',
    title: 'How would you explain a word that has no easy translation?',
    guide: 'Choose a word from a language you know. Describe a small moment when someone would use it.',
    hint: 'Picture two friends in a specific place. What happens just before one of them says the word?'
  },
  {
    field: 'Observation',
    title: 'How many ways can you explain one clue?',
    guide: 'You see a wet patch on a pavement on a sunny day. Invent two possible explanations. Name one detail you could look for to tell them apart.',
    hint: 'Look beyond the patch itself. Its shape or the surrounding ground might help.'
  },
  {
    field: 'Decision-making',
    title: 'What would change your mind?',
    guide: 'Two friends recommend different books. You have time to read just one. What would you ask them, and what answer would change your choice?',
    hint: 'Choose what you want from the book first. Then think of a question that tells you whether it offers that.'
  }
];
const deck = $('#question-deck');
const questionInput = $('#question-response');
const responses = new Map();
let remainingCards = [];
let currentCard = null;
let notebookDraft = null;

function nextCard() {
  if (!remainingCards.length) {
    remainingCards = questionCards.slice();
    for (let i = remainingCards.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [remainingCards[i], remainingCards[j]] = [remainingCards[j], remainingCards[i]];
    }
    const last = remainingCards.length - 1;
    if (remainingCards[last] === currentCard) {
      [remainingCards[0], remainingCards[last]] = [remainingCards[last], remainingCards[0]];
    }
  }
  return remainingCards.pop();
}

function openQuestion(card) {
  currentCard = card;
  $('#question-field').textContent = card ? card.field : 'Your notebook';
  $('#question-title').textContent = card ? card.title : 'What have you been wondering?';
  $('#question-guide').textContent = card ? card.guide : 'Start with a question in your own words. You can add ideas and keep it in your private notes.';
  $('#question-hint').open = false;
  $('#question-hint').hidden = !card;
  $('#question-hint p').textContent = card?.hint || '';
  $('#response-label').textContent = card ? 'My first thought (optional)' : 'My question';
  questionInput.value = responses.get(card) || '';
  questionInput.required = !card;
  questionInput.setCustomValidity('');
  $('#next-question').hidden = !card;
  if (!deck.open) deck.showModal();
  if (card) $('#question-title').focus(); else questionInput.focus();
}

$('#draw-question').addEventListener('click', () => openQuestion(nextCard()));
$('#ask-question').addEventListener('click', () => openQuestion(null));
$('#next-question').addEventListener('click', () => openQuestion(nextCard()));
questionInput.addEventListener('input', () => {
  responses.set(currentCard, questionInput.value);
  questionInput.setCustomValidity('');
});
$('#open-notebook').addEventListener('click', () => {
  const text = questionInput.value.trim();
  if (!currentCard && !text) {
    questionInput.setCustomValidity('Write a question to continue.');
    questionInput.reportValidity();
    return;
  }
  notebookDraft = {
    topic: currentCard ? currentCard.title : text.slice(0, 200),
    body: currentCard ? [currentCard.guide, text].filter(Boolean).join('\n\n') : text
  };
  deck.close();
  route('/memory');
});

function fillNotebookDraft() {
  if (!notebookDraft || pathOnly() !== '/memory') return;
  const form = activity.querySelector('form[action="/memory/add"]');
  if (!form) return;
  form.elements.topic.value = notebookDraft.topic;
  form.elements.body.value = notebookDraft.body;
  notebookDraft = null;
}

document.addEventListener('click',e=>{
 const m=e.target.closest('[data-menu]');if(m){menu(m.dataset.menu==='open');return;}if(e.target.id==='shade'){menu(false);return;}
 const b=e.target.closest('[data-open]');if(b){if(!posting)route('/studio/open','POST',new URLSearchParams({slug:b.dataset.open}).toString());return;}
 const a=e.target.closest('a[href]');
 if (!a || a.hasAttribute('data-exit') || a.target || a.origin!==location.origin ||
     e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.pathname.startsWith('/sign')) return;
 if (a.classList.contains('skip')) { e.preventDefault(); $('#main').focus(); return; }
 if (a.hash && !a.dataset.route) return;
 e.preventDefault();
 if(!posting) route(a.dataset.route || a.pathname+a.search);
});
document.addEventListener('submit',async e=>{
 if(!activity.contains(e.target))return;e.preventDefault();if(posting)return;
 const f=e.target,u=new URL(f.getAttribute('action')||currentRoute(),location.href),method=f.method.toUpperCase(),fields=new URLSearchParams(new FormData(f));if(e.submitter?.name)fields.set(e.submitter.name,e.submitter.value);
 if(u.pathname==='/backup'&&method==='POST'){try{const r=await rpc({command:'backup'});const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([r.bytes],{type:'application/vnd.sqlite3'}));a.download='humanova.db';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);}catch(err){problem(err);}return;}
 if(method==='GET'){u.search=fields.toString();route(u.pathname+u.search);}else route(u.pathname+u.search,method,fields.toString());
});
studioLinks(document);
addEventListener('popstate',()=>route(currentRoute(),'GET','','none'));
addEventListener('keydown',e=>{if(e.key==='Escape')menu(false);});
route(currentRoute(),'GET','','none');
if(!browserStorage&&location.pathname==='/')rpc({command:'summary'}).then(r=>{stats(r.summary);statusLabel.textContent='Cloud connected';}).catch(()=>{statusLabel.textContent='Cloud unavailable';});
