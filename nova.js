import {icon} from './icons.js';
import {voiceControls} from './voice.js';
import {guide, fileAnswer} from './guide.js?v=2';
import {generate, mode, loadDevice, connectCloud, disconnect, detectNative} from './intelligence.js';

const $=selector=>document.querySelector(selector);
function element(tag,text,style) {
  const el=document.createElement(tag);
  if (text) el.textContent=text;
  if (style) el.className=style;
  return el;
}
function button(label,action,style='guide',symbol='') {
  const b=element('button',label,style);
  b.type='button';
  if (symbol) b.insertAdjacentHTML('afterbegin',icon(symbol));
  b.onclick=action;
  return b;
}
function mini(label,symbol,action) {
  const b=button('',action,'mini',symbol);
  b.setAttribute('aria-label',b.title=label);
  return b;
}
const key='humanova-nova-v1';
const state={name:'',tasks:[],notes:[],chats:[],sound:false,language:'en-IN',voice:'',timer:null};
const prompt=$('#prompt'), panel=$('#panel'), content=$('#content'), sendButton=$('#send');
const thread=$('#thread'), log=$('#messages');
let conversation, attachment, busy, modelStart, localOnly=false, loadingModel=false, downloadProgress='';
try {
  const saved=JSON.parse(localStorage.getItem(key));
  if (saved && ['tasks','notes','chats'].every(k=>Array.isArray(saved[k]))) Object.assign(state,saved);
} catch { localOnly=true; }
function notice(text) {
  $('#notice').textContent=text;
  $('#notice').hidden=!text;
}
function save() {
  try {localStorage.setItem(key,JSON.stringify(state));localOnly=false;}
  catch {localOnly=true;notice('Browser storage is full or blocked. New changes are only available in this tab.');}
  updateStatus();
}
function updateStatus() {
  $('#mode').textContent=mode();
  $('#state').textContent=localOnly?'Session only':loadingModel?'Loading device AI':mode()==='Local guide'?'Local guide · Enable AI':mode()+' active';
  const hour=new Date().getHours();
  const greeting=hour<12?'Good morning':hour<18?'Good afternoon':'Good evening';
  $('#greeting').textContent=greeting+(state.name?', '+state.name:'')+'. How can I help?';
}
function refresh() {
  prompt.style.height='auto';
  prompt.style.height=prompt.scrollHeight+'px';
  const stop=busy||voice.active;
  const hasText=prompt.value.trim().length>0;
  const label=stop?'Stop':hasText?'Send message':'Start voice mode';
  sendButton.title=label;
  sendButton.setAttribute('aria-label',label);
  sendButton.classList.toggle('stop',!!stop);
  sendButton.innerHTML=icon(stop?'stop':hasText?'send':'wave');
  $('#mic').disabled=!!busy;
}
const voice=voiceControls({state,save,notice,send,refresh});
const urls={
  studio:['Learning Studio','studio.html'],assessment:['Skill assessment','assessment.html'],
  cognition:['Human DNA','studio.html#/cognition'],notes:['Cortex','studio.html#/memory'],
  practice:['Arena','studio.html#/practice'],quests:['Ascension','studio.html#/quests'],
  coach:['Evolution','studio.html#/coach'],horizon:['Horizon','studio.html#/coach/opportunities'],
  growth:['Status Window','studio.html#/growth'],pathways:['Learning paths','studio.html#/pathways']
};
function link(id,style='chip') {
  const [title,url]=urls[id];
  const a=element('a',title,style);
  a.href=url;
  return a;
}
const prompts={
  plan:['Plan my day','Plan my day'],learn:['Teach me something','Teach me something'],
  lesson:['Another lesson','Another lesson'],example:['Give me an example','Give me an example'],
  start10:['10 min','Set a 10 minute timer'],start25:['25 min','Set a 25 minute timer'],
  start50:['50 min','Set a 50 minute timer'],stopTimer:['Stop timer','Stop timer'],
  project:['A weekend project','A weekend project'],writing:['A short story','A short story']
};
const titles={settings:'Settings',history:'Chat history',space:'My Space'};
function draw(item) {
  const row=element('article',null,'message '+item.role);
  row.setAttribute('aria-label',item.role==='user'?'You':'NOVA');
  row.append(element('div',item.text,'body'));
  if (item.role==='assistant') {
    const actions=element('div',null,'message-actions');
    for (const id of item.actions||[]) {
      if (Object.hasOwn(urls,id)) actions.append(link(id));
      if (Object.hasOwn(prompts,id)) actions.append(button(prompts[id][0],()=>send(prompts[id][1],item.context),'chip'));
      if (Object.hasOwn(titles,id)) actions.append(button(id==='settings'&&mode()==='Local guide'?'Enable AI':titles[id],()=>openPanel(id),'chip'));
      if (id==='retry') actions.append(button('Try again',()=>send(item.retry),'chip'));
      if (id==='lookup') actions.append(button('Look up on Wikipedia',()=>lookup(item.context.topic),'chip'));
    }
    if (item.source && item.source.startsWith('https://en.wikipedia.org/')) {
      const source=element('a','Read on Wikipedia','chip');
      source.href=item.source;
      source.target='_blank';
      source.rel='noopener noreferrer';
      actions.append(source);
    }
    actions.append(mini('Read aloud','sound',()=>voice.speak(item.text,true)),mini('Copy reply','copy',async()=>{
      try {await navigator.clipboard.writeText(item.text);notice('Reply copied.');}
      catch {notice('Select the text to copy it.');}
    }));
    row.append(actions);
  }
  log.append(row);
  return row;
}
function showChat(session) {
  cancel();
  attachment=null;
  $('#attachment').hidden=true;
  conversation=session;
  thread.hidden=!session;
  document.body.classList.toggle('chat',!!session);
  log.replaceChildren();
  prompt.value='';
  session?.messages.forEach(draw);
  refresh();
  window.scrollTo(0,session?document.body.scrollHeight:0);
}
function cancel() {
  if (busy && conversation?.messages.at(-1)?.role==='user') {
    conversation.messages.pop();
    log.querySelector('.message:last-of-type')?.remove();
    if (!conversation.messages.length) {
      conversation=null;
      thread.hidden=true;
      document.body.classList.remove('chat');
    }
  }
  voice.stop();
  busy?.abort();
  busy=null;
  $('.pending')?.remove();
  refresh();
  updateStatus();
}
function enter(text) {
  if (!conversation) {
    conversation={id:crypto.randomUUID(),title:text.slice(0,58),messages:[]};
    thread.hidden=false;
    document.body.classList.add('chat');
  }
  const message={text,role:'user'};
  conversation.messages.push(message);
  draw(message);
  busy=new AbortController();
  notice('');
  prompt.value='';
  refresh();
  log.append(element('div','Thinking…','pending'));
  window.scrollTo(0,document.body.scrollHeight);
  return busy;
}
function finish(request,response) {
  if (request!==busy || request.signal.aborted) return;
  busy=null;
  $('.pending')?.remove();
  const message={...response,role:'assistant'};
  conversation.messages.push(message);
  conversation.messages=conversation.messages.slice(-60);
  state.chats=[conversation,...state.chats.filter(c=>c.id!==conversation.id)].slice(0,24);
  draw(message);
  save();
  refresh();
  window.scrollTo(0,document.body.scrollHeight);
  voice.speak(message.text);
}
async function lookup(topic) {
  if (!topic||busy) return;
  voice.stop();
  const req=enter('Look up “'+topic+'” on Wikipedia');
  const params=new URLSearchParams({
    action:'query',format:'json',formatversion:'2',origin:'*',generator:'search',gsrsearch:topic,gsrlimit:'1',
    prop:'extracts',exintro:'1',explaintext:'1',exsentences:'4',redirects:'1'
  });
  try {
    const res=await fetch('https://en.wikipedia.org/w/api.php?'+params,{signal:AbortSignal.any([req.signal,AbortSignal.timeout(12000)])});
    const page=(await res.json()).query?.pages?.[0];
    if (!page?.extract) throw Error();
    finish(req,{text:page.extract.slice(0,1800),source:'https://en.wikipedia.org/?curid='+page.pageid});
  } catch {
    finish(req,{text:'I couldn’t retrieve that article. You can search directly or use an AI model.',source:'https://en.wikipedia.org/wiki/Special:Search?search='+encodeURIComponent(topic),actions:['settings']});
  }
}
async function send(text,context=conversation?.messages.at(-1)?.context) {
  if (!text?.trim()||busy) return;
  const file=attachment;
  const req=enter(text.trim()+(file?'\n📄 '+file.name:''));
  removeFile();
  try {
    let answer=file?fileAnswer(file,text):guide(text.trim(),state,context,timerTools,loadingModel || mode()!=='Local guide',conversation.messages.slice(0,-1));
    if (!answer && loadingModel) {
      $('.pending').textContent='Waiting for device AI…';
      await modelStart;
      if (req.signal.aborted) return;
    }
    if (!answer) {
      let streamed='';
      const reply=await generate(conversation.messages,req.signal,chunk=>{
        if (busy!==req || req.signal.aborted) return;
        const follow=window.scrollY+window.innerHeight>=document.body.scrollHeight-90;
        streamed+=chunk;
        $('.pending').textContent=streamed;
        if (follow) window.scrollTo(0,document.body.scrollHeight);
      });
      if (!reply) throw Error();
      answer={text:reply};
    }
    if (answer.actions?.includes('retry')) answer.retry=text;
    finish(req,answer);
  } catch {
    finish(req,{text:'I couldn’t get an AI response. Check your model in Settings, then try again.',actions:['settings','retry'],retry:text});
  }
}
function submit() {
  if (busy || !prompt.value.trim()) return;
  voice.stop();
  send(prompt.value);
}
$('#ask').onsubmit=e=>{e.preventDefault();submit();};
sendButton.onclick=()=>{
  if (busy||voice.active) cancel();
  else if (prompt.value.trim()) submit();
  else voice.listen(true);
};
prompt.addEventListener('keydown',e=>{
  if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();submit();}
});
prompt.addEventListener('input',refresh);
function removeFile(){attachment=null;$('#attachment').hidden=true;$('#file').value='';}
$('#remove-file').onclick=removeFile;
$('#add').onclick=()=>$('#file').click();
$('#file').onchange=async event=>{
  const file=event.target.files[0];
  if (!file) return;
  removeFile();
  if (file.size>2000000 || !/\.(txt|md|csv|json|log)$/i.test(file.name)) return notice('Choose a TXT, Markdown, JSON, CSV or log file up to 2 MB.');
  try {
    const text=await file.text();
    if (!text.trim()) throw Error();
    attachment={text,name:file.name};
    $('#attachment').hidden=false;
    $('#attachment span').textContent=file.name;
    notice('Ask about this file to find matching passages locally. Only the excerpts appear in chat.');
    prompt.focus();
  } catch {notice('I couldn’t read this file. Try a plain text file.');}
};
$('#home').onclick=$('#new').onclick=()=>showChat(null);
document.querySelectorAll('[data-panel]').forEach(b=>b.onclick=()=>openPanel(b.dataset.panel));
document.querySelectorAll('[data-query]').forEach(b=>b.onclick=()=>{voice.stop();send(b.dataset.query);});
$('#close').onclick=()=>panel.close();
panel.onclick=e=>{if(e.target===panel) {
  const r=panel.getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) panel.close();
}};
document.addEventListener('keydown',e=>{
  if (e.key==='Escape'&&!panel.open) cancel();
});
function addTask(text) {
  const task=text.trim().slice(0,500);
  if (task&&!state.tasks.some(t=>t.text===task&&!t.done)) state.tasks.push({id:crypto.randomUUID(),text:task,done:false});
}
let audio;
function chime() {
  if (!audio) return;
  const note=audio.createOscillator(), gain=audio.createGain();
  const start=audio.currentTime;
  note.frequency.setValueAtTime(660,start);
  note.frequency.setValueAtTime(880,start+.2);
  gain.gain.setValueAtTime(.09,start);
  gain.gain.exponentialRampToValueAtTime(.001,start+1.1);
  note.connect(gain).connect(audio.destination);
  note.start();
  note.stop(start+1.1);
}
function renderTimer() {
  const timer=state.timer;
  $('#timer').hidden=!timer;
  if(!timer) return;
  const remaining=timer.paused??Math.max(0,timer.end-Date.now());
  const seconds=Math.ceil(remaining/1000);
  $('#timer-name').textContent=seconds?timer.label:timer.label+' · Time’s up';
  $('#timer time').textContent=Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0');
  $('#pause').hidden=!seconds;
  $('#pause').innerHTML=icon(timer.paused?'play':'pause');
  $('#pause').setAttribute('aria-label',timer.paused?'Resume timer':'Pause timer');
  if(!seconds && !timer.rang){
    timer.rang=true;
    save();
    chime();
    notice(timer.label+' finished.');
  }
}
const timerTools={
  add:addTask,
  start(seconds,label){
    try {audio??=new AudioContext();audio.resume().catch(()=>{});} catch { /* visual countdown still works */ }
    state.timer={label,end:Date.now()+seconds*1000,length:seconds};
    renderTimer();
    save();
  },
  control(action){
    const current=state.timer;
    if(!current)return 'You have no active timer.';
    let answer='Timer stopped.';
    if(action==='pause' && !current.paused && !current.rang){
      current.paused=Math.max(1,current.end-Date.now());
      answer='Timer paused.';
    }else if(action==='resume' && current.paused){
      current.end=Date.now()+current.paused;
      delete current.paused;
      answer='Timer resumed.';
    }else if(action==='restart'){
      timerTools.start(current.length,current.label);
      answer='Timer restarted.';
    }else if(['stop','cancel'].includes(action)) state.timer=null;
    else return 'The timer is already '+(current.rang?'finished.':current.paused?'paused.':'running.');
    save();
    renderTimer();
    return answer;
  }
};
$('#pause').onclick=()=>timerTools.control(state.timer.paused?'resume':'pause');
$('#end').onclick=()=>timerTools.control('stop');
function tick() {
  renderTimer();
  const time=new Date();
  $('#clock').textContent=time.toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'})+' · '+time.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'});
}
tick();
setInterval(tick,1000);

