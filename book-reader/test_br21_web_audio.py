"""BR21 fix: playback runs on the Web Audio API (AudioContext unlocked by the Play
click), so the browser's autoplay policy can no longer block sentence 2+."""

from pathlib import Path

html = (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")

# --- Web Audio playback path exists ---
assert "AudioContext" in html, "AudioContext missing"
assert "webkitAudioContext" in html, "Safari AudioContext fallback missing"
assert "decodeAudioData" in html, "decodeAudioData missing"
assert "createBufferSource" in html, "createBufferSource missing"
assert "function onSentenceEnded" in html, "onSentenceEnded missing"
assert "src.onended = onSentenceEnded" in html, "sentence-advance wiring missing"
assert ".resume()" in html, "ctx.resume() missing (gesture unlock)"
assert ".suspend()" in html, "ctx.suspend() missing (pause keeps position)"
assert "function stopSource" in html, "stopSource missing (switch/stop without advance)"
assert "await r.arrayBuffer()" in html, "TTS audio must be cached as ArrayBuffer"

# --- Stop/pause during the TTS fetch never starts audio ---
assert html.count("if (!state.playing) return") >= 2, "post-fetch playing guards missing"

# --- old HTMLAudioElement path is fully gone ---
assert '$("audio")' not in html, "old <audio> element usage remains"
assert "audio.play()" not in html, "audio.play() remains (autoplay-blocked path)"
assert "<audio" not in html, "<audio> element remains"
assert "audioUrl" not in html, "audioUrl state remains"
assert "revokeObjectURL" not in html, "object-URL cache cleanup remains (cache is ArrayBuffers now)"

# --- gesture unlock happens in the Play click handler ---
playbtn = html.split('$("playBtn").onclick')[1].split("};")[0]
assert "playCurrent()" in playbtn or "ctx.resume()" in playbtn, "Play click must start/resume audio"

print("BR21 WEB AUDIO FIX TESTS PASSED")
