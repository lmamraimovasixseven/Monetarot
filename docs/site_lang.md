# Language switch (D65)

The static site can be read in English, Russian and Kazakh (Cyrillic). Simplified Chinese was removed on the owner's
decision of 2026-12-07 (D84); a Chinese choice stored by an earlier visit opens the page in English. English is the default and the
only language without JavaScript; it is the authoritative text. D65 supersedes the English-only rule of D41 for the
reader's screen. The written files are still English outside the language dictionaries, and the D41 checks still fail on
any other Cyrillic or Chinese text (see Checks).

**The translations were produced by an AI assistant (Claude) and were not reviewed by a native speaker; the English text
is authoritative.** The footer of every page says so in the chosen language, and `docs/ai_use.md` records it.

## What is translated

**Every page but the home page (D82):** the whole `<body>` is translated: text, tables, captions, chart labels, the
`aria-label`, `title`, `alt`, `placeholder` and tooltip text, and the document title. No page carries the English-only
banner any more (`BANNER_PAGES` is empty). Russian data titles and navigation paths of the NBK sources are given in
their original Russian wording (docs/facts_to_fill.csv); English quotations of sources stay in English after a lead-in
(«Цитата:», «Дәйексөз:»), and English source titles stay quoted.

**Home page (D85):** the whole body, like every other page, including the text app.js writes after load (the
cost-ratio sentence, the date-slider readout, the tooltips of the probability rows, the overlay caption and the what-if
band). This fits because the Russian and Kazakh dictionaries left the page (see "Delivery" below): the English view stays
within the budget of config/site_budget.json, and each language view (page, style.css, app.js and its language file)
within `language_view_limit_bytes`, the hard limit of the home page. `site/build_report.json` reports both
(`index_bytes_with_assets`, `index_bytes_by_language`); `outputs/i18n_audit.md` repeats the largest language view.

The selectors are `SCOPE_BODY`, `SCOPE_HOME`, `SCOPE_BY_PAGE`, `SKIP_IDS`, `SKIP_CLASSES` and `SKIP_TAGS` in
`src/site_lang.py`; an element with `translate="no"` is kept verbatim.

**Latin words allowed in a translation (D83):** one allowlist, `site_lang.latin_residue`: the product name, the English
term in brackets after its translation, model, test and estimator names, software and command names, ISO currency codes,
the team's names, cited authors, symbols, web addresses, paths, file, site and code names, series codes, hashes, quoted
source titles and citations. `python run.py i18n-audit` opens every page in every language in a local Chrome and writes
`outputs/i18n_audit.md`; `tests/test_site_i18n_audit.py` repeats that audit and writes the allowlist out.

**Never translated:**
- numbers, ISO dates and units such as `%` and `pp`;
- file names, series identifiers, model names such as RMSE, HC0 and RPS, and the quoted titles of sources.

Every digit on screen is the same in every language.

**Number and date formats (D86):** Russian and Kazakh write "53,2 %" (decimal comma, no-break space before %) and
group thousands with a no-break space; dates are "22 января 2027" and "2027 жылғы 22 қаңтар". app.js formats the
English digits (UI "num", "date", "months"), including the numbers that the page code writes again when the language
changes (the Scenario lab, the slider readouts).

**Statistical terms** keep the English term in brackets at its first use on a page, for example
"отложенная выборка (holdout)". The term is marked `[[holdout]]` in the translation.

## How it works

1. **Build.** `python run.py site` writes each page as before, then `site_lang.localize` adds two things.
   - **The switch.** Three buttons in the header: `EN`, `RU`, `KK`. Each has its own name as `aria-label` and `title`
     (English, Русский, Қазақша) and a `lang` attribute. The switch starts hidden.
   - **The English dictionary** (selectors, attribute names, the names of the language files and the notice for a
     failed load) in `<script type="application/json" id="i18n-en">` at the start of `<body>`.
   - **One language file per page and language** (D85): `site/lang/<page>.ru.js` and `site/lang/<page>.kk.js`. Each holds
     only `window.MONETAROT_I18N["ru"] = {…};` with that page's dictionary (`site_lang.lang_script`;
     `site_lang.read_lang_script` refuses anything else).

   No existing tag changes, and the English text is not copied into the dictionaries.
2. **Patterns.** The English pattern of an element is its own text with:
   - its child elements as `{s0}`, `{s1}` … (ledger numbers, links, glossary terms);
   - its dates as `{d0}` …;
   - its numbers as `{n0}` ….

   A translation is a pattern with the same placeholders. For example "Most likely the NBK holds: hold {s0}, cut {s1},
   hike {s2}." becomes "Скорее всего, НБК сохранит ставку: сохранение {s0}, снижение {s1}, повышение {s2}.".
3. **Keys.** The key of a pattern is a 32-bit FNV-1a hash of it plus its length (`key_of`; `langHash` in `app.js` computes
   the same). A data update changes numbers, not patterns, so translations keep working.
