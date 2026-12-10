# Smoke · Portrait

Turn a photo of a person into an animated portrait. The particles drift as smoke, condense into the person, hold, and dissolve again. The background is removed automatically, and the picture is framed in an Art Nouveau setting. You can save the result as a PNG, a GIF or a video.

- **Works fully offline.** Everything the app needs is in this folder. Nothing is downloaded at run time.
- **Private.** Photos never leave the device. MediaPipe's usage reporting is switched off, and a Content-Security-Policy blocks every outside connection.
- **The main subject only.** The app keeps the main person and companions of similar size, and leaves out bystanders, people cut off at the frame edge, and clutter. Every face gets full detail, and the app zooms in on the people before analysing them.

## Open it

Any of these works, online or offline:

| Way | How |
|---|---|
| Double-click | Open `index.html` in Chrome, Edge, Firefox or Safari. |
| Local server | `./start.sh` (Mac/Linux) or `start.bat` (Windows), then open <http://localhost:8000>. |
| Website | Publish with GitHub Pages: **Settings → Pages → Deploy from a branch → `main` / root**. After the first visit, a service worker keeps the app on the device, so it opens with no internet and can be installed as an app. |

## Files

```
index.html                  the whole app (HTML, CSS, JS)
sw.js                       offline cache for the hosted version (bump VERSION after changes)
manifest.webmanifest, icon.svg   installable-app metadata
lib/mediapipe-vision.js     MediaPipe Tasks Vision 1.3.0 (person segmentation)
lib/mediapipe-wasm-loader.js     its WebAssembly loader
lib/mediapipe-wasm-data.js  the WebAssembly binary (base64)
lib/selfie-model-data.js    the selfie_multiclass_256x256 model (base64)
lib/gifenc.js               GIF encoder 1.0.3
lib/licenses/               third-party licences and notices
tools/build_lib.py          rebuilds lib/ from the original sources (checksum-verified)
start.sh, start.bat         optional local web server
```

**Why base64 scripts?** Browsers refuse to `fetch()` files or load ES modules from a page opened by double-click. Plain `<script>` tags still work there, so every dependency ships as a classic script. One loading path then works everywhere: double-click, local server and website. `lib/` is about 42 MB. Every file is under GitHub's 100 MB limit, so Git LFS is not needed.

To rebuild `lib/` from the original sources: `python3 tools/build_lib.py`

## How it works

1. **Background removal:** MediaPipe's multiclass selfie segmenter separates people from the background and finds the face skin.
2. **Main subject:** connected regions of the person mask are scored by size and closeness to the centre. Regions scoring at least 35% of the best are kept (a couple or group stays together). Bystanders, small people cut off at the edge, and specks are dropped. The photo is then cropped to the kept people and analysed again at full resolution.
3. **Focus:** each face found gets its own focus area, so detail goes to every face, not to the gap between them.
4. **Where particles go:** weighted stippling (Secord 2002) with Floyd–Steinberg error diffusion for even spacing.
5. **Dot sizes:** each dot covers the area it represents, painted coarse to fine (after Hertzmann 1998).
6. **Smoke:** a curl-noise flow field (Bridson et al. 2007).
7. **Staging:** one timeline with a per-particle delay, the technique used in shader dissolve effects. The face forms last and dissolves last.
8. **Finish:** in the last moments of forming, the cut-out photo itself (up to 1200 px, same light shading) fades in over the dots, so faces end sharp with no gaps; the dots stay visible through it as texture. It is the first thing to go when the portrait dissolves.
9. **Cut edges:** where the photo's own edge cuts through the body (a bust cut off at the bottom, an arm at the side), the body fades into smoke instead of ending on a hard straight line.
10. **Size:** the portrait fills the arch as far as the side ornaments allow; wide groups get a flatter dome.
11. **Clean body:** small holes inside the person (loose clothes, a scarf) are filled; dots stay small and fade out near the outline once the photo layer is in, so edges read as soft smoke instead of a ring of beads.
12. **Touch and mouse:** moving the mouse over the portrait, or dragging a finger across it, pushes the dots apart into swirling smoke; they drift back into place within about a second.

## Third-party licences

- MediaPipe Tasks Vision: Apache-2.0. See `lib/licenses/mediapipe-LICENSE.txt` and `mediapipe-NOTICE.txt`. Modified only to disable usage logging (see `tools/build_lib.py`).
- Selfie multiclass segmentation model: from Google's MediaPipe model collection. See its model card, linked from the [MediaPipe image segmenter guide](https://ai.google.dev/edge/mediapipe/solutions/vision/image_segmenter), for terms.
- gifenc: MIT. See `lib/licenses/gifenc-LICENSE.md`.
