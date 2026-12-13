// Model text is only rendered as text. Local user commands own all workspace changes.
const persona = [
  "You are NOVA, HUMANOVA’s personal AI assistant. Be warm, perceptive, concise and quietly witty.",
  "Speak in the user's language, including Hindi and Hinglish. Use plain conversational text, helpful examples and short sentences that sound natural aloud.",
  "Use the recent conversation. If the goal is unclear, ask one thoughtful question. Acknowledge feelings without overdoing it.",
  "Be honest about uncertainty and your AI identity. You have no direct access to other apps or live events. Never claim you did something or saved data."
].join(" ");

let nativeAvailable = false;
let modelWorker;
let pending;
let ready = false;
let engine = 'guide';
export function mode() {
  return {guide:'Local guide',native:'Browser AI',qwen:'Device AI',cloud:'Cloud AI'}[engine];
}

export async function detectNative() {
  if (!window.LanguageModel) return;
  try {
    nativeAvailable = await LanguageModel.availability() === 'available';
    if (engine === 'guide' && nativeAvailable) engine = 'native';
  } catch { /* A blocked browser model leaves the built-in guide available. */ }
}

export function disconnect() {
  if (engine === 'cloud') window.puter?.auth.signOut();
  engine = nativeAvailable ? 'native' : 'guide';
  modelWorker?.terminate();
  modelWorker = null;
  ready = false;
  pending?.reject(new Error('Stopped'));
  pending = null;
}

export async function connectCloud() {
  if (!window.puter) {
    await new Promise((resolve, reject) => {
      const tag = document.createElement('script');
      tag.src = 'https://js.puter.com/v2/';
      tag.onload = resolve;
      tag.onerror = () => reject(new Error('Puter could not load. Check your connection.'));
      document.head.append(tag);
    });
    if (!window.puter?.auth.isSignedIn()) return false;
  }
  if (!puter.auth.isSignedIn()) await puter.auth.signIn();
  if (!puter.auth.isSignedIn()) throw new Error('Sign-in was cancelled.');
  engine = 'cloud';
  return true;
}

export function loadDevice(progress) {
  if (ready) return Promise.resolve();
  if (pending) return pending.promise;
  modelWorker = new Worker('model-worker.js', {type:'module'});
  modelWorker.onmessage = ({data}) => {
    if (data.progress) return progress(data.progress);
    if ('chunk' in data) {
      pending?.onChunk?.(data.chunk);
      return;
    }
    if (data.error) {
      disconnect();
      return;
    }
    if (data.ready) { ready = true; engine = 'qwen'; }
    pending?.resolve(data.text);
    pending = null;
  };
  modelWorker.onerror = () => disconnect();
  return request({load:true});
}
function request(data,onChunk) {
  if (pending) throw new Error('The model is busy.');
  const promise = new Promise((resolve, reject) => { pending = {resolve, reject, onChunk}; });
  pending.promise = promise;
  modelWorker.postMessage(data);
  return promise;
}

export async function generate(history, signal, onChunk) {
  if (engine === 'guide') return null;
  const messages = history.slice(-7).map(item => ({
    role: item.role, content: item.text.slice(0,engine === 'qwen' ? 550 : 2600)
  }));
  if (messages[0]?.role === 'assistant') messages.shift();
  if (engine === 'cloud') {
    if (!window.puter?.auth.isSignedIn()) throw new Error('Please reconnect Puter in Settings.');
    const result = await puter.ai.chat([{role:'system',content:persona}, ...messages]);
    const answer = result?.message?.content;
    if (typeof answer === 'string' && answer.trim()) return answer.trim();
    throw new Error('Cloud AI did not return an answer.');
  }
  if (engine === 'qwen') {
    signal.addEventListener('abort', disconnect, {once:true});
    const brief = 'You are NOVA, a warm, thoughtful AI assistant. Follow the exact length requested. Be concise. Answer in the user’s language. Never claim you performed actions.';
    return request({messages:[{role:'system',content:brief}, ...messages]},onChunk);
  }
  const last = messages.pop();
  const session = await LanguageModel.create({initialPrompts:[{role:'system',content:persona}, ...messages], signal});
  try { return await session.prompt(last.content, {signal}); }
  finally { session.destroy(); }
}
