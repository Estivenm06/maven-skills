// Dump Maven's already-decoded channel WAVs from the open annotate tab (no network re-download).
// Usage (omp eval, JS):  const tab = browser.tab("maven_new"); then run this file's logic:
//   const {extract} = await import(process.env.HOME+"/.agents/skills/spanish-audio-screening-transcription/scripts/extract_audio.js");
//   await extract(tab, "/tmp/poliwag-unit-XXXX");   // writes ch0_raw.wav, ch1_raw.wav
// Then: ffmpeg -i chN_raw.wav -ac 1 -ar 16000 -c:a pcm_s16le chN.wav
// Blob URLs live in the WaveSurfer <audio> elements inside shadow roots (.pw-lane-wave div) of the srcdoc iframe.
import { mkdirSync, appendFileSync, writeFileSync } from "node:fs";

const FIND = `(()=>{const out=[];(function walk(r){for(const el of r.querySelectorAll('*')){if(el.shadowRoot){for(const a of el.shadowRoot.querySelectorAll('audio'))out.push(a.src);walk(el.shadowRoot)}if(el.tagName==='IFRAME'){try{walk(el.contentDocument)}catch(e){}}}})(document);return out})()`;

export async function extract(tab, dir, chunk = 6 * 1024 * 1024) {
  mkdirSync(dir, { recursive: true, mode: 0o700 });
  const urls = await tab.evaluate(FIND);
  if (!urls.length) throw new Error("no audio blobs found; wait for WaveSurfer to decode");
  const sizes = [];
  for (let i = 0; i < urls.length; i++) {
    const path = `${dir}/ch${i}_raw.wav`;
    writeFileSync(path, "");
    const total = await tab.evaluate(`(async()=>{const b=await (await fetch(${JSON.stringify(urls[i])})).blob();window.__blob${i}=b;return b.size})()`);
    for (let off = 0; off < total; off += chunk) {
      const b64 = await tab.evaluate(`(async()=>{const ab=await window.__blob${i}.slice(${off},${Math.min(off + chunk, total)}).arrayBuffer();const u=new Uint8Array(ab);let s='';for(let k=0;k<u.length;k+=32768)s+=String.fromCharCode.apply(null,u.subarray(k,k+32768));return btoa(s)})()`);
      appendFileSync(path, Buffer.from(b64, "base64"));
    }
    await tab.evaluate(`delete window.__blob${i}`);
    sizes.push(total);
  }
  return sizes;
}
