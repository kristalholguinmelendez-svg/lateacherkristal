---
name: la-teacher-kristal-video-editor
description: Edita los videos educativos de inglés de La Teacher Kristal (Reels, TikTok, Shorts, Facebook) con HyperFrames - transcripción con Whisper, cortes en silencios, tarjetas de ejemplos, subtítulos, zooms, música baja, efectos discretos y exportación 1080x1920. Úsalo cuando Kristal entregue un MP4/MOV (o varias partes) y pida editarlo "con mi skill", o pida un video de La Teacher Kristal.
---

# La Teacher Kristal — editor de video

Kristal entrega uno o varios archivos de video (MOV/MP4, vertical) y pide editarlos. Este skill contiene
**todas** sus reglas, su identidad visual y el procedimiento probado. **No cambies su identidad visual ni
sus reglas sin su autorización explícita.** Habla con ella en español, con frases claras y sin jerga técnica.

Herramientas: los skills `/hyperframes`, `/hyperframes-cli`, `/media-use` (cárgalos antes de construir) y
GSAP dentro de las composiciones. CLI: `node <SKILLS>/hyperframes/scripts/plugin-cli.mjs <comando>`
(en este documento: `hf <comando>`).

## 0. Preparación del entorno (cada sesión nueva)

1. Skills: si faltan, `npx hyperframes skills update hyperframes hyperframes-cli media-use` (lo instala la persona o tú si lo pide).
2. Telemetría: `hf telemetry disable` (privacidad).
3. Música del catálogo HeyGen: requiere `hf auth status` con sesión iniciada (si no, `hf auth login --device`
   y pásale a Kristal la URL y el código) y el CLI `heygen` (instalador oficial `https://static.heygen.ai/cli/install.sh`;
   léelo y pide permiso antes de instalarlo). `export PATH=$HOME/.local/bin:$PATH`.
4. Nunca uses servicios de pago sin autorización. El catálogo de música de HeyGen es gratuito con sesión.

## 1. Flujo de trabajo obligatorio

1. Copia los originales a `workN/src/` (**los originales nunca se modifican**). Si llegan en partes, espera a que
   diga que están todas; el orden es el de entrega (confírmalo con `creation_time`).
2. Transcribe con Whisper **large-v3** con timestamps por palabra: `hf transcribe src/partX.mov -m large-v3 -d tX --json`.
   Detecta silencios: `ffmpeg -i X -af silencedetect=n=-32dB:d=0.2 -f null -`.
3. Identifica: expresión principal, explicaciones, traducciones, ejemplos, errores, tomas repetidas, pausas.
4. Elige cortes (sección 6) y escribe un **storyboard HTML** (Artifact) con fotogramas reales (`hf snapshot`),
   timestamps, textos, ejemplos, cortes, zooms, efectos y posiciones. Incluye la transcripción revisada y las
   dudas concretas (palabras dudosas de Whisper, gramática). **Muéstraselo para aprobar.**
5. Construye la composición HyperFrames (sección 9, `scripts/build_composition.py`).
6. `hf check --json` sin errores; revisa advertencias. Mira fotogramas con `hf snapshot` antes de responder.
7. Vista previa: en la nube Studio no es accesible para ella → envía un MP4 borrador
   (`hf render -q draft -o previews/...mp4`) con SendUserFile. Para revisar un arreglo puntual, `--start/--end`.
8. Ajusta lo que pida. **No hagas el render definitivo hasta que apruebe.**
9. Render final (sección 11). Ofrece el caption para redes (sección 12).

## 2. Identidad visual (fija)

```css
:root {
  --ltk-black: #000000;   /* fondo de TODOS los recuadros de texto */
  --ltk-red: #ff0000;     /* expresión / palabra en inglés que se enseña */
  --ltk-green: #00e000;   /* definición correcta (ver 2.1) */
  --ltk-outline: #ffffff; /* contorno de las letras negras */
  --ltk-font: "Montserrat", sans-serif; /* weight 800 (ExtraBold) */
}
```

- Recuadros negro puro con `border-radius: 18px` (subtítulos 14px). Letras rojas o negras; las negras SIEMPRE con
  contorno blanco: `color:#000; -webkit-text-stroke: 5.5–6px #fff; paint-order: stroke fill;`.
