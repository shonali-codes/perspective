#!/usr/bin/env python3
"""
Assemble the Kavasha app's web bundle (www/) from the website build.

  cd app && python3 build_www.py      (then: npx cap sync android)

It takes ../kavasha-reborn.html (run reborn/build/build.py first) and makes it
fully offline and app-shaped:
  * every painting, voice clip and music loop it references is copied into www/
    (same relative paths, cache-busting ?v= dropped - the app ships its own files)
  * Google Fonts are replaced by the same fonts bundled locally (@fontsource)
  * links back to the PERSPECTIVE site point at the live website (they open in
    the phone's browser), and in-app progress stays the app's own
"""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
SITE = "https://shonali-codes.github.io/perspective/"
WWW = os.path.join(HERE, "www")
FS = os.path.join(HERE, "node_modules", "@fontsource")

src = open(os.path.join(ROOT, "kavasha-reborn.html"), encoding="ascii").read()
if os.path.exists(WWW): shutil.rmtree(WWW)
os.makedirs(WWW)

# ---- media: copy every referenced local file, drop the ?v= fingerprint ----
refs = set(re.findall(r'"(reborn/[^"?]+)\?v=[0-9a-f]+"', src))
for r in sorted(refs):
    dst = os.path.join(WWW, r); os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(os.path.join(ROOT, r), dst)
src = re.sub(r'"(reborn/[^"?]+)\?v=[0-9a-f]+"', r'"\1"', src)

# ---- fonts: bundled, no network ----
FONTS = [("Cinzel", "cinzel", ["500", "600", "700"], ["normal"], ["latin", "latin-ext"]),
         ("Cormorant Garamond", "cormorant-garamond", ["400", "500", "600"], ["normal", "italic"], ["latin", "latin-ext"]),
         ("EB Garamond", "eb-garamond", ["400", "500"], ["normal", "italic"], ["latin", "latin-ext"]),
         ("Tiro Devanagari Sanskrit", "tiro-devanagari-sanskrit", ["400"], ["normal", "italic"], ["devanagari", "latin"])]
RANGES = {"latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD",
          "latin-ext": "U+0100-024F,U+0259,U+1E00-1EFF,U+2020,U+20A0-20AB,U+20AD-20CF,U+2113,U+2C60-2C7F,U+A720-A7FF",
          "devanagari": "U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF"}
css = []
os.makedirs(os.path.join(WWW, "fonts"), exist_ok=True)
for family, pkg, weights, styles, subsets in FONTS:
    for w in weights:
        for st in styles:
            for sub in subsets:
                f = f"{pkg}-{sub}-{w}-{st}.woff2"; p = os.path.join(FS, pkg, "files", f)
                if not os.path.exists(p): continue
                shutil.copy2(p, os.path.join(WWW, "fonts", f))
                css.append(f"@font-face{{font-family:'{family}';font-style:{st};font-weight:{w};font-display:swap;"
                           f"src:url(fonts/{f}) format('woff2');unicode-range:{RANGES[sub]}}}")
src = re.sub(r'<link rel="preconnect"[^>]*>\s*', "", src)
src = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>', "<style>" + "".join(css) + "</style>", src)

# ---- links back to the PERSPECTIVE website open in the browser ----
src = src.replace('HOME_URL:      "index.html"', f'HOME_URL:      "{SITE}index.html"')
src = src.replace('href="kavasha.html"', f'href="{SITE}kavasha.html"').replace('href="index.html"', f'href="{SITE}index.html"').replace('href="privacy.html"', f'href="{SITE}privacy.html"')
# "Share this path" shares the page address; inside the app that is an internal URL, so share the public game
assert "const url=location.href;" in src, "v1 shareRun changed - update build_www.py"
src = src.replace("const url=location.href;", f'const url="{SITE}kavasha-reborn.html";')
assert "fonts.googleapis" not in src, "a Google Fonts link survived"

open(os.path.join(WWW, "index.html"), "w", encoding="ascii").write(src)
size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(WWW) for f in fs)
print(f"www/: {len(refs)} media files, {len(css)} font faces, {size/1048576:.1f} MB")
