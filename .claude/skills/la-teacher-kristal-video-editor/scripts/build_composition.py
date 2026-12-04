#!/usr/bin/env python3
"""Genera index.html + compositions/lesson.html + compositions/subs.html (HyperFrames)
para un video de La Teacher Kristal a partir de un spec JSON.

Uso: python3 build_composition.py spec.json <carpeta_proyecto>

Spec (ver examples/*.json):
{
  "segments": [["cam1", 0.00, 0.64], ...],          # archivo en assets/ (sin .mp4), entrada, salida (s del original)
  "title": {"text": "False friends", "sub": "palabras que se parecen al español",
            "mode": "fixed" | "on-mention", "start": 34.77, "duration": 2.39},
  "cards": [{"id": "c1", "start": 0.70, "end": 4.51, "kind": "word",
             "en": "Terrific", "es": "no es terrorífico, es <span class='def'>fantástico</span>"},
            {"id": "ex1", "start": 7.12, "end": 12.45, "kind": "sentence",
             "en": "I was <span class='hl'>worried sick</span> about you.",
             "es": "Estaba <span class='hl'>extremadamente preocupada</span> por ti.", "es_start": 9.90}],
  "subs": [[0.00, 0.64, "Chicos,"], ...],             # [inicio, fin, html]; "<span class='hl'>..</span>" = rojo
  "zooms": [["fromTo", 0, 1.0, 1.02, 0.64, "none"], ["set", 0.64, 1.08], ["to", 8.55, 1.07, 0.22, "power3.out"]],
  "zoom_origin": "50% 36%",
  "sfx": [["pop", 0.70, 0.2, 0.22], ...],             # [archivo en assets/sfx sin .mp3, inicio, duración, volumen]
  "music": {"src": "assets/bgm/music-bed.m4a", "duration": 46.45, "volume": 0.6}
}
Los tiempos de cards/subs/zooms/sfx/title están en segundos del video FINAL.
"""
import json, sys, os, html as _html

spec = json.load(open(sys.argv[1]))
P = sys.argv[2]
os.makedirs(f"{P}/compositions", exist_ok=True)

t = 0.0
vids = []
for i, (f, a, b) in enumerate(spec["segments"]):
    d = round(b - a, 3)
    vids.append(f'        <video id="take{i+1}" class="clip" src="assets/{f}.mp4" data-start="{t:.3f}" '
                f'data-duration="{d:.3f}" data-media-start="{a:.2f}" data-has-audio="true" data-track-index="0" playsinline></video>')
    t += d
TOTAL = round(t, 3)

title = spec.get("title")
cards_html = []
if title and title.get("mode") == "on-mention":
    cards_html.append(f'''    <div id="ls-title" class="clip ls-ex ls-center" data-start="{title['start']:.2f}" data-duration="{title['duration']:.2f}" data-track-index="0">
      <div class="ls-en hl">{_html.escape(title['text']).upper()}</div>
      <div class="ls-es">{title.get('sub','')}</div>
    </div>''')
for c in spec.get("cards", []):
    dur = c["end"] - c["start"]
    if c.get("kind", "word") == "word":
        cards_html.append(f'''    <div id="ls-{c['id']}" class="clip ls-ex" data-start="{c['start']:.2f}" data-duration="{dur:.2f}" data-track-index="0">
      <div class="ls-en hl">{c['en']}</div>
      <div class="ls-es">{c['es']}</div>
    </div>''')
    else:
        es = ""
        if c.get("es"):
            es_start = c.get("es_start", c["start"])
            es = (f'\n      <div id="ls-{c["id"]}-es" class="clip ls-es" data-start="{es_start:.2f}" '
                  f'data-duration="{c["end"]-es_start:.2f}" data-track-index="1">{c["es"]}</div>')
        cards_html.append(f'''    <div id="ls-{c['id']}" class="clip ls-ex" data-start="{c['start']:.2f}" data-duration="{dur:.2f}" data-track-index="0">
      <div class="ls-sentence">{c['en']}</div>{es}
    </div>''')

header = ""
if title and title.get("mode", "fixed") == "fixed":
    header = f'''    <div id="ls-header">
      <div id="ls-phrase">{_html.escape(title['text'])}</div>
      <div id="ls-meaning">{title.get('sub','')}</div>
    </div>
'''

subs_html = "\n".join(
    f'    <div id="sb{i+1}" class="clip sb" data-start="{s:.3f}" data-duration="{e-s:.3f}" data-track-index="0"><span class="box">{h}</span></div>'
    for i, (s, e, h) in enumerate(spec.get("subs", [])))

js = []
for z in spec.get("zooms", []):
    if z[0] == "fromTo":
        js.append(f'tl.fromTo("#cam", {{ scale: {z[2]}, ...O }}, {{ scale: {z[3]}, duration: {z[4]}, ease: "{z[5]}" }}, {z[1]});')
    elif z[0] == "set":
        js.append(f'tl.set("#cam", {{ scale: {z[2]} }}, {z[1]});')
    else:
        js.append(f'tl.to("#cam", {{ scale: {z[2]}, duration: {z[3]}, ease: "{z[4]}" }}, {z[1]});')