function form(placeholder, label, onSave, value='',max=500) {
  const f=element('form',null,'split');
  const input=element('input');
  input.placeholder=placeholder;
  input.setAttribute('aria-label',placeholder);
  input.value=value;
  input.maxLength=max;
  input.required=label!=='Save name';
  const submit=button(label);
  submit.type='submit';
  f.append(input,submit);
  f.onsubmit=e=>{
    e.preventDefault();
    if (input.required&&!input.value.trim()) return;
    onSave(input.value.trim());
    save();
  };
  content.append(f);
}
function row(item,collection,control) {
  const line=element('div',null,'row');
  const label=collection==='chats'?'conversation':collection==='tasks'?'task':'memory';
  if (collection==='tasks') {
    const check=element('input');
    check.type='checkbox';
    check.id='item-'+item.id;
    check.checked=item.done;
    control.htmlFor=check.id;
    check.onchange=()=>{item.done=check.checked;save();};
    line.append(check);
  }
  const remove=mini('Delete '+label,'trash',()=>{
    if ((!item.done||collection!=='tasks') && !confirm('Delete this '+label+' from this browser?')) return;
    state[collection]=state[collection].filter(i=>i.id!==item.id);
    if (collection==='chats' && conversation?.id===item.id) showChat(null);
    save();openPanel(panel.dataset.page);
  });
  line.append(control,remove);
  content.append(line);
}
function space() {
  content.append(element('h3','Tasks'));
  form('Add a task','Add',text=>{addTask(text);openPanel('space');});
  for(const item of state.tasks) row(item,'tasks',element('label',item.text));
  content.append(element('h3','NOVA’s memory'));
  form('Something to remember','Save',text=>{
    state.notes.unshift({id:crypto.randomUUID(),text});openPanel('space');
  });
  for(const note of state.notes) row(note,'notes',element('span',note.text));
  content.append(element('h3','Learning'),element('p','Continue your assessment or open your Studio notebook.'));
  const group=element('div',null,'split');
  for (const id of ['assessment','studio','notes','growth']) group.append(link(id,'guide'));
  content.append(group);
}
function history() {
  const group=element('div',null,'split');
  group.append(button('New chat',()=>{panel.close();showChat(null);prompt.focus();},'guide','new'));
  content.append(group);
  if (!state.chats.length) content.append(element('p','Start a conversation and it will appear here.'));
  for (const session of state.chats) row(session,'chats',button(session.title,()=>{panel.close();showChat(session);},''));
}
function select(label,options,prop) {
  const field=element('label',label,'field');
  const select=element('select');
  for (const [value,title] of options) select.add(new Option(title,value));
  select.value=state[prop];
  select.onchange=()=>{state[prop]=select.value;save();};
  field.append(select);content.append(field);
}
async function startDevice() {
  if (loadingModel) return modelStart;
  loadingModel=true;
  downloadProgress='Preparing device AI…';
  if (panel.open && panel.dataset.page==='settings') openPanel('settings');
  updateStatus();
  let error='';
  try {
    modelStart=loadDevice(message=>{
      downloadProgress=message;
      if (panel.dataset.page==='settings' && loadingModel) $('#content p').textContent=message;
    });
    await modelStart;
    state.restoreDevice=true;
    save();
  } catch {
    if (loadingModel) error='The model could not start. Check available memory and network access, or connect Puter.';
  } finally {
    loadingModel=false;
    updateStatus();
    if (panel.open && panel.dataset.page==='settings') {
      openPanel('settings');
      if(error) $('#content p').textContent=error;
    } else if(error) notice(error);
  }
}

