"""B12 — Phone bottom-bar: JS/CSS balance check (static, no server needed)."""

import re
from pathlib import Path

HTML = Path(__file__).with_name("static") / "index.html"
src = HTML.read_text(encoding="utf-8")

# 1. bar markup present with all four ids
for element_id in ("bottomBar", "bottomPrevBtn", "bottomPlayBtn", "bottomNextBtn", "bottomLabel"):
    assert f'id="{element_id}"' in src, f"missing #{element_id} in markup"

# 2. base rule hides bar on desktop, media query shows it on phones
base_rule = re.search(r"\.bottom-bar\s*\{\s*display:\s*none", src)
assert base_rule, "desktop base rule .bottom-bar { display: none } missing"
media = re.search(r"@media\s*\(max-width:\s*720px\)\s*\{", src)
assert media, "@media (max-width: 720px) block missing"
media_block = src[media.end():]
assert re.search(r"\.bottom-bar:not\(\[hidden\]\)\s*\{\s*display:\s*flex", media_block), (
    "mobile rule .bottom-bar:not([hidden]) { display: flex } missing"
)

# 3. toolbar duplicates hidden on mobile
for btn in ("#playBtn", "#prevBtn", "#nextBtn"):
    assert f".player {btn}" in media_block and "display: none" in media_block.split(f".player {btn}")[1][:120], (
        f"toolbar {btn} not hidden in mobile media query"
    )

# 4. stage gets bottom padding so content clears the bar
stage_pad = re.search(r"\.stage\s*\{[^}]*padding:[^;]*76px", media_block)
assert stage_pad, ".stage mobile padding must reserve space for the bottom bar"

# 5. JS/CSS balance: every $("id") referenced in the script exists in the HTML
script = src.split("<script>")[1]
used_ids = set(re.findall(r'\$\("([^"]+)"\)', script))
html_ids = set(re.findall(r'id="([^"]+)"', src))
missing = used_ids - html_ids
assert not missing, f"script references ids missing from markup: {sorted(missing)}"

# 6. bottom bar delegates to existing handlers — no new playback logic
for line in (
    '$("bottomPlayBtn").onclick = () => $("playBtn").click();',
    '$("bottomPrevBtn").onclick = () => $("prevBtn").click();',
    '$("bottomNextBtn").onclick = () => $("nextBtn").click();',
):
    assert line in src, f"missing delegation: {line}"
assert "function syncBottomBar()" in src, "syncBottomBar() missing"
assert src.count("syncBottomBar()") >= 6, "syncBottomBar not wired into open/update/stop/pause/delete"

# 7. show/hide mirrors the toolbar: bar hidden until a book is open
assert '$("bottomBar").hidden = !state.book;' in src, "bar visibility must follow state.book"

print("ALL B12 TESTS PASSED")
