// Every suggested action is an identifier selected by the guide, never by a model.
const lessons = [
  {
    subject:'memory', pattern:/\b(spaced repetition|memory|remember more|active recall)\b/,
    idea:'Closing the book and recalling one idea strengthens your ability to retrieve it later. That’s called active recall. Try explaining something from yesterday without looking at your notes, then check which detail you missed.',
    example:'Say you’re learning a new word. Cover the definition, use the word in a sentence, then look back. Tomorrow, try again before opening your notes.'
  },
  {
    subject:'probability', pattern:/\b(probability|chance|coin toss)\b/,
    idea:'After five heads in a row, a fair coin still has a 50% chance of landing heads on the next flip. The coin has no memory. Thinking a tail is “due” is called the gambler’s fallacy.',
    example:'Picture a bag with one red ball and three blue balls. If you put the ball back after every draw, there’s always a one-in-four chance of red. Leave it out and the next draw changes.'
  },
  {
    subject:'storytelling', pattern:/\b(creativity|writing|storytelling|tell a story)\b/,
    idea:'A tiny change in what someone wants can change an entire story. “She watched the train leave” could be a loss or a relief. Add one detail that lets a reader feel which one it is.',
    example:'“As the train pulled away, she finally let go of the letter.” Try swapping the letter for a ticket. What changes?'
  },
  {
    subject:'the sky', pattern:/\b(sky|sunsets?|rayleigh scattering)\b/,
    idea:'Air scatters short wavelengths of sunlight more than long ones. Blue light scatters toward you from all across the sky. At sunset, sunlight travels through more air, so much of that blue scatters away before the direct light reaches you.',
    example:'Imagine watching a beam cross a dusty room. You can see it from the side because particles redirect light toward you. Air molecules do that too, with a strong preference for shorter wavelengths.'
  },
  {
    subject:'artificial intelligence', pattern:/\b(ai|artificial intelligence|machine learning|neural networks?)\b/i,
    idea:'Machine learning means finding patterns in examples and using those patterns on new cases. A spam filter learns from messages people marked as spam. The real test is whether it can classify a message it has never seen.',
    example:'Imagine training a photo classifier on dogs outdoors and cats indoors. It might learn to recognize grass instead of dogs. Testing a cat outdoors helps expose the mistake.'
  },
  {
    subject:'focus', pattern:/\b(focus|procrastinat\w*|concentration|distract\w*)\b/,
    idea:'Give your attention one visible finish line. “Work on my project” has no obvious end. “Write the opening paragraph” does. Pick a small finish line and put your phone out of reach for ten minutes.',
    example:'Before opening a textbook, write one question you want to answer. Close the book when you can answer it in your own words.'
  },
  {
    subject:'binary', pattern:/\bbinary\b/,
    idea:'Binary uses two digits, 0 and 1. Starting from the right, each place is worth twice as much as the last. In 1010, the two ones are worth 8 and 2, which gives 10.',
    example:'Take 1101. Its digits stand for 8 + 4 + 0 + 1. So 1101 in binary is 13 in decimal.'
  },
  {
    subject:'Python', pattern:/\bpython\b/i,
    idea:'In Python a variable gives a value a name. Try writing price = 80, then quantity = 3, then print(price * quantity). What do you expect to see before you run it?',
    example:'The first example prints 240. Change quantity to 5 and run it again. Now the result is 400, even though the print line stayed the same.'
  },
  {
    subject:'photosynthesis', pattern:/\bphotosynthesis\b/,
    idea:'Plants use light energy to turn water and carbon dioxide into sugars. That stored chemical energy helps them grow. The oxygen released during photosynthesis comes from splitting water.',
    example:'Think of a growing tree. Much of the carbon in its wood came from the air, taken in as carbon dioxide through tiny openings in its leaves.'
  }
];

