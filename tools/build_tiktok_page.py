#!/usr/bin/env python3
"""Build the phone page that lists the TikTok queue: each clip with a player, a Download button and a
one-tap "Copy caption" button. Reads <dir>/clips.json: [{"file","caption","streamer","score","added","post_at"}]
(newest first) and writes <dir>/index.html.

2026-12-03: also lists photo carousels from <dir>/../c/carousels.json ([{"slug","title","caption","n","added"}]),
slides at ../c/<slug>/tt_01.jpg ... (9:16, for TikTok photo mode). Master copy lives in the clipper project
at carousel/build_tiktok_page.py and is copied into the Pages repo on every carousel publish."""
import html
import json
import sys
from pathlib import Path

d = Path(sys.argv[1])
clips = json.loads((d / "clips.json").read_text()) if (d / "clips.json").exists() else []
cj = d.parent / "c" / "carousels.json"
carousels = json.loads(cj.read_text()) if cj.exists() else []

cards = []
for i, c in enumerate(clips):
    cap = html.escape(c["caption"])
    cards.append(f"""
<div class="card">
  <div class="meta"><b>{html.escape(c.get('streamer', ''))}</b> · score {c.get('score', '?')}/10 · added {html.escape(c.get('added', ''))}
  {f"· <span class='when'>post at {html.escape(c['post_at'])}</span>" if c.get('post_at') else ''}</div>
  <video src="{html.escape(c['file'])}" controls playsinline preload="metadata"></video>
  <div class="row">
    <a class="btn dl sv" href="{html.escape(c['file'])}" download data-files="{html.escape(c['file'])}" data-pre="view">⬇️ Save to Photos</a>
    <button class="btn cp" onclick="cp('c{i}', this)">📋 Copy caption</button>
  </div>
  <textarea id="c{i}" readonly>{cap}</textarea>
</div>""")

