# StayOut design

How the web front end looks and why. The values live in `app/globals.css` and the components; this page
explains them. Change both together.

## Idea

**A race poster and a timing screen.** Reading surfaces follow the device theme until the reader
chooses light or dark in the header. Light mode uses warm paper and black italic headlines.
Dark mode uses a charcoal canvas (`#0c0e12`), raised cards (`#191d24`), off-white type
(`#f5f6f8`), red display text (`#ff5748`) and brighter links (`#ff8375`). Keep white
button labels on darker fills in both modes. The question button turns red when valid.

Generic motorsport visuals only. **No F1 or FIA marks, logos, team liveries or the F1 typeface.**

## Light palette and shared colours

| Token | Value | Used for |
|---|---|---|
| `--bg` | `#f6f5f0` | page canvas |
| `--card` | `#fff` | question, cases and source cards |
| `--chip` | `#eeeee9` | article chips |
| `--fg` | `#141516` | headings and body text |
| `--muted` / `--faint` | `#53565b` / `#626467` | supporting text, hints and footer |
| `--line` / `--line-soft` | `#d2d2cc` / `#e3e3dd` | borders and row dividers |
| `--primary` | `#e62d1c` | primary actions, checkerboard rules and replay buttons |
| `--accent` / `--accent-tint` | `#ba2719` / `#ffebe6` | links and decision chips |
| `--flag` | `#ffd21f` | race control and replay captions |
| `--green` | `#079d55` | season dot |
| `--danger` | `#b81e12` | error messages |
| `--series-1..3` | `#38c6ff` `#ff8a1f` `#c77dff` | cars in replays and charts |

The Silverstone demo switches canvas, grid, shadow, controls and incident panel with the site.
Keep the asphalt, kerbs, cars and yellow turn marker consistent. In light mode, use dark ochre
for the race control label on the warm panel.

Replays and race charts override both palettes locally with a `#101319` canvas, white text,
`#b8bfc9` supporting text and `#2bd97c` throttle bars.

## Type

| Font | Variable / class | For |
|---|---|---|
| Barlow Condensed 600–800, italic | `font-display` | the hero headline, the question title, the Ask button, the wordmark |
| JetBrains Mono | `font-mono` | labels (uppercase, `tracking-widest`, `text-xs`), refs, chips, numbers, telemetry |
| Inter | `font-sans` (default) | everything you read: the verdict, cases, explanations |

## Atmosphere

- **Checkerboard** beside the hero label and report label, repeated in red beside section headings.
- **Telemetry grid** behind the circuit and replay maps.
- **Start lights** (`.lights`, `components/start-lights.tsx`): five reds light one by one while an answer
  loads, with status lines underneath. They replace any spinner.
- **Track map** (`components/track-canvas.tsx`, landing only): an SVG projection of the British GP
  outline with raised kerbs and animated demo laps. Each car leaves a tapered trail in its
  own colour that fades along the circuit. Drag or use the arrows to rotate, switch between
  overhead and angled views, or pause playback. Reduced motion starts paused. The yellow Turn 6 pin
  jumps to the decision below. The cars illustrate the circuit and do not represent incident telemetry.
- **Motion**: answers and the loader `rise` in (0.5 s). Both turn off under `prefers-reduced-motion`.
  Use 150–240 ms for count, label, menu, theme, result and copy feedback. Show the actual
  count throughout. Skeleton rows pulse while loading. Reduced motion keeps them static
  and shows each control’s final state immediately.

## Logo

**The mark** (`components/logo-mark.tsx`, `app/icon.svg`) is a continuous italic S.
Two red checks finish its lower stroke and echo the chequered flag on the landing page.

- Use `#fffaf1` for the S, `#ff3028` for the checks and `#121316` for the tile.
- Keep the silhouette legible at 16 × 16 without outlines or extra detail.
- **Lockup**: the mark, then the "Stay**Out**" wordmark in Barlow Condensed 800 italic, the mark about the
  cap height plus a bit (28 px next to `text-2xl`), a 10 px gap. In the header the tile gets a 1 px `--line`
  ring so it doesn't sink into the canvas.
- Files (App Router metadata conventions, `app/`): `icon.svg` (browsers), `favicon.ico` (16/32/48 PNGs,
  older browsers), `apple-icon.png` (180 px, full-bleed square, iOS rounds it). The PNG and ICO sizes are
  rendered from `icon.svg` with sharp; redraw all three and the component together.
- The link preview shows the lockup at 52 px, centred.

## Page

1. Logo lockup (mark + "Stay**Out**", the second half red) and the "2026 season" live dot.
2. Hero: "WAS THAT A **PENALTY?**" and one sentence on what the site does.
3. Ask box, with three topic buttons that fill in an editable question ("Try").
4. On the landing only (no question asked, no `?q=`, `data-landing` on `AskPanel`):
   - **Track panel** (`components/track-panel.tsx`): the track map in a tall rounded panel, beside the hero from
     `lg`, under the ask box on phones. Below the circuit, a race-control message about a real decision on that
     circuit (British GP 71) with an outlined "Ask about it" link: outlined, because the Ask button is the one
     solid red action.
   - **How it works** (`components/how-it-works.tsx`): three expandable rows (Precedents, Penalties,
     Replays). Each opens an example question, a shortened verdict, links to the original FIA PDFs
     and an "Ask this question" action. The first row opens by default. The
     examples are real 2026 decisions; check them against the database when you change them. Replays are
     named here on purpose: they are available for individual decisions.
