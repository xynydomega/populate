# B3 — Search ✅

**Feature:** Book Reader
**Completed:** 2026-12-22 (rebuilt — first attempt had wrong endpoint shape and no sentence jump)

## What was done
- **API:** `GET /api/books/{book_id}/search?q=<query>&limit=50` — case-insensitive sentence-level search within one book; 404 missing book, 400 if query < 2 chars
- **Response shape:** `{query, total, matches: [{chapter, sentence, title, snippet, page}]}`
- **Snippet:** ±60 chars around first hit, HTML-escaped, match wrapped in `<mark>`
- **UI:** 🔍 search box in toolbar (16px input so mobile doesn't zoom), debounced 400 ms + Enter/button
- **Results panel:** overlays reading area only (inside `.stage-area`, sidebar stays visible); full-width tappable rows ≥56 px (64 px on mobile): title + snippet + page badge
- **Jump on tap:** `jumpToMatch()` → `openChapter(chapter, sentence)` → `.para.match` highlight (accent bg) for 2.5 s
- **States:** empty query hides panel, no matches shows `No matches for "…"`, overflow shows `Showing X of Y matches`
- **Mobile-first:** `@media (max-width: 720px)` — search box flexes full width, bigger tap targets, 16 px body text

## Code
- `book-reader\app.py` — `search_in_book()` + `_html_escape()` (after `get_chapter`)
- `book-reader\static\index.html` — `doSearch()`, `renderSearchResults()`, `jumpToMatch()`; `state.searchHighlight`; `.para.match` in `renderStage()`; `.stage-area` / `.results-panel` / `.results-row` CSS; settings handlers (theme/font) preserved

## Verified
- `test_br08_search.py` — 9 assertions: shape, indices in range, case-insensitive, phrase, empty, limit, 400, 404, jump target valid → **ALL B3 TESTS PASSED**
- `test_br02_page_numbers.py` → **ALL B1 TESTS PASSED**
- `test_br03_save_resume.py` → **ALL B2 TESTS PASSED**

## Plan sheet:
`..\..\docs\1-book-reader\BR08-search_plan.md`

**Next component:** B4 — Font/theme/view upgrades (theme/font selects already in toolbar + localStorage persistence exist — audit before building)