- El rojo resaltado va sin contorno (`-webkit-text-stroke:0`).
- Tamaños (lienzo 1080×1920): título 88–96px, palabra de tarjeta 84px, oración de ejemplo 56px, traducción 42–46px,
  subtítulos 62px (cierre compacto 44px), línea bajo el título 34px.
- Sin colores extra, sin plantillas genéricas, sin rebotes. **NO usar la franja negra grande arriba** (la rechazó):
  el video va a pantalla completa (`#cam` top 0) y el título es una **tarjeta compacta** igual a las de ejemplos.

### 2.1 Variantes aprobadas (dic 2026)
- **Verde para la definición correcta** en formatos "X no es Y, es **Z**": solo la palabra correcta (Z) en verde,
  `white-space: nowrap`. Aprobado en *False friends*. Pregunta antes de usar verde en otros formatos.
- **Título**: regla original = frase principal visible desde 00:00.000, arriba, sin animación de entrada
  (*Worried sick* v3: tarjeta compacta en `top:250px`, centrada). En *False friends* pidió quitarlo de la frente y
  mostrarlo **solo cuando lo menciona**, como tarjeta abajo (zona de ejemplos, ≥2.4 s, con pop). Si el título
  tapara la frente/flequillo, pregúntale qué variante prefiere para ese video.

## 3. Tarjetas de ejemplos y palabras

- Aparecen **completas e inmediatas** cuando empieza a decir el ejemplo (nunca palabra por palabra, sin
  animación de entrada). Fijas, sin movimiento, aunque la cámara haga zoom (capa aparte).
- Se quedan mientras lo repite, traduce y explica; solo se sustituyen cuando empieza otro ejemplo.
- Rojo en la expresión/estructura que enseña. Traducción debajo, un poco más pequeña, cuando la dice
  (si la traducción llega >1 s después, aparece en ese momento; en pares cortos "X no es Y, es Z", tarjeta completa).
- **Nunca inventes ejemplos ni traducciones.** El texto refleja lo que ella dice (corrige solo errores de transcripción
  y concordancia evidente, y avísale, p. ej. "no tiene" → "no tienen").
- Posición: `left:80px; top:1250px; width:840px` (debajo del mentón). Si su cara queda más baja, mide con una
  rejilla sobre un fotograma y ajusta para no tapar boca/mentón.

## 4. Subtítulos

- Sincronizados con la voz, 4–6 palabras por bloque, respetando español/inglés. Ortografía revisada en ambos idiomas.
- Nunca a la vez que una tarjeta (prioridad a los ejemplos). Mismo lugar que las tarjetas (`top:1285px`).
- "false friends" o la expresión enseñada dentro de un subtítulo → en rojo.
- Nunca sobre boca, ojos o cara. Respeta zonas seguras (la de `check` es estricta; prioriza no tapar la cara).
- Cierre típico: "¿Comprendo, mi amigo?" (así lo dice ella; no lo cambies a "comprendes").

## 5. Movimiento

- Zooms de cámara entre 100 % y 112 % sobre `#cam`, `transformOrigin: "50% 36–39%"` (centro de la cara).
- Cambio de zoom en cada corte (disimula saltos y uniones de partes); punch-in snappy (`0.2–0.22 s`, `power3.out`)
  al enfatizar la expresión; deriva lenta `ease:none` entre momentos. Máximo dos estilos de transición
  (corte seco con cambio de zoom + punch-in snappy). Textos siempre estáticos.

## 6. Cortes y selección de tomas

- Elimina errores, falsos comienzos, tomas repetidas accidentales y silencios largos. Conserva explicaciones,
  pausas pedagógicas y repeticiones de pronunciación intencionales.
- Corta **solo dentro de silencios**, dejando ~0.15–0.25 s a cada lado. Nunca cortes fonemas ni finales
  (cuidado con /s/, /k/, /t/ finales en inglés). No aceleres la voz.