5. Start lights while waiting, then the answer card.
6. Footer: the model may be wrong, guidelines are not regulations, not affiliated, data sources.

**Wide screens.** Both pages use a 1240 px shell from 1024 px, with a single column up to
760 px on smaller screens. The landing page pairs the question form with Silverstone. In a report,
the question and counts span the page, with the ruling on the left and evidence on the right.
On small screens the ruling comes first. Edit question reopens the existing draft and New question
returns to the empty form.

## Decisions Explorer

The header links to `/decisions`. Six filters and a keyword search narrow the archive.
The URL carries the selected values and page. The desktop timing table stacks into rows on phones.
A report’s total links to all matches and each penalty count opens that subset.

Each ruling has a permanent page at `/decisions/<season>/<event>/<document number>`.
The left column shows the FIA wording. The right column holds the replay and expandable article references.
The page links to the original PDF, driver and event filters, and similar rulings.

## Question report

`lib/blocks.ts` turns the model's plain lines into sections, cases and compact lists.

1. **Question and counts.** Questions longer than 115 characters use a smaller mixed-case title.
   When `matching` is available, the red total and dark penalty breakdown show the API counts for
   the entire scope, including multi-driver decisions.
2. **Incident replay** in the evidence column for answers citing **1–2 decisions** (`FEW`) with
   available telemetry. Broader answers keep replays with individual decisions. The controls adapt
   to the available panel width. Reduced motion starts paused. Estimated times are labelled.
3. **Verdict**: the first paragraph, larger and heavier. A paragraph with **more than 3 citations**
   (`INLINE_REFS`) shows the sentence clean and folds the chips into "▸ N sources".
4. **Section labels**: lines ending in ":" become bold subheadings.
5. **Cases**: each list line.
   - **Card** (lists of up to 4): red session tag (or `01`, `02` for numbered lists), who and where in
     bold, what happened, its sources, "Replay the incident".
   - **Row** (lists longer than 4, `COMPACT`): one line like a timing table; the decision chip and a
     "▶ Replay" button on the right (under the text on phones); the replay opens under its row.
   - **Total** (a line citing **more than 2 decisions**, `SINGLE`): "19 penalised collisions…" is a count, not
     an incident. The sentence gets the full width; its decisions fold into "▸ N decisions", each with its
     title and its own ▶ Replay. Never give a total one replay button.
   - An article cited right after "under" stays in the sentence as plain mono text ("under B1.8.5"); other
     citations move to the sources row.
6. **FIA sources**, folded (open when there are 3 or fewer decisions): every decision with its replay and
   race chart, then every article.
7. **Share**: Copy link and Post on X beneath the ruling.

## Chips

- **Decision**: red text on `--accent-tint`, `Canadian GP · 98 ↗`, links to the FIA PDF, full ref in the
  tooltip. Turns solid red on hover.
- **Article**: grey (`--chip`), `B1.8.5`, `ISC App L Ch IV 2d`, no link.
- **Replay button**: red outline, `▶ Replay`, solid red when open.

## Link preview

`app/og/route.tsx` draws the X / Open Graph card (1200 × 630): canvas `#08090b`, kerb on top, then centred: the
logo lockup, the question in quotes, a short yellow rule and the tagline. It uses the default font (no bundled
Barlow).

- **Everything sits in a centred 560 px column.** X shows the whole card, but chat apps (iMessage, WhatsApp,
  Signal) crop it to about a square around the centre: anything outside the middle 630 px is cut off.
- The question shrinks with its length (56 / 46 / 38 px) and is cut at 120 characters with "…"; the page title
  under the card still has all of it.

## When changing the design

- Keep the answer readable first: citations, refs and the "may contain mistakes" footer are not optional.
- Check a broad question ("all collision penalties in 2026") and a single-incident one, on desktop and at
  375 px wide.
- Lint, typecheck, `npm test` (`lib/blocks.test.mjs` covers the answer layout rules) and `npm run build`.

## Rulebook

Group section links under binding rules and non-binding guidance. Use the graphite selection
and red reference links in the index. Preserve case in article IDs and line breaks in the
source. Use flag yellow for non-binding guidance and a separate tinted area for AI explanations.
Citing rulings reuse the Decisions Explorer table.
Explain that article IDs work across sections and text searches stay in the selected section. Show a reference and two topic links below it
that change with the selected section.
Put the original FIA PDF link in the wording card footer with the first page number. Show
the decision table only for linked rulings. Use a short note for empty results.
Label split appendices as excerpts and link to the whole appendix above the text.
