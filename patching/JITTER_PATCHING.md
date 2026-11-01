# Jitter Patching Reference

Specialized companion to `MAX_PATCHING.md`, sibling to `GEN_PATCHING.md` /
`JIT_GEN_PATCHING.md`. Covers Jitter — Max's matrix and OpenGL graphics
subsystem — at the level above per-object reference.

This file is **incrementally filled** by the userguide crawl
(`scans/userguide/USERGUIDE_CRAWL_LOG.md`). Topics in scope:

| Userguide topic | Status |
|---|---|
| `jitter/matrix.json` | pending |
| `jitter/textures.json` | pending |
| `jitter/video.json` | extracted 2026-10-13 → *Preparing Video for Playback* |
| `jitter/video_engine.json` | extracted 2026-10-13 → *Preparing Video for Playback* |
| `jitter/graphics_engine.json` | pending |
| `jitter/graphics_processing.json` | pending |
| `jitter/geometry.json` | pending |
| `jitter/render_passes.json` | pending |
| `jitter/depth_layer_blend.json` | pending |
| `jitter/jxs_file_format.json` | pending |
| `jitter/jitter_expr.json` | pending |
| `lua/*` (5 GL Lua binding topics) | pending |

## What this companion covers

Cycling '74's Jitter system — `jit.matrix`, `jit.gl.*`, video and texture
processing, OpenGL state, render passes, JXS shader binding, and `jit.expr`.
Anything **inside** a `jit.gen` / `jit.gl.pix` box belongs in
`JIT_GEN_PATCHING.md` instead; this file covers the host patcher level —
matrix routing, texture binding, GL pipeline composition, video sources and
sinks, `jit.world` / `jit.gl.render` lifecycle, and the cross-cutting Jitter
idioms.

Until the crawl fills this in, consult:

- `scans/cookbook/cookbook_insights.md` — § Video/Jitter (12 recipes analyzed).
- `scans/c74-forum/forum_insights.md` — § Jitter (Jitter-heavy after pass-5).
- `SPEC_REFERENCE.md` § Jitter Display — JXS texture-binding-by-`<param>`-order
  rule.
- The Jitter refpages directly via `RefpageCache` (lookup, not crawl).

## Preparing Video for Playback

What to do to a video file before Max plays it, and the settings that go with
it. Written 2026-10-13 from the userguide topics `jitter/video` and
`jitter/video_engine`, the `jit.movie`, `jit.movie~`, `jit.playlist`,
`jit.polymovie` and `jit.world` refpages and help files, Max's `init/` files,
and the VIDDLL package README. Each note names its source. Notes marked
*general video practice* or *other tools' docs* do not come from Max's docs.
**Nothing here has been run in Max yet.**

### What Max can play

- **Each platform has two video engines.** Mac: `avf` (AVFoundation, the
  default) and `viddll` (FFmpeg). Windows: `viddll` (the default) and `qt`
  (DirectShow, which the userguide says has "limited functionality"). Set the
  default in Preferences > Video Engine, or for one box with `@engine viddll`,
  which only works typed into the box. After changing the preference, close and
  reopen any open patch. The engine is used by `jit.movie`, `jit.playlist`,
  `jit.record` and `jit.matrixset`, and for still images in `jit.matrix` and
  `jit.gl.texture`. `jit.grab` ignores it. *(userguide `jitter/video_engine`)*
- **Codecs Max names:** H.264, Photo-JPEG, ProRes 422 and 4444, Animation
  (`viddll` only), and Hap on both engines (on `avf` since Max 8.1.2, with no
  package to install). *(userguide `jitter/video_engine`; `jit.movie` refpage)*
  The VIDDLL README adds H.265 / HEVC and WebM VP8 / VP9. `viddll` uses the
  FFmpeg libraries bundled in `packages/VIDDLL/support/` (libavcodec 58, by the
  file names), so codecs newer than that may be missing. Test any codec not on
  this list in Max before relying on it.
- **File types Max registers as movies:** `.mov`, `.mp4`, `.m4v`, `.mpg`,
  `.mpeg`, `.avi`, `.wmv`, `.asf` (the `max fileformat … moviefile` lines in
  `init/`). This is Max's file-type list. Whether a file plays still depends on
  its codec and the engine.
- **Still images** for `jit.matrix` and `jit.gl.texture`: JPEG, PNG, TIFF, GIF.
  *(userguide `jitter/video_engine`)*
- **Sound.** `jit.movie` plays a movie's sound through the video engine, not
  through MSP. `jit.movie~` brings the sound into MSP, and `mc.jit.movie~` as
  multichannel. `jit.movie~` ships in the VIDDLL package and always uses
  `viddll`. *(userguide `jitter/video`; `jit.movie~` refpage)*

### Pick the codec by how the clip will be played

