# B12 — Phone bottom-bar (P2)

**Part of:** Book Reader build sheet → B12 (P2 final)
**Date:** 2026-12-22
**Status:** pending

---

## Goal

Mobile reading controls in a fixed bottom bar; desktop unchanged.

---

## Changes

- `@media (max-width: 720px)`:
  - fixed bottom bar = ‹ prev · ▶ play · next › + current chapter/percent
  - hide those buttons in the top toolbar on mobile
  - `.stage` gets bottom padding so content clears the bar
- Desktop unchanged
- Bar reuses existing handlers — **no new logic**

---

## Tests

- B12: JS/CSS balance check (visual)
- Full regression: `run_tests.py` (updated with new suites)

---

## Order

1. Plan sheet + build sheet tick
2. CSS media query + bar markup (wire existing handlers)
3. Hide duplicate toolbar controls on mobile
4. Visual check + full regression
5. C.C log