4. **In the browser** (the D65 block of `src/site_assets/app.js`):
   - The script finds the elements in scope with the same selectors, which the English dictionary carries. It sets each
     element's `data-i18n` key (`data-i18n-at` for attributes) from its English pattern.
   - It swaps the text: child elements are moved, not copied, so ledger links keep working. The numbers and dates are
     read back from the English text, and dates are written in the chosen language.
   - English is restored from the original nodes.
   - Text that older page code writes later, such as "Read more", "Step 3 of 7" or the corridor what-if sentence, is
     translated when it appears if its pattern is in the dictionary (`DYNAMIC`, `DYNAMIC_BY_PAGE`).
   - The D63 and D64 blocks write their own strings through `T()` (`JS_TEXT`).
5. **Delivery (D85).** When the reader picks RU or KK (button or the kept choice), app.js adds a `<script src>` tag for
   that page's language file; a script tag, not `fetch`, so it works from `file://` and from GitHub Pages alike. The page
   stays English until the file has loaded, and then switches only if that language is still the one asked for. If the
   file cannot be loaded, the page stays English, the EN button stays pressed and a short notice in the chosen language
   (`LOAD_FAILED` in `src/site_lang_text.py`) appears at the top. Per-page files were chosen over one shared file per
   language: a shared file holds every page's strings and, measured at D85, pushed the home page's language view past
   `language_view_limit_bytes`, while per-page files keep it within; per-page files are larger in total over all pages
   (strings shared by several pages are repeated), but a reader only loads the file of the page they open. The site
   has no language in its URL or hash; the "keys" are the pattern keys of step 3, unchanged.
6. **The choice** is kept in `localStorage` (`monetarot-lang`) inside try/catch; with storage blocked, the switch works on
   the page. `<html lang>` becomes `en`, `ru` or `kk`. A kept choice the site does not offer opens English.
7. **Fonts.** No font files are added.
   - Russian uses system fonts with Cyrillic.
   - Kazakh uses Segoe UI or Roboto for headings and Times New Roman or PT Serif for text, because Arial Narrow and Georgia
     lack the Kazakh letters.
   - Long words wrap, so nothing overflows at 360 px.

## How to change a translation

- **Wording.** Edit `src/site_lang_text.py`: `TEXT` holds the English pattern and its Russian and Kazakh
  versions, `JS_TEXT` the strings of `T()`, and `UI` the banner, the disclosure, the date format and the month names.
- **A new or changed English sentence in scope** (a code change, or a data update that changes a generated sentence such as
  a chart title) stays English until it is translated.
  - `python run.py site` lists it under `untranslated` in `site/build_report.json`.
  - `python run.py site` prints it as a WARN line.
  - `tests/test_site_lang.py::test_no_wording_in_scope_is_left_without_a_translation` warns with the list
    (`UntranslatedWarning`). With `STRICT_I18N=1`, which CI sets for pull requests, it fails until the wording is added to
    `TEXT` (D70).
- **Mark** new AI translations as unreviewed in `docs/ai_use.md`.

## Checks

`tests/test_site_lang.py` checks:
- **Keys:** every key is in every language; no translation is empty; the digits and placeholders of every translation
  equal those of its English pattern.
- **Coverage:** nothing in scope is left untranslated.
- **Hash and expressions:** the browser hash equals the Python one; the number and date expressions of `app.js` equal
  those of `src/site_lang.py`.
- **English page:** each page with the switch and the dictionaries removed (`site_lang.strip`) is byte-identical to a build
  without translations (`site_build.build(..., translate=False)`).
- **Switch:** the switch starts hidden, names each language in itself and offers no Chinese (D84); a stored Chinese
  choice opens the page in English.
- **The D41 guard:** a page with Cyrillic or Chinese text outside the dictionaries fails `assert_english_outside_dictionaries`,
  which `python run.py site` runs on every page.
- **Browser run (1280 px and 360 px):**
  - every language on five pages;
  - `html lang`;
  - every digit unchanged and no placeholder left (D86: each translated element shows the same digits as its English
    one; the elements are compared as a multiset, because a translation may put its child elements in its own word
    order; back in English they must come back in order);
  - no English left (outside the allowlist) and no overflow;
  - the disclosure, and no banner;
  - the kept choice, the term shown once and the lab text following the language;
  - the keyboard, blocked storage, no JavaScript, and no console message.

`tests/test_site.py::test_site_is_english_without_cyrillic` and
`tests/test_site_interactivity.py::test_no_cyrillic_in_pages_assets_or_source_indexes` still fail on any Cyrillic text,
and also on any Chinese text (D84: none is offered), outside the dictionaries and the language names of the switch.

## Known limits

- **Older page code.** Text written by the older page code that is not in the dictionary stays English. This covers:
  - the source window of the ledger numbers;
  - the round-date messages and the countdown;
  - chart tooltips built from page text (they mix languages);
  - the sort buttons of data tables.
- **Screen-reader value of the date slider.** Its `aria-valuetext` ("<date>: score …, NBK decision …, …") is
  written by app.js in English and is not among the translated attributes, so a screen reader reads it in English in
  every language; the visible readout is translated.
- **Pipeline ring.** Its two-line node labels are translated one line at a time in the English word order, so the Russian
  "Evidence ledger" node reads "Доказательства (реестр)".
- **Kazakh dates** are written "2026 жылғы 4 желтоқсан" without a case ending; in running text a locative or genitive
  ending would be more natural.