const routes = [
  [/learning studio|open studio|novalearn/, 'studio'], [/assessment|skill test/, 'assessment'],
  [/human dna|cognition/, 'cognition'], [/career|evolution/, 'coach'],
  [/horizon|opportunit/, 'horizon'], [/ascension|quests/, 'quests'],
  [/arena|practice/, 'practice'], [/learning path/, 'pathways'], [/cortex|notebook/, 'notes'],
  [/status window|growth/, 'growth'], [/preferences|settings/, 'settings'],
  [/history|chats/, 'history'], [/my space|tasks|to.do/, 'space']
];

function response(text, actions = [], context = null) {
  return {text,actions,context};
}

function duration(text) {
  const parts = [...text.matchAll(/(\d+(?:\.\d+)?)\s*(hours?|hrs?|h|minutes?|mins?|m|seconds?|secs?|s)\b/g)];
  return Math.round(parts.reduce((seconds,[,amount,unit]) => {
    const scale = {h:3600, m:60, s:1}[unit[0]];
    return seconds + Number(amount) * scale;
  },0));
}

function plan(tasks) {
  if (!tasks.length) return response('What needs to happen today? Give me a few things, separated by commas. I’ll turn them into a simple plan.',[],{waiting:'plan'});
  const blocks = tasks.slice(0,5).map((task,i) => (i+1)+'. '+task);
  return response('I’d start with “'+tasks[0]+'” while your attention is fresh. Give it 25 minutes, then take a five-minute break.\n\n'+blocks.join('\n')+'\n\nAfter each block, check off what you finished and adjust the next one.', ['start25','space']);
}

function describeTime(seconds) {
  const minutes = Math.floor(seconds / 60);
  const remainder = seconds % 60;
  return [minutes && minutes+' minute'+(minutes===1?'':'s'), remainder && remainder+' second'+(remainder===1?'':'s')].filter(Boolean).join(' and ');
}