ccards = []
for j, c in enumerate(carousels):
    slug = html.escape(c["slug"])
    slides = "".join(
        f'<div class="sl"><img src="../c/{slug}/tt_{k:02d}.jpg" loading="lazy" alt="slide {k}">'
        f'<a class="mini sv" href="../c/{slug}/tt_{k:02d}.jpg" download="{slug}_{k:02d}.jpg" data-files="../c/{slug}/tt_{k:02d}.jpg">⬇️ {k}</a></div>'
        for k in range(1, int(c.get("n", 0)) + 1))
    allf = ",".join(f"../c/{slug}/tt_{k:02d}.jpg" for k in range(1, int(c.get("n", 0)) + 1))
    ccards.append(f"""
<div class="card">
  <div class="meta"><b>{html.escape(c.get('title', c['slug']))}</b> · {int(c.get('n', 0))} slides · added {html.escape(c.get('added', ''))}</div>
  <div class="strip">{slides}</div>
  <div class="row"><a class="btn dl sv" href="../c/{slug}/tt_01.jpg" data-pre="load" data-files="{allf}">⬇️ Save all {int(c.get('n', 0))} slides to Photos</a>
  <button class="btn cp" onclick="cp('k{j}', this)">📋 Copy caption</button></div>
  <p class="hint">Tap Save all → <b>Save {int(c.get('n', 0))} Images</b>. Then in TikTok: ＋ → Photo mode → pick them in order
  → add a trending sound → paste the caption.</p>
  <textarea id="k{j}" readonly>{html.escape(c.get('caption', ''))}</textarea>
</div>""")

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>ThViceCity · TikTok queue</title>
<style>
body{{margin:0;background:#120a24;color:#f3eaff;font:16px -apple-system,system-ui,sans-serif}}
h1{{font-size:20px;margin:16px}} h2{{font-size:18px;margin:20px 16px 4px}}
p.note{{margin:0 16px 12px;color:#bfb3d9;font-size:14px}} p.hint{{color:#bfb3d9;font-size:13px;margin:8px 2px}}
.card{{background:#1e1236;margin:12px;border-radius:16px;padding:12px;box-shadow:0 2px 10px #0006}}
.meta{{font-size:14px;color:#d6c8f5;margin-bottom:8px}} .when{{color:#ff8fd0}}
video{{width:100%;max-height:70vh;border-radius:12px;background:#000}}
.strip{{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:4px}}
.sl{{flex:0 0 46%;scroll-snap-align:start;text-align:center}}
.sl img{{width:100%;border-radius:10px;display:block}}
.mini{{display:block;margin-top:6px;padding:8px 0;border-radius:10px;background:#ff2e97;color:#fff;text-decoration:none;font-weight:600;font-size:14px}}
.row{{display:flex;gap:8px;margin:10px 0}}
.btn{{flex:1;text-align:center;padding:12px;border-radius:12px;border:0;font-size:16px;font-weight:600;text-decoration:none}}
.dl{{background:#ff2e97;color:#fff}} .sv.ready{{box-shadow:0 0 0 2px #7dffb0 inset}} .cp{{background:#2ee6ff;color:#120a24}}
textarea{{width:100%;box-sizing:border-box;min-height:84px;border-radius:10px;border:0;padding:8px;font-size:15px;background:#2a1a4a;color:#f3eaff}}
</style></head><body>
<h1>🌴 TikTok queue</h1>
<h2>🖼️ Photo carousels ({len(carousels)})</h2>
<p class="note">Newest first. Post these in TikTok Photo mode with a trending sound.</p>
{''.join(ccards) if ccards else '<p class="note">No carousels yet.</p>'}
<h2>🎬 Clips ({len(clips)})</h2>
<p class="note">Newest first. Tap Save to Photos → <b>Save Video</b>, then post it in TikTok and paste the caption. Updated automatically.</p>
{''.join(cards) if cards else '<p class="note">No clips yet — check back after the next run.</p>'}
<script>
function cp(id,b){{const t=document.getElementById(id);t.select();t.setSelectionRange(0,99999);
navigator.clipboard?navigator.clipboard.writeText(t.value).then(()=>ok(b),()=>{{document.execCommand('copy');ok(b)}}):(document.execCommand('copy'),ok(b));}}
function ok(b){{const o=b.textContent;b.textContent='✅ Copied';setTimeout(()=>b.textContent=o,1500)}}

// 2026-12-03: one-tap save to Photos. Files are fetched ahead of time so the iOS share sheet opens
// instantly (Safari blocks share() if the tap is followed by a long download). Share sheet → "Save Video"/"Save N Images".
const C={{}},P={{}};
function mime(u){{return /\.mp4$/i.test(u)?'video/mp4':'image/jpeg'}}
function grab(el){{const fs=el.dataset.files.split(',');const k=el.dataset.files;
 if(P[k])return P[k];
 P[k]=Promise.all(fs.map(u=>fetch(u).then(r=>{{if(!r.ok)throw Error(r.status);return r.blob()}})
   .then(b=>new File([b],u.split('/').pop(),{{type:mime(u)}})))).then(f=>{{C[k]=f;el.classList.add('ready');return f}})
   .catch(e=>{{delete P[k];throw e}});
 return P[k];}}
function lab(el,t){{if(!el.dataset.o)el.dataset.o=el.innerHTML;el.innerHTML=t}}
function back(el,t,ms){{lab(el,t);setTimeout(()=>{{el.innerHTML=el.dataset.o}},ms||1800)}}
async function share(el,f){{try{{await navigator.share({{files:f}});back(el,'✅ Saved')}}
 catch(e){{if(e.name==='AbortError'){{el.innerHTML=el.dataset.o||el.innerHTML;return}}
  if(e.name==='NotAllowedError'){{lab(el,'✅ Ready — tap again to save');return}}
  location.href=el.getAttribute('href')}}}}
const CAN=!!(navigator.canShare&&navigator.share);
document.querySelectorAll('.sv').forEach(el=>{{
 el.addEventListener('click',ev=>{{
  if(!CAN)return;                                   // desktop / old browsers: normal download
  ev.preventDefault();const k=el.dataset.files;
  if(C[k]){{if(navigator.canShare({{files:C[k]}}))share(el,C[k]);else location.href=el.getAttribute('href');return}}
  lab(el,'⏳ Getting it ready…');
  grab(el).then(f=>share(el,f)).catch(()=>{{back(el,'⚠️ Failed — tap to retry',2500)}});
 }});
 if(CAN&&el.dataset.pre==='load')grab(el).catch(()=>{{}});
}});
if(CAN&&'IntersectionObserver'in window){{const io=new IntersectionObserver(es=>es.forEach(e=>{{
 if(e.isIntersecting){{io.unobserve(e.target);grab(e.target).catch(()=>{{}})}}}}),{{rootMargin:'200px 0px'}});
 document.querySelectorAll('.sv[data-pre=view]').forEach(el=>io.observe(el));}}
</script></body></html>"""
(d / "index.html").write_text(page)
print(f"built {d / 'index.html'} with {len(carousels)} carousels and {len(clips)} clips")
