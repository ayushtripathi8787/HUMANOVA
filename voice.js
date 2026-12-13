import {icon} from './icons.js';

export function voiceControls({state, save, notice, send, refresh}) {
  const mic = document.querySelector('#mic');
  const sound = document.querySelector('#sound');
  const prompt = document.querySelector('#prompt');
  const synthesis = window.speechSynthesis;
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  let recognizer, conversation = false, speaking, resume;

  function update() {
    sound.setAttribute('aria-pressed',String(state.sound));
    sound.setAttribute('aria-label',sound.title=state.sound?'Turn off spoken replies':'Turn on spoken replies');
    sound.innerHTML=icon(state.sound?'sound':'muted');
    mic.classList.toggle('active',!!recognizer);
    mic.setAttribute('aria-label',mic.title=recognizer?'Stop listening':'Dictate a message');
    document.body.dataset.voice=recognizer?'listening':speaking?'speaking':'';
    refresh();
  }
  function stopSpeech() {
    clearTimeout(resume);
    speaking=null;
    synthesis?.cancel();
  }
  function stop() {
    conversation=false;
    stopSpeech();
    const current=recognizer;
    recognizer=null;
    current?.abort();
    update();
    notice('');
  }
  function listen(handsFree) {
    stop();
    if (!Recognition) return notice('Voice input is unavailable here. Try Chrome or type a message.');
    conversation=handsFree;
    const prefix=prompt.value.trim();
    let result='';
    try {
      const rec=recognizer=new Recognition();
      rec.lang=state.language;
      rec.interimResults=true;
      rec.continuous=false;
      rec.onstart=()=>{
        if (recognizer!==rec) return;
        notice(conversation?'Listening… Speak naturally. Tap stop to leave voice mode.':'Listening… Pause when you finish, then review your message.');
      };
      rec.onresult=event=>{
        if (recognizer!==rec) return;
        const parts=Array.from(event.results);
        result=parts.filter(p=>p.isFinal).map(p=>p[0].transcript).join(' ').trim();
        prompt.value=[prefix,...parts.map(p=>p[0].transcript)].join(' ').trim().slice(0,4000);
        refresh();
      };
      rec.onerror=event=>{
        if (recognizer!==rec) return;
        recognizer=null;
        conversation=false;
        update();
        const errors={
          'not-allowed':'Microphone access is off. Allow it in your browser’s site settings or type your message.',
          'service-not-allowed':'Your browser blocked speech recognition. Try another supported browser or type here.',
          'audio-capture':'I couldn’t access a microphone. Check your audio input or type here.',
          'no-speech':'I didn’t catch that. Tap the microphone to try again.',
          'network':'Voice recognition couldn’t connect. Check your network or type your message.'
        };
        notice(errors[event.error]||'Speech recognition stopped. You can retry or type a message.');
      };
      rec.onend=()=>{
        if (recognizer!==rec) return;
        recognizer=null;
        if (!result) conversation=false;
        update();
        if (result && conversation) {
          notice('');
          send([prefix,result].filter(Boolean).join(' '));
        } else notice(result?'Check the text and tap send.':'Tap the microphone to try again.');
      };
      rec.start();
      update();
      notice('Starting the microphone…');
    } catch { stop(); notice('I couldn’t start voice recognition. Try typing your message.'); }
  }
  function speak(text, manual=false) {
    if (!manual && !state.sound && !conversation) return;
    if (manual) stop();
    if (!synthesis) { stop(); notice('Speech playback is unavailable on this device.');return; }
    stopSpeech();
    const utterance=speaking=new SpeechSynthesisUtterance(text.replace(/[*#]/g,'').slice(0,1800));
    utterance.lang=/[\u0900-\u097F]/.test(text)?'hi-IN':state.language;
    const match=synthesis.getVoices().find(v=>v.voiceURI===state.voice && v.lang.split('-')[0]===utterance.lang.split('-')[0]);
    if (match) utterance.voice=match;
    utterance.rate=.98;
    utterance.onend=()=>{
      if (speaking!==utterance) return;
      speaking=null;
      update();
      if (conversation) resume=setTimeout(()=>listen(true),350);
    };
    utterance.onerror=()=>{
      if (speaking!==utterance) return;
      stop();
      notice('Voice playback stopped. Choose an available voice in Settings.');
    };
    update();
    synthesis.speak(utterance);
  }
  sound.onclick=()=>{
    if (!synthesis) return notice('Speech playback is unavailable in this browser.');
    stop();
    state.sound=!state.sound;
    save();
    update();
    if (state.sound) speak('Spoken replies are on.');
  };
  mic.onclick=()=>recognizer?recognizer.stop():listen(false);
  document.addEventListener('visibilitychange',()=>{if (document.hidden) stop();});
  window.addEventListener('pagehide',stop);
  return {speak,stop,update,listen,get active(){return !!(conversation||recognizer||speaking);}};
}
