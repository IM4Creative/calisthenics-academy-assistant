#!/usr/bin/env python3
"""Build the iPhone app (index.html) from src/coach.html, the same source the Claude artifact uses.
Run:  python3 build.py   then commit and push. The service worker cache name changes with every build,
so installed phones pick up the new version the next time the app opens online."""
import hashlib, json, pathlib, re
root = pathlib.Path(__file__).parent
src = (root / "src" / "coach.html").read_text(encoding="utf-8")
clips = json.loads((root / "coach" / "clips.json").read_text(encoding="utf-8"))
missing = [f for c in clips.values() for f in (c["f"], c["p"]) if not (root / "coach" / f).exists()]
assert not missing, f"coach files missing, run phone_pack.py again: {missing}"
# the coach: file names carry a hash of what is inside, so a redrawn move always reaches phones
src = src.replace("/*CLIPS*/{}/*END*/", (root / "coach" / "clips.json").read_text(encoding="utf-8"))
icons = json.loads((root / "coach" / "icons.json").read_text(encoding="utf-8"))
assert (root / "coach" / icons["f"]).exists(), "icon picture missing, run icons_pack.py again"
src = src.replace("/*ICONS*/null/*END*/", json.dumps(icons, separators=(",", ":")))
ver = hashlib.sha1((src + "".join((root / f).read_text(encoding="utf-8") for f in ("auth.js", "firebase-config.js", "sw.template.js", "manifest.webmanifest", "privacy.html"))).encode()).hexdigest()[:10]

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="CA Coach">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#0B2B3A">
<script>try{var t=(JSON.parse(localStorage.getItem("cac-prefs"))||{}).theme;if(!localStorage.getItem("cac-dusk")||!t)t="dark";if(t!=="auto")document.documentElement.setAttribute("data-theme",t)}catch(_){document.documentElement.setAttribute("data-theme","dark")}</script>
<meta name="format-detection" content="telephone=no">
<meta name="description" content="Train with your crew. Free bodyweight coach: skill tree, guided timer and training log.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Calisthenics Academy Coach">
<meta property="og:title" content="Come train with us">
<meta property="og:description" content="Train with your crew. Free bodyweight coach: skill tree, guided timer and training log.">
<meta property="og:url" content="https://im4creative.github.io/calisthenics-academy-assistant/">
<meta property="og:image" content="https://im4creative.github.io/calisthenics-academy-assistant/icons/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Three cartoon coaches doing a handstand, a pull-up and an L-sit on floating islands">
<meta name="twitter:card" content="summary_large_image">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<script>window.CAC_STANDALONE=true;window.CAC_VERSION="%s";</script>
<script src="firebase-config.js?v=%s"></script>
<script src="auth.js?v=%s"></script>
""" % (ver, ver, ver)

TAIL = """
<script>
if("serviceWorker" in navigator){addEventListener("load",()=>{navigator.serviceWorker.register("sw.js").then(r=>{
  r.update().catch(()=>{});
}).catch(()=>{});
  /* a new version took over: reload once so it runs right away */
  let reloaded=false;navigator.serviceWorker.addEventListener("controllerchange",()=>{if(reloaded)return;reloaded=true;location.reload()});
})}
</script>
</body>
</html>
"""
# the source starts at <title>; its tags belong in <head> until the first <div class="wrap">, which starts the body
cut = src.index('<div class="wrap">')
page = HEAD + src[:cut] + "</head>\n<body>\n" + src[cut:] + TAIL
(root / "index.html").write_text(page, encoding="utf-8")
sw = (root / "sw.template.js").read_text(encoding="utf-8").replace("__VERSION__", ver)
(root / "sw.js").write_text(sw, encoding="utf-8")
print("built index.html + sw.js, version", ver, f"({len(page)//1024} KB)")