- **Uniones entre partes**: los clips del teléfono pueden cortar una palabra al final y repetirla (o su cola) al
  inicio del siguiente. Analiza a 10 ms (energía + relación agudos/graves para detectar /s/) y transcribe el
  fragmento aislado con Whisper. Une en el silencio correcto y **verifica la unión transcribiendo el render**
  (`hf render --start A --end B`). Caso real: "Actually no es | actual–" + "(e)s actualmente" → parte 1 hasta
  después de "es", parte 2 desde el silencio antes de "actualmente".

## 7. Audio

- Voz: `highpass=f=80, lowpass=f=12000, afftdn=nf=-25, loudnorm=I=-14:TP=-1.5:LRA=11`. Voz natural, nunca IA.
- Música trendy del catálogo HeyGen (`hf media-use resolve --type bgm --intent "..." --provider heygen --json`).
  Envía muestras de 15 s si duda. Ella quiere **música bajita que no la opaque**:
  1. Pista ≥ duración (o extiéndela con un empalme en tiempo fuerte: `hf beats` y `acrossfade=d=0.03`).
  2. EQ para la voz: `equalizer=f=2500:t=q:w=1:g=-5, equalizer=f=1000:t=q:w=1:g=-2`.
  3. `loudnorm=I=-21:TP=-4`, fundidos, y ducking con la voz montada en la línea de tiempo:
     `sidechaincompress=threshold=0.03:ratio=3:attack=40:release=350` (sidechain = voz `highpass=150, +6 dB`).
  4. `<audio id="music" data-volume="0.6">` → queda ~20 dB bajo la voz. (0.55 sobre una pista sin EQ le pareció alta.)
  `scripts/mix_music.sh` hace los pasos 2–3.
- Efectos (bundled en media-use): `pop.mp3` vol 0.22 al aparecer cada tarjeta, `click-soft` 0.20 en traducciones,
  `whoosh-short` 0.16, `impact-bass-1` 0.10 para el título visible desde 0. **Siempre en silencios**, nunca sobre una sílaba.
- Mezcla final ≈ −14 a −16 LUFS, pico ≤ −1 dBFS.

## 8. Imagen

- Mejora natural previa (sobre una copia): `hqdn3d=1:1:3:3, unsharp=5:5:0.35, eq=contrast=1.03:brightness=0.01:saturation=1.02`
  (si el original es de baja resolución, escala con lanczos a 1080×1920 y avisa). Sin filtros de belleza, sin
  modificar rostro ni proporciones; conserva el tono de piel. Convierte HEVC a H.264 (`-crf 17`, 30 fps).
- Imágenes/íconos solo si ayudan a entender; pregunta antes (prioriza su presencia).

## 9. Construcción (HyperFrames)

Estructura: `index.html` (raíz 1080×1920: `#bg`, `#cam` con un `<video>` por toma con `data-media-start`,
host `lesson` (tarjetas/título), host `subs` (subtítulos, `data-track-kind="captions"`), `<audio>` música y efectos,
timeline GSAP de zooms). Usa `scripts/build_composition.py spec.json <proyecto>`: genera los tres archivos a partir de
un JSON (segmentos, tarjetas, subtítulos, zooms, efectos). Ejemplos reales en `examples/`.
Mapea tiempos: `salida = inicio_del_segmento + (t_original − entrada_del_segmento)`.

## 10. Revisión

`hf check --json` (0 errores), `hf snapshot --at ...` en cada tarjeta/corte, revisa que nada tape ojos/boca,
mide loudness (`ebur128`). Guarda el proyecto en git (sin videos pesados: ver `.gitignore`).

## 11. Exportación final (solo con aprobación)

- `hf render -q delivery -o exports/LTK_<tema>_FINAL.mp4` → 1080×1920, 30 fps (como el original), H.264 + AAC.
- Si pesa > 30 MB, genera además `LTK_<tema>_REDES_<30MB.mp4` con `scripts/compress_under_30mb.sh` (x264 2 pasadas).
- Conserva los originales intactos. Entrega con SendUserFile.

## 12. Caption para redes

Ofrécelo al terminar: gancho con emoji, la expresión en negrita, ejemplos EN/ES tal como los dijo
(❌/✅ para false friends), llamada a comentar y guardar, "¿Comprendo, mi amigo? 😉", hashtags
(#inglés #aprenderingles #inglesfacil #englishtips … #LaTeacherKristal) y una versión corta para TikTok.