async function restoreEngine() {
  await detectNative();
  updateStatus();
  if (!state.restoreDevice || loadingModel || !window.caches) return;
  try {
    const weights='https://huggingface.co/onnx-community/Qwen2.5-0.5B-Instruct/resolve/main/onnx/model_quantized.onnx';
    const cached=await caches.match(weights);
    if (cached?.ok && state.restoreDevice && mode()!=='Cloud AI') await startDevice();
  } catch { /* Private browsing may disable the model cache. */ }
}

function settings() {
  content.append(element('h3','Conversation · '+mode()));
  const hint=element('p',loadingModel?downloadProgress:'The local guide handles tasks, memory, focus timers and short lessons. Enable a model for open-ended chat.');
  content.append(hint);
  const group=element('div',null,'split');
  if (loadingModel || ['Device AI','Cloud AI'].includes(mode())){
    hint.textContent=loadingModel?downloadProgress:mode()==='Cloud AI'?'Puter receives recent chat messages when answering. Your account’s usage limits and charges apply.':'Qwen runs on this device. NOVA can reuse the cached model on your next visit until you disconnect it.';
    const off=button(loadingModel?'Cancel download':'Disconnect model',()=>{
      loadingModel=false;state.restoreDevice=false;disconnect();save();openPanel('settings');
    });
    group.append(off);
  } else {
    const start=button('Enable device AI',startDevice);
    group.append(start);
    content.append(element('p','Device AI runs Qwen on your computer or phone. The first download is about 530 MB and requires enough free memory.'));
    content.append(group);
    const cloud=button('Connect cloud AI',async()=>{
      cloud.disabled=true;
      start.disabled=true;
      try {
        if (await connectCloud()) {state.restoreDevice=false;save();if(panel.open)openPanel('settings');}
        else {cloud.textContent='Sign in with Puter';hint.textContent='Select Sign in with Puter to open the account window.';}
      } catch {hint.textContent='Puter couldn’t connect. Allow pop-ups and check your connection.';}
      finally {cloud.disabled=false;start.disabled=false;}
    });
    content.append(element('p','Cloud AI uses your Puter account and may consume paid credits. Up to seven recent messages, including any excerpts in them, go to Puter for each AI reply. Connecting applies to this tab.'),cloud);
  }
  if(!group.isConnected) content.append(group);
  content.append(element('h3','Personalization'));
  form('What should NOVA call you?', 'Save name', value=>{state.name=value;panel.close();},state.name,35);
  select('Voice input language',[['en-IN','English (India)'],['hi-IN','हिन्दी'],['en-GB','English (UK)'],['en-US','English (US)']],'language');
  const voices=window.speechSynthesis?.getVoices()||[];
  select('Speaking voice',[['','Device default'],...voices.map(v=>[v.voiceURI,v.name+' · '+v.lang])],'voice');
  content.append(button('Test voice',()=>voice.speak(state.language==='hi-IN'?'नमस्ते। मैं नोवा हूँ।':'Hello. I’m NOVA. How can I help?',true),'guide','sound'));
  content.append(element('p','The microphone dictates a message. The waveform starts a spoken conversation. Your browser may use an online speech service.'));
  content.append(element('h3','On this device'),element('p','Tasks, notes and up to 24 chats are saved in this browser. Each chat keeps its last 60 messages. Manage individual items in My Space and Chat history.'));
}
function openPanel(page) {
  voice.stop();
  panel.dataset.page=page;
  $('#panel-title').textContent=titles[page];
  content.replaceChildren();
  ({space,history,settings})[page]();
  if(!panel.open) {panel.showModal();panel.scrollTop=0;}
}
voice.update();
updateStatus();
restoreEngine();
if(localOnly) notice('Browser storage is unavailable. Changes will last for this tab only.');
window.speechSynthesis?.getVoices();
