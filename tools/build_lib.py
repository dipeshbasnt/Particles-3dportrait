#!/usr/bin/env python3
"""
Rebuilds lib/ from the original, pinned sources.

Why: browsers refuse to load ES modules, WebAssembly or model files with fetch() from a
page opened by double-click (file://). Ordinary <script> tags still work there. So every
dependency is turned into a plain classic script:

  lib/mediapipe-vision.js       MediaPipe Tasks Vision 1.3.0 (CommonJS build)  -> self.MPVision
  lib/mediapipe-wasm-loader.js  its WebAssembly loader                         -> self.ModuleFactory
  lib/mediapipe-wasm-data.js    the .wasm binary, base64                       -> self.MP_WASM_B64
  lib/selfie-model-data.js      selfie_multiclass_256x256 model, base64       -> self.MP_MODEL_B64
  lib/gifenc.js                 gifenc 1.0.3 (CommonJS build)                  -> self.GifEnc

The same files are used when the page is served over http(s), so there is one loading path.
Every download is checked against the SHA-256 recorded below.

Usage:  python3 tools/build_lib.py
"""
import base64, hashlib, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "lib")
MP = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@1.3.0"
GE = "https://cdn.jsdelivr.net/npm/gifenc@1.0.3"
MODEL = ("https://storage.googleapis.com/mediapipe-models/image_segmenter/"
         "selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite")

SOURCES = {
    "vision_cjs":  (MP + "/vision_bundle.cjs",               "4102c4176d288031b25b2ab7b569ccb7ec03010d1923da61bfa610010a02d4cf"),
    "wasm_loader": (MP + "/wasm/vision_wasm_internal.js",    "63ccda62678e13d5070d638e067406717c299a6e72936979d7c6efc4ae9c272d"),
    "wasm":        (MP + "/wasm/vision_wasm_internal.wasm",  "c17c385bfc0000852dacf350f92c19a0e4bc353c2e17d96a866259bc9f68fe8e"),
    "model":       (MODEL,                                   "c6748b1253a99067ef71f7e26ca71096cd449baefa8f101900ea23016507e0e0"),
    "gifenc_cjs":  (GE + "/dist/gifenc.js",                  "ab1ff6a05a05ddb85f642ae4c3f96d9e69e56fcfc472982172b088344e0fdb59"),
    "mp_license":  (MP + "/LICENSE",                         "8707eef0533987efc5b155d64761eeb6e20793f50b9bd1a68dad1cf4719d0ed8"),
    "mp_notice":   (MP + "/NOTICE",                          "62b454ca2d54c648503d8b90f0143a223ca1152b328b3fb4a7c13286f6a574ff"),
    "ge_license":  (GE + "/LICENSE.md",                      "47bc590c39d8ccccfc544875a9faebf44bafa828ef20315b396b5d0629f0cfd6"),
}


def fetch(name):
    url, want = SOURCES[name]
    print(f"  {name:<12} {url}")
    with urllib.request.urlopen(url, timeout=120) as r:
        data = r.read()
    got = hashlib.sha256(data).hexdigest()
    if got != want:
        sys.exit(f"Checksum mismatch for {name}: expected {want}, got {got}")
    return data


def write(rel, data):
    path = os.path.join(LIB, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    print(f"  wrote lib/{rel}  ({os.path.getsize(path) / 1048576:.1f} MB)")


def strip_sourcemap(js):
    return "\n".join(l for l in js.splitlines() if not l.startswith("//# sourceMappingURL="))


def no_usage_logging(js):
    # MediaPipe batches usage statistics (task name, timings; no images) and POSTs them to
    # odml.pa.googleapis.com every 60 s. This app promises nothing leaves the device, so the
    # logger's queue is emptied before each flush and nothing is ever sent.
    # (index.html's Content-Security-Policy would block the request anyway.)
    needle = "flush(t,e){if(this.error)"
    if js.count(needle) != 1:
        sys.exit("MediaPipe logger code not found exactly once; update no_usage_logging().")
    return js.replace(needle, "flush(t,e){this.i=[];if(this.error)")


def main():
    print("Downloading pinned sources:")
    d = {k: fetch(k) for k in SOURCES}
    print("Writing lib/:")
    write("mediapipe-vision.js",
          "/* MediaPipe Tasks Vision 1.3.0, Apache-2.0 (see lib/licenses). Classic-script wrapper.\n"
          "   Modified: usage logging to Google disabled (see tools/build_lib.py). */\n"
          "(function () { var exports = {}, module = { exports: exports };\n"
          + no_usage_logging(strip_sourcemap(d["vision_cjs"].decode("utf-8"))) +
          "\nself.MPVision = module.exports; })();\n")
    write("mediapipe-wasm-loader.js",
          "/* MediaPipe Tasks Vision 1.3.0 WebAssembly loader, Apache-2.0. Defines self.ModuleFactory. */\n"
          + d["wasm_loader"].decode("utf-8") + "\nself.ModuleFactory = ModuleFactory;\n")
    write("mediapipe-wasm-data.js",
          "/* vision_wasm_internal.wasm (MediaPipe Tasks Vision 1.3.0), base64. */\n"
          "self.MP_WASM_B64 = \"" + base64.b64encode(d["wasm"]).decode("ascii") + "\";\n")
    write("selfie-model-data.js",
          "/* selfie_multiclass_256x256.tflite (MediaPipe models), base64. */\n"
          "self.MP_MODEL_B64 = \"" + base64.b64encode(d["model"]).decode("ascii") + "\";\n")
    write("gifenc.js",
          "/* gifenc 1.0.3, MIT, Matt DesLauriers (see lib/licenses). Classic-script wrapper. */\n"
          "(function () { var exports = {};\n"
          + strip_sourcemap(d["gifenc_cjs"].decode("utf-8")) +
          "\nself.GifEnc = exports; })();\n")
    write("licenses/mediapipe-LICENSE.txt", d["mp_license"])
    write("licenses/mediapipe-NOTICE.txt", d["mp_notice"])
    write("licenses/gifenc-LICENSE.md", d["ge_license"])
    print("Done.")


if __name__ == "__main__":
    main()
