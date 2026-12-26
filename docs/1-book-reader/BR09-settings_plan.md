# B4 — Font / theme / view upgrades

**Part of:** Populate → Book Reader → C.B.C
**Mobile-first:** yes

---

## Goal

Settings that actually stick and actually work: theme, font size, font family, speed, voice — persisted to the server (survives browser clear) with localStorage as offline fallback.

---

## Gaps found in audit

1. **Light theme broken** — `.light` only sets body bg/text; panels, toolbar, sidebar, stage, `.para` colors are hardcoded dark
2. **Font size does nothing** — `.para { font-size: 17px }` overrides `body.style.fontSize`
3. **Settings never hit the server** — `PUT/GET /api/settings` exist, frontend uses localStorage only
4. **No font family picker** — `state.fontFamily` exists, no UI
5. **Voice not persisted**

---

## Plan

1. **CSS vars for theming** — move hardcoded colors into `:root` vars (`--panel`, `--panel2`, `--border`, `--para`, …); `.light` overrides the vars (one class flips whole app)
2. **Reading font size** — `.para { font-size: var(--read-size) }`; `applySettings()` sets `--read-size` on body
3. **Font family picker** — select in toolbar: System / Georgia (serif) / Palatino / Verdana
4. **Server sync** — boot: `GET /api/settings` → merge over localStorage defaults; change: write both localStorage + `PUT /api/settings`. Persist `{theme, fontFamily, fontSize, speed, voice}`
5. **Tests** — `test_br09_settings.py`: PUT roundtrip, GET defaults, invalid JSON fallback, voice included

---

## Order

1. Plan sheet + build sheet tick
2. CSS vars + light theme
3. `--read-size` + font family picker
4. Server sync in `applySettings` / boot
5. `test_br09_settings.py` + run all suites
6. C.C log
