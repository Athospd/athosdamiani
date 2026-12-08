# Regenerate _thumb.html, then screenshot it to thumbnail.png with headless Chrome.
from pathlib import Path

folder = Path(__file__).parent
svg = r'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" shape-rendering="crispEdges">
<defs>
 <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#26313a"/></pattern>
 <filter id="shadow" x="-10%" y="-10%" width="130%" height="140%"><feOffset dx="8" dy="8"/><feFlood flood-color="#000"/><feComposite in2="SourceAlpha" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto" markerUnits="strokeWidth"><path d="M0 0L10 5L0 10Z" fill="#7c8692"/></marker>
</defs>
<rect width="1600" height="900" fill="#0b0d10"/><rect width="1600" height="900" fill="url(#dots)"/>
<rect x="80" y="70" width="1440" height="760" fill="#12161b" stroke="#6ee7a0" stroke-width="6" filter="url(#shadow)"/>
<rect x="108" y="98" width="18" height="18" fill="#ff7eb6"/><rect x="138" y="98" width="18" height="18" fill="#f2b84b"/><rect x="168" y="98" width="18" height="18" fill="#6ee7a0"/>
<!-- compact state-color legend -->
<rect x="1078" y="109" width="18" height="18" fill="#6ee7a0"/><text x="1105" y="125" fill="#aab6bf" font-family="IBM Plex Mono,monospace" font-size="18">AVAILABLE</text>
<rect x="1282" y="109" width="18" height="18" fill="#ff7eb6"/><text x="1309" y="125" fill="#aab6bf" font-family="IBM Plex Mono,monospace" font-size="18">STOCKOUT</text>
<!-- hidden states and persistent Markov transitions -->
<path d="M552 275 C430 155 770 155 648 275" fill="none" stroke="#6ee7a0" stroke-width="4" marker-end="url(#arrow)"/>
<path d="M952 275 C830 155 1170 155 1048 275" fill="none" stroke="#ff7eb6" stroke-width="4" marker-end="url(#arrow)"/>
<path d="M690 330 C760 275 840 275 910 330" fill="none" stroke="#7c8692" stroke-width="3" marker-end="url(#arrow)"/>
<path d="M910 368 C840 423 760 423 690 368" fill="none" stroke="#7c8692" stroke-width="3" marker-end="url(#arrow)"/>
<rect x="470" y="282" width="260" height="128" fill="#17221d" stroke="#6ee7a0" stroke-width="5"/>
<rect x="870" y="282" width="260" height="128" fill="#251a22" stroke="#ff7eb6" stroke-width="5"/>
<text x="600" y="365" text-anchor="middle" fill="#6ee7a0" font-family="IBM Plex Mono,monospace" font-size="54" font-weight="600">?</text>
<text x="1000" y="365" text-anchor="middle" fill="#ff7eb6" font-family="IBM Plex Mono,monospace" font-size="54" font-weight="600">?</text>
<!-- emissions: observed ticket-count marks, linked to their latent state -->
<path d="M600 410V555M1000 410V555" fill="none" stroke="#45515c" stroke-width="3" stroke-dasharray="7 10"/>
<path d="M600 538V555" fill="none" stroke="#45515c" stroke-width="3" marker-end="url(#arrow)"/>
<path d="M1000 538V555" fill="none" stroke="#45515c" stroke-width="3" marker-end="url(#arrow)"/>
<line x1="120" y1="590" x2="1480" y2="590" stroke="#45515c" stroke-width="2" stroke-dasharray="8 12"/>
<rect x="510" y="625" width="180" height="118" fill="#101a22" stroke="#6cc4ff" stroke-width="3"/>
<rect x="910" y="625" width="180" height="118" fill="#101a22" stroke="#6cc4ff" stroke-width="3"/>
<path d="M550 715V682H574V715M590 715V660H614V715M630 715V674H654V715" fill="none" stroke="#6cc4ff" stroke-width="8"/>
<path d="M950 715V704H974V715M990 715V694H1014V715M1030 715V700H1054V715" fill="none" stroke="#6cc4ff" stroke-width="8"/>
<!-- the same shopper can see the observations, but not the hidden states -->
<path d="M1238 665L1099 665" fill="none" stroke="#6cc4ff" stroke-width="2" stroke-dasharray="5 8" opacity=".8"/>
<circle cx="1270" cy="668" r="28" fill="#f2b84b"/>
<circle cx="1258" cy="662" r="3.5" fill="#0b0d10"/><circle cx="1268" cy="662" r="3.5" fill="#0b0d10"/>
<path d="M1224 758Q1228 705 1270 705Q1312 705 1316 758Z" fill="#6cc4ff" stroke="#6cc4ff" stroke-width="4"/>
</svg>'''

page = '''<!doctype html><html><head><meta charset="utf-8"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&display=block" rel="stylesheet"><style>*{margin:0}html,body{width:1600px;height:900px;background:#0b0d10}svg{display:block}</style></head><body>''' + svg + '''</body></html>'''
(folder / "_thumb.html").write_text(page, encoding="utf-8")