| How the clip plays | Use | Why |
|---|---|---|
| Forward only, start to end | H.264 (or HEVC) | Small files. The userguide says these files are "encoded in a way that optimizes linear playback." |
| Jumps, scrubbing, reverse, speed changes | Hap, or ProRes 422 | Each frame decodes on its own. The userguide says `jit.movie` can be "more responsive" with Hap. Rob Ramirez of C74 on the forum (*Rapidly changing the playback rate of jit.movie*): convert "to hap (or some other non-temporal compression like prores 422)." |
| Many clips at once | Hap | Hap is decoded on the GPU, so it costs little CPU, but it needs more disk bandwidth than H.264. *(other tools' docs: MadMapper)* |
| Needs transparency | Hap Alpha, or ProRes 4444 | Both carry an alpha channel. |
| H.264 that must also jump | H.264 with a keyframe on every frame | Every frame then decodes on its own, at a larger file size. *(other tools' docs: MadMapper)* |

Hap's own site (hap.video) recommends Hap R over Hap Q and Hap Q Alpha for the
best quality. Whether Max plays Hap R has not been checked.

### When to reduce resolution

Start from the size the clip will be shown at: the screen's or projector's
resolution, or the part of it the clip fills. Encode at that size, not larger.
A 4K clip on a 1080p projector decodes four times the pixels and shows none of
the extra. *(general video practice)* Then go smaller when one of these
applies:

- **The frames go to the CPU as matrices.** One 4-plane `char` frame at
  1920 × 1080 is 8.3 MB, so 30 fps moves about 250 MB a second. At 640 × 360 it
  is a ninth of that. Keep frames on the GPU with `@output_texture 1` (or
  `jit.gl.movie`, below) wherever the chain allows. C74's *Best Practices in
  Jitter, Part 1* (Rob Ramirez and Cory Metcalf, 2019) gives this as
  its first rule: "minimize data copies from CPU to GPU."
- **Something analyses the picture**, such as `cv.jit`, `jit.findbounds` or
  colour tracking. Shrink it on the GPU with `jit.gl.texture @adapt 0 @dim <w>
  <h>` to "the smallest size necessary for accurate detection," then convert
  with `jit.gl.asyncread`, which adds one frame of delay. *(same article;
  userguide `jitter/textures`)*
- **An effect's work grows with the frame size.** See *Shrink the input before
  an effect whose work grows with the frame size* in `MAX_PATCHING.md`.
- **Several clips play at once.** Their data rates add up, and with Hap or
  ProRes the disk is often the limit before the CPU or GPU. Add up the rates and
  test the drive. *(other tools' docs: MadMapper)*
- **The clip must fit in memory** for `viddll`'s `loadram` (below). A smaller
  frame fits more seconds into the same `cache_size`.

Do **not** shrink a clip you will crop or zoom into (with `srcrect`, or a
`jit.gl.videoplane` scaled up). Keep the pixels the crop will show.

**For Hap, keep width and height multiples of 4.** Hap stores frames in a GPU
texture format that works in 4 × 4 blocks, and FFmpeg's Hap encoder refuses
other sizes. Hap's own site says nothing about it, so this comes from the
block format and the FFmpeg source. 1920 × 1080, 1280 × 720 and 3840 × 2160
all qualify.

### Frame rate

On a Mac, `jit.world` draws in step with the display by default
(`@displaylink 1`, `@sync 1`). Its `@fps` (default 30) applies only when
`displaylink` is 0. *(`jit.world` refpage)* So on a 60 Hz display a clip looks
smoothest at a rate that divides 60, such as 30 or 60. At 24 or 25 fps some
frames stay up for more refreshes than others, which shows as judder. For a
50 Hz system use 25 or 50. Give every clip in a piece the same rate. *(general
video practice; not checked in Max)*

### Sound in the file

If the piece does not use a movie's sound, take the audio track out when
preparing the file (`-an` in FFmpeg), or set `@vol 0` on the box as C74's own
help patches do. If MSP needs the sound, use `jit.movie~`.

### Settings in Max that go with a prepared file

- **`jit.gl.movie`** is `jit.movie @output_texture 1`. Jitter Tools defines it in
  `init/jitter-tools-objectmappings.txt`, along with `jit.gl.movie~` and
  `jit.gl.grab`. The `jit.movie` refpage says the texture version "is
  recommended for smoother playback and better performance."
- **`asyncread` instead of `read`** loads the file without stalling the render.
  The help file: "use asycread to minimize render stutters when loading." On
  `avf` it does not work for URLs. *(refpage)*
- **`@unique 1`** outputs a frame only when a new one has been decoded.
  *(refpage)*
- **Exact frames on `avf`.** Seeking (`frame`, `jump`, setting `time`) is
  asynchronous, so the frame that comes out right after a seek may be the old
  one. Trigger the output from the `seeknotify` message on the dump outlet.
  `frame_coarse` and `jump_coarse` are faster and not exact. On `jit.movie~`,
  `frame` and `jump` are the fast ones and `frame_true` and `jump_true` the
  exact ones. *(refpages; `jit.movie` help, "frame" tab)*
- **A loop that stutters at the loop point** (`avf` only): set `loop` to
  `seamless`, its fifth value (`@loop 4`). It lines up `seamless_loopcount`
  copies of the file (default 32), plays forward only, ignores `looppoints`, and
  is "geared more towards" codecs like H.264. *(refpage)*
- **Random access with `viddll`.** `cache_size` (in gigabytes) holds decoded
  frames; reverse playback stutters when it is too small. `loadram` loads the
  whole file, `loadram 2.` the first 2 seconds, `loadram -2.` the last 2, and
  `loadram 2. 6.` from 2 to 6 seconds. Set `cache_size` large enough first. The
  movie cannot play until the load finishes. *(VIDDLL refpage; `jit.movie` help,
  "VIDDLL Specific" tab)* In the same forum thread, Rob Ramirez calls
  `viddll` "much more forgiving of rate changing" than `avf`, and suggests
  raising `cache_size` or using `loadram` for fast speed changes.
- **`cache_size`'s starting value is unclear.** The refpage says 0.1, Max's
  defaults registry (`transform-defaults.json`) says 1.0, and Preferences has a
  Default Cache Size for `viddll`. Ask the box with `getcache_size` rather than
  trusting any of them.
- **Matrices that must go to the GPU:** `@colormode uyvy` halves the data per
  frame. The `jit.uyvy2argb` refpage calls UYVY useful "for efficiently
  transfering chroma reduced codecs to the GPU." CPU effects that work on the
  picture's shape need a full-colour format, so convert with `jit.uyvy2argb`
  first. `output_texture` ignores `colormode`.
- **Many files, fast switching:** `jit.polymovie` / `jit.gl.polymovie` (Jitter
  Tools) preloads one `jit.movie` per file. Its targets point at those preloaded
  movies, so two targets on the same file share one playhead (read from
  `play()` in `jitpolymovie.js`; not run in Max). It saves load time, not
  memory.
  For several playheads on one file, Rob Ramirez says on the forum
  (*Calling multiple instances of one movie*) to use `viddll` with `loadram`.
- **Measure the decoding:** `@framereport 1` sends `framecalc` and the
  milliseconds spent out the right outlet for every frame. *(refpage)*

### Prep checklist

1. Decide how each clip plays: forward only; jumping, reverse or speed changes;
   layered; with transparency.
2. Pick the codec from the table.
3. Size it to the output. Use multiples of 4 for Hap. Go smaller if the frames
   go to the CPU or to analysis.
4. Give all clips one frame rate, one that divides the display's refresh rate.
5. Take out the sound track unless the piece uses it.
6. Keep the files on a local SSD, fully downloaded, not as online-only cloud
   files. *(general practice)*
7. Test the worst moment in Max: every clip at once, reverse, the loop point,
   with `@framereport 1`.

### FFmpeg recipes

Tested 2026-10-13 with FFmpeg 9.0.2 (Homebrew) on a generated 4K clip.
`ffprobe` confirmed the codec, size, frame rate, all-keyframe output and no
audio track. Not yet played in Max. These assume a 16:9 source.

```bash
# H.264, 1080p, 30 fps, a keyframe on every frame, no sound
ffmpeg -i in.mov -vf "scale=1920:1080,fps=30" -c:v libx264 -g 1 -an out.mp4
# ProRes 422 HQ
ffmpeg -i in.mov -vf "scale=1920:1080,fps=30" -c:v prores_ks -profile:v hq -an out.mov
# ProRes 4444, keeping alpha
ffmpeg -i in.mov -vf "scale=1920:1080,fps=30,format=yuva444p10le" -c:v prores_ks -profile:v 4444 -an out.mov
```

Hap needs an FFmpeg built with Snappy: `-c:v hap`, plus `-format hap_alpha` or
`-format hap_q` (hap.video). The Homebrew FFmpeg on John's Mac lists no Hap
encoder (checked 2026-10-13). On a Mac, VIDVOX's free AVF Batch Exporter
encodes Hap.

### Not yet known

- Whether Max plays Hap R, and how Hap Q looks with `output_texture`.
- How Max handles a Hap file whose size is not a multiple of 4.
- Which engine plays HEVC better on Apple silicon.

## Cross-References

- **Per-cell / per-pixel gen graphs** — see `JIT_GEN_PATCHING.md`. Anything
  inside a `jit.gen` / `jit.gl.pix` box uses gen-language rules.
- **Audio-rate gen** — see `GEN_PATCHING.md`.
- **Patcher-level Jitter idioms (current)** — see `MAX_PATCHING.md` § "Jitter /
  GL knowledge" until this file is filled out.
- **Refpage source of truth** —
  `/Applications/Max.app/Contents/Resources/C74/docs/refpages/jit-ref/<obj>.maxref.xml`,
  parsed by `RefpageCache._parse` in `spec2maxpat.py`.
