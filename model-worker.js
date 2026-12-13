import {env, pipeline, TextStreamer} from 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1/dist/transformers.min.js';

env.allowLocalModels = false;
env.backends.onnx.wasm.numThreads = 1;
let chat;
self.onmessage = async ({data}) => {
  try {
    if (data.load) {
      chat = await pipeline('text-generation', 'onnx-community/Qwen2.5-0.5B-Instruct', {
        device:'wasm', dtype:'q8',
        progress_callback(event) {
          if (event.status === 'progress' && event.file.endsWith('.onnx') && event.total) {
            postMessage({progress:'Downloading device AI · ' + Math.floor(event.progress) + '%'});
          }
          if (event.status === 'done' && event.file.endsWith('.onnx')) {
            postMessage({progress:'Starting the model on this device…'});
          }
        }
      });
      postMessage({ready:true});
      return;
    }
    const streamer = new TextStreamer(chat.tokenizer, {
      skip_prompt:true,
      skip_special_tokens:true,
      callback_function(text) { postMessage({chunk:text}); }
    });
    const result = await chat(data.messages, {
      streamer,
      max_new_tokens:180, do_sample:false, repetition_penalty:1.12
    });
    const answer = result[0].generated_text.at(-1).content.trim();
    if (!answer) throw new Error('Empty response');
    postMessage({text:answer});
  } catch { postMessage({error:true}); }
};