function calculation(q) {
  const raw = q.replace(/^(what(?:'s| is)|calculate|solve)\s+/,'').replace(/[?=]$/,'').trim();
  const match = raw.match(/^(-?\d+(?:\.\d+)?)\s*(\+|-|x|×|\*|÷|\/|% of|plus|minus|times|divided by)\s*(-?\d+(?:\.\d+)?)$/);
  if (!match) return null;
  const a = Number(match[1]), b = Number(match[3]);
  const op = match[2];
  let value;
  if (['+','plus'].includes(op)) value = a+b;
  else if (['-','minus'].includes(op)) value = a-b;
  else if (['/','÷','divided by'].includes(op)) value = a/b;
  else if (op==='% of') value=a*b/100;
  else value=a*b;
  return Number.isFinite(value) ? raw+' = '+Number(value.toPrecision(12)) : 'That calculation has no finite result.';
}

export function fileAnswer(file, question) {
  const sentences = file.text.split(/(?:\n+|(?<=[.!?])\s+)/).map(x=>x.trim()).filter(Boolean);
  const terms = new Set(question.toLowerCase().split(/\W+/).filter(word=>word.length>3 && !['this','from','does','what','about','file','document','summarize','summarise'].includes(word)));
  const scored = sentences.map((sentence, i) => {
    const words = new Set(sentence.toLowerCase().split(/\W+/));
    return {sentence,i,score:[...terms].filter(word=>words.has(word)).length};
  });
  const matches = scored.filter(s=>s.score).sort((a,b)=>b.score-a.score).slice(0,3);
  const lines = (matches.length ? matches : scored.slice(0,3)).sort((a,b)=>a.i-b.i);
  return response('I read '+file.name+' ('+file.text.trim().split(/\s+/).length+' words). '+(matches.length ? 'These passages look relevant.' : 'Here’s the opening extract.')+'\n\n'+lines.map(x=>x.sentence.slice(0,420)).join('\n\n'));
}

// Direct recall should quote the conversation instead of sampling a fresh model reply.
function recall(q, messages) {
  const request = q.replace(/^(?:can you |could you |please )/, '');
  const ownWords = /^(?:what did i (?:just )?(?:ask|say|tell you)|repeat my (?:last |previous )?(?:message|question))/.test(request);
  const repeat = /^(?:repeat (?:that|your (?:last |previous )?(?:answer|message|suggestion|reply))|say that again|what did you (?:just )?(?:say|suggest|recommend|call|answer)|what (?:was|is) your (?:last|previous) (?:answer|suggestion|response|reply))/.test(request);
  const reference = request.match(/^what (?:was|is) (?:that |the )?(.{1,65}?) (?:that )?you (?:just )?(?:suggested|recommended|mentioned|gave me|called it)\b/);
  if (!ownWords && !repeat && !reference) return null;
  const role = ownWords ? 'user' : 'assistant';
  const previous = messages.findLast(item=>item.role===role);
  if (!previous) return response('This is the beginning of our conversation. You can reopen an earlier one in chat history.', ['history']);
  if (reference) {
    const terms = reference[1].split(/\s+/).filter(term=>term.length>2);
    for (let i=messages.length-1; i>0; i--) {
      if (messages[i].role !== 'assistant') continue;
      const exchange=(messages[i-1].text+' '+messages[i].text).toLowerCase();
      if (terms.some(term=>exchange.includes(term))) return response(messages[i].text);
    }
  }
  return response(previous.text);
}

export function guide(input, state, context, tools, hasModel, previous=[]) {
  const raw=input.replace(/^(?:hey\s+|ok\s+)?nova\b[,\s]*/i,'').trim();
  const q=raw.toLowerCase().replace(/[.!?]+$/,'').trim();
  const name=state.name ? ', '+state.name : '';
  const tasks=state.tasks.filter(task=>!task.done).map(task=>task.text);
  const recalled=recall(q,previous);
  if (recalled) return recalled;
  const arithmetic=calculation(q);
  if (arithmetic) return response(arithmetic);
  if (/^(?:stop|cancel|pause|resume|restart)\s+(?:my |the )?(?:focus )?timer$/.test(q)) {
    return response(tools.control(q.split(' ')[0]));
  }
  const seconds=duration(q);
  if ((seconds && (/\b(timer|focus|countdown|remind me in)\b/.test(q) || context?.waiting==='timer')) ||
      (/^\d+$/.test(q) && context?.waiting==='timer')) {
    const total=seconds||Number(q)*60;
    if (total<1||total>86400) return response('Choose a time between one second and 24 hours.',[],{waiting:'timer'});
    const label = raw.split(/\s+to\s+/i).slice(1).join(' to ') || 'Focus';
    if (state.timer && !state.timer.rang) return response('You already have a timer running. Stop it before starting a new one.', ['stopTimer']);
    tools.start(total,label);
    return response('I’ve set '+describeTime(total)+(label==='Focus'?'. One thing at a time.':' for '+label+'.')+' Keep this tab open for the chime.', ['space']);
  }
  if (/^(?:(?:start|set|open) (?:a |my )?)?(?:focus(?: session)?|(?:focus )?timer|countdown)$/.test(q)) {
    return response('How long would you like to focus? Pick a length or tell me your own.', ['start10','start25','start50'],{waiting:'timer'});
  }
  const call=raw.match(/^(?:please )?(?:call me|my name is|mera naam)\s+(.{1,38})$/i);
  if (call) {
    state.name=call[1].replace(/\s+hai$|[.!?]+$/gi,'').trim();
    return response('Good to meet you, '+state.name+'. I’ll use that name here. What would you like to work on?', ['plan','learn']);
  }
  if (/what(?:'s| is) my name|who am i|remember my name/.test(q)) {
    return response(state.name?'You asked me to call you '+state.name+'.':'What should I call you? Try “Call me Ayush”.');
  }
  const memory=raw.match(/^(?:please )?(?:remember(?: that)?|save (?:a |this )?note|note down|make a note)[: ,]+(.+)$/is);
  if (memory) {
    state.notes.unshift({text:memory[1].trim(),id:crypto.randomUUID()});
    return response('I’ve saved that in My Space. Ask me “What do you remember?” whenever you need it.', ['space']);
  }
  if (/what do you (?:remember|know about me)|show (?:my )?(?:notes|memories)|^recall\b/.test(q)) {
    const term=q.startsWith('recall') ? q.replace(/^recall[: ]*/,'') : '';
    const notes=state.notes.filter(n=>n.text.toLowerCase().includes(term));
    return response(notes.length?'Here’s what I have saved.\n\n'+notes.slice(0,6).map(n=>'• '+n.text).join('\n'): 'I don’t have a matching note yet. Say “Remember that…” to save one on this device.', ['space']);
  }
  if (/^(what|when|which|who|where|how|do you remember)\b/.test(q) && state.notes.length) {
    const keywords = q.split(/[^a-z0-9]+/).filter(word=>word.length>2 && !['what','when','which','who','where','how','you','the','are','was','remember','have','did','does','that'].includes(word));
    const related=state.notes.filter(note=>keywords.some(word=>note.text.toLowerCase().split(/[^a-z0-9]+/).includes(word)));
    if (related.length && /\b(my|remember|i)\b/.test(q)) {
      return response('You told me “'+related[0].text+'”.',['space']);
    }
  }
  const add=raw.match(/^(?:please )?(?:add (?:a )?(?:task|to.do)|remind me to|i need to|new task)[: ,]+(.+)$/is) || raw.match(/^add (.+) to my (?:list|tasks|to.do list)$/i);
  if (add) {
    tools.add(add[1]);
    return response('“'+add[1]+'” is on your task list. Want to make a start?', ['start25','space']);
  }
  if (/^(?:mark |complete |finish |i finished )/.test(q)) {
    const term=q.replace(/^(?:mark |complete |finish |i finished )/,'').replace(/ (?:as )?(?:complete|done)$/,'');
    const task=state.tasks.find(t=>t.text.toLowerCase()===term);
    if (task) {task.done=true;return response('Checked off “'+task.text+'”. Nice work'+name+'.',['space']);}
  }
  if (/^(?:what(?:'s| is) (?:the )?(?:current )?(?:time|date)(?: now| today)?|(?:time|date)(?: please)?|what day is it(?: today)?)$/.test(q)) {
    return response(new Date().toLocaleString(undefined,{dateStyle:'full',timeStyle:'short'})+'.');
  }
  if (/^(?:please )?(?:open|show|go to|launch|take me to) /.test(q)) {
    const found=routes.find(([pattern])=>pattern.test(q));
    if (found) return response('Here you go'+name+'.',[found[1]]);
  }
  if (/^(?:please )?(?:plan my day|help me plan(?: my day)?|(?:give me )?(?:my |a )?(?:morning |daily )?briefing|what(?:'s| is) on my (?:list|agenda)|show my tasks)/.test(q)) {
    return plan(tasks);
  }
  if (/^(?:what can you do|help|how do you work|commands|your features)$/.test(q)) {
    return response('Try “Add task review my notes”, “Set a 15 minute timer” or “Remember that I’m learning Spanish”. I can also build a plan, teach a quick lesson and read a text file. For open-ended conversation, choose an AI model in Settings.', ['settings','studio','space']);
  }
  if (!q||/^(?:hi|hello|hey|hey there|hiya|good morning|good afternoon|good evening|hi there|hello there|hey nova|hi nova|good night)$/.test(q)) {
    return response('Hello'+name+'. '+(tasks.length?'You have '+tasks.length+' open task'+(tasks.length===1?'':'s')+'. Shall we pick one, or talk about something else?':'I’m here. What’s on your mind?'), ['plan','learn']);
  }
  if (/^(?:namaste|namaskar|kaise ho|hello kaise ho|नमस्ते|कैसे हो)/.test(q)) {
    return response('नमस्ते'+name+'! आज क्या करना चाहेंगे? हम साथ में कुछ नया सीख सकते हैं या आपके दिन की योजना बना सकते हैं।',['plan','learn']);
  }
  if (/^(?:who are you|what are you|are you (?:real|human)|what(?:'s| is) your name|tell me about yourself)/.test(q)) {
    return response('I’m NOVA, HUMANOVA’s AI assistant. I can help you think something through, organize your day, or practice a new skill. I’ll be honest when I’m unsure.', ['learn','space','settings']);
  }
  if (/^(?:how are you|how are you doing|how(?:'s| is) it going)$/.test(q)) return response('I’m here and ready to help. How’s your day going'+name+'?');
  if (/^(?:thank you|thanks|thanks a lot|thank you nova|great|nice|cool|awesome)$/.test(q)) return response('Anytime'+name+'.');
  if (/^(?:teach me something(?: new)?|surprise me|another lesson|give me another|one more|something else)$/.test(q)) {
    const index=context?.lesson===undefined ? Math.floor(Math.random()*5) : (context.lesson+1)%lessons.length;
    return response(lessons[index].idea,['example','lesson','studio'],{lesson:index});
  }
  if (/^(?:example|give me an example|explain (?:it )?again|tell me more|go on|simpler|why)$/.test(q) && context?.lesson!==undefined) {
    return response(lessons[context.lesson].example,['lesson','studio'],context);
  }
  if (/^(?:brainstorm(?: ideas)?|give me ideas|help me brainstorm)$/.test(q)) {
    return response('What are we dreaming up? Give me a topic, a problem, or even a rough idea.',['project','writing'],{waiting:'ideas'});
  }
  if (context?.waiting && /^(never mind|cancel|stop|skip|nothing|forget it|no thanks|not now)$/.test(q)) {
    return response('Of course. We can leave that for later.');
  }
  if (context?.waiting==='plan') {
    const entries=raw.split(/[,;\n]+|\s+and\s+/i).map(t=>t.trim()).filter(Boolean).slice(0,12);
    entries.forEach(tools.add);
    return plan(entries);
  }
  if (hasModel) return null;
  if (/stressed|overwhelmed|exhausted|anxious|i feel sad|i'm sad|i am sad|lonely|tired|bad day/.test(q)) {
    return response('That sounds like a lot to carry'+name+'. We can slow down. Would you rather talk through what’s weighing on you, or pick one small thing that would make the next ten minutes easier?', ['start10','plan','settings']);
  }
  if (context?.waiting==='ideas' || /^brainstorm |ideas for /.test(q)) {
    const topic=raw.replace(/^(?:brainstorm (?:ideas )?(?:for )?|ideas for )/i,'').slice(0,120);
    return response('Let’s try three angles on '+topic+'.\n\n1. Build a tiny demo that solves one frustration. Watch someone use it without instructions.\n2. Tell the story from a beginner’s point of view. Where do they get stuck?\n3. Imagine you have one afternoon and no budget. What could you test with a sketch or a phone?\n\nWhich one would you try first?', ['space','pathways','settings']);
  }
  if (/^(?:tell me a joke|make me laugh|a joke)/.test(q)) return response('I asked my calendar for a day off. It said its days were numbered.');
  if (/^(?:teach|what|how|explain|why|help|tell|learn|lets|i want|define)|^[\w ]{1,25}$/.test(q)) {
    const index=lessons.findIndex(item=>item.pattern.test(q));
    if (index!==-1) return response(lessons[index].idea,['example','lesson','studio'],{lesson:index});
  }
  const topic=raw.replace(/^(?:what(?:'s| is| are)|who (?:is|was)|explain|define|teach me|tell me about)\s+(?:an? |the )?/i,'').replace(/[?!]+$/,'').trim();
  if (topic && topic.length<=90 && topic!==raw) {
    return response('I can look up “'+topic+'” on Wikipedia. For a conversation with follow-up questions, enable AI and tap “Try again”.', ['lookup','settings','retry'],{topic});
  }
  return response('That’s outside my built-in guide. Choose device AI or connect cloud AI for an open-ended answer, then tap “Try again”. I can also help you plan, practice, or take notes right away.', ['settings','retry','studio']);
}