sfx = [f'      <audio id="sfx{i+1}" class="clip" src="assets/sfx/{n}.mp3" data-start="{s:.2f}" data-duration="{d}" '
       f'data-volume="{v}" data-fade-out="0.06" data-track-index="3"></audio>' for i, (n, s, d, v) in enumerate(spec.get("sfx", []))]
m = spec.get("music")
music = (f'      <audio id="music" class="clip" src="{m["src"]}" data-start="0" data-duration="{m["duration"]}" '
         f'data-volume="{m["volume"]}" data-track-index="4"></audio>') if m else ""

index = f'''<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      /* La Teacher Kristal — identidad visual fija */
      :root {{ --ltk-black: #000000; --ltk-red: #ff0000; --ltk-green: #00e000; --ltk-outline: #ffffff; --ltk-font: "Montserrat", sans-serif; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: var(--ltk-black); }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      #bg {{ position: absolute; inset: 0; background: var(--ltk-black); }}
      #cam {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 2; }}
      #cam video {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      #lesson, #subs {{ z-index: 5; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <div id="bg"></div>
      <div id="cam" data-layout-allow-overflow>
{chr(10).join(vids)}
      </div>
      <div id="lesson" data-composition-id="lesson" data-composition-src="compositions/lesson.html" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <div id="subs" data-composition-id="subs" data-composition-src="compositions/subs.html" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920"></div>
{music}
{chr(10).join(sfx)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      const O = {{ transformOrigin: "{spec.get('zoom_origin', '50% 36%')}" }};
      {(chr(10) + '      ').join(js)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''

lesson = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: var(--ltk-font, "Montserrat", sans-serif); }}
    #ls-header {{ position: absolute; left: 50%; top: 250px; transform: translateX(-50%); background: #000000; border-radius: 18px;
      padding: 18px 40px 22px; display: flex; flex-direction: column; align-items: center; white-space: nowrap; }}
    #ls-phrase {{ color: #ff0000; font-weight: 800; font-size: 96px; line-height: 1; letter-spacing: -2px; text-transform: uppercase; }}
    #ls-meaning {{ margin-top: 10px; text-align: center; font-weight: 800; font-size: 34px; line-height: 1.15; color: #000000; -webkit-text-stroke: 5.5px #ffffff; paint-order: stroke fill; }}
    .ls-ex {{ position: absolute; left: 80px; top: 1250px; width: 840px; background: #000000; border-radius: 18px; padding: 26px 36px 30px; }}
    .ls-center {{ text-align: center; }}
    .ls-en {{ font-weight: 800; font-size: 84px; line-height: 1; letter-spacing: -1px; }}
    .ls-sentence {{ font-weight: 800; font-size: 56px; line-height: 1.14; color: #000000; -webkit-text-stroke: 6px #ffffff; paint-order: stroke fill; }}
    .ls-es {{ margin-top: 16px; font-weight: 800; font-size: 44px; line-height: 1.15; color: #000000; -webkit-text-stroke: 5.5px #ffffff; paint-order: stroke fill; }}
    .hl {{ color: #ff0000; -webkit-text-stroke: 0; }}
    .def {{ color: #00e000; -webkit-text-stroke: 0; white-space: nowrap; }}
  </style>
  <div id="root" data-composition-id="lesson" data-width="1080" data-height="1920">
{header}{chr(10).join(cards_html)}
  </div>
  <script>
    window.__timelines["lesson"] = gsap.timeline({{ paused: true }});
  </script>
</template>
'''

subs = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: var(--ltk-font, "Montserrat", sans-serif); }}
    .sb {{ position: absolute; left: 80px; top: 1285px; width: 840px; text-align: center; }}
    .sb span.box {{ display: inline-block; background: #000000; border-radius: 14px; padding: 16px 30px 20px; font-weight: 800; font-size: 62px;
      line-height: 1.12; color: #000000; -webkit-text-stroke: 6px #ffffff; paint-order: stroke fill; }}
    .sb .hl {{ color: #ff0000; -webkit-text-stroke: 0; }}
  </style>
  <div id="root" data-composition-id="subs" data-width="1080" data-height="1920">
{subs_html}
  </div>
  <script>
    window.__timelines["subs"] = gsap.timeline({{ paused: true }});
  </script>
</template>
'''

open(f"{P}/index.html", "w").write(index)
open(f"{P}/compositions/lesson.html", "w").write(lesson)
open(f"{P}/compositions/subs.html", "w").write(subs)
print(f"OK: duración total {TOTAL} s, {len(vids)} tomas, {len(spec.get('cards', []))} tarjetas, {len(spec.get('subs', []))} subtítulos")
