# Bayonetta 2 (Switch) Arabic mod

<!-- Project memory for future sessions. Keep it current: commands, data flow, what breaks. -->

Title `01007960049A0000`, game version **1.2.0** (update `01007960049A0800`, v131072). Replaces **English** (`*_us`
files) with Arabic: MCD text (menus, item/file descriptions, cutscene subtitles) with Arabic glyph slices in each
file's own atlas; later the baked-text sprites (`ui/`, `uisptex/`). Mod name `iTzFaisal-Arabic`. Follow
`text/GUIDE.md` for any text (carried over from `bayonetta-arabic`, extended for Bayonetta 2).
Reference project: `C:\Users\Faisal Alkheraiji\Projects\bayonetta-arabic` (Bayonetta 1; different text formats,
same studio, reused `artext.py`, `bntx.py`, `cpk.py`, `cpk_build.py`, fonts).

## Status (update as you go)
- Phase 1-3 done: dump, format tools, `text/en.json` (3,240 unique strings / 209k chars, 5,738 occurrences).
- Phase 4 done: title and the whole Options screen (fonts 8/13/15/20/21) render joined and clean in Eden. User
  kept the fonts (Markazi Text for MCD text, El Messiri for sprites).
- Phase 5 done: all 3,240 strings in `text/ar_00..17.json` (0 errors), names in `text/glossary_names.json`,
  late fixes in `text/fixups.json`. Speaker genders guessed in a few scenes (see translator notes: 2030/0022,
  6040, 7010, phf20_0004/0053): check in-game.
- Phase 6 done: `tools/build_mod.py` (222/223 DATs, ~15 s). Verified in Eden: title, wheel, Load, Options,
  difficulty, loading, prologue subtitles (right-aligned multi-line).
- Phase 7 done: 323 sprites redrawn in 95 files (`text/ui/hud.json` gameplay/HUD/medals/banners + `text/ui/cards.json`
  228 name-card sprites: gold/dark name, Gothic deco name in Aref Ruqaa, class lines). User agreed scope: gameplay
  + cards; logos (THE WORLD OF BAYONETTA 2), credits, copyright, concept-art gallery pages, fantasy script stay.
  Eden check: Load slot banner "عادي" clean; wheel/Load/autosave OK. Still to eyeball in play: HUD verdicts,
  MISSION FAILED, ending, medal names, shop "HOT!"/Gates of Hell, name cards in the Gallery.
- Font 23 (big title font: chapter titles in `mmCTT000`, "PRESENT DAY", "Results"...) was wrongly skipped as a
  system font; now extracted: 26 new ids appended (chunk_18/ar_18), chapter select verified in Eden ("عالم الفوضى").
  Font 0 ("PLEASE WAIT", "Store Manager", "DEMO") stays skipped: its glyphs are dark-on-white with alpha 255.
- Phase 8: user tested the mod: working.
- Phase 9 (release prep) done, NOT published yet:
  - `data005.cpk` in `dist/iTzFaisal-Arabic/romfs/` is now a **patch layer holding only our 317 files** (no other
    game files; `cpk_build.build(..., keep_old=False)`). Verified in Eden: title, wheel, Options all fine; the game
    falls back to its base CPKs. `work/mod/` (git/work ignored) keeps the test copy = original data005 + ours.
  - `build_mod.py release` -> `dist/iTzFaisal-Arabic.zip` (48 MiB; iTzFaisal-Arabic/ + licenses/) + `.sha256`.
    Zip extracted to an empty folder boots in Eden (md5 7cb330df60e97d4b83e4fc475faa36d9).
  - README.md (bilingual), REDDIT_POST.md, LICENSE = CC BY-NC-SA 4.0 (whole project; user's choice, no MIT),
    fonts OFLs.
  - tools/ cleaned (B1 leftovers removed); `tools/extract_cpk.py` rewritten for B2 (`_us.dat` -> work/x).
  - work/eden_test deleted (had copied keys).
- PUBLISHED: https://github.com/iTzFaisal/bayonetta2-arabic (public) and release v1.0
  (https://github.com/iTzFaisal/bayonetta2-arabic/releases/tag/v1.0) with iTzFaisal-Arabic.zip (sha256
  657921020e91c9711b716bb009781e53d9c348c21b8e563cbc26faceb3555bfb) + .sha256, on 2026-12-18.
  REDDIT_POST.md is the draft for the user to post.

## Running the tools
- Run from the repo root with `uv run` and `PYTHONUTF8=1`. Write scripts containing Arabic with a file tool, not
  shell heredocs.
```sh
uv run tools/romfs_dump.py --title-id 01007960049A0000 --nsp "D:/Switch Games/Roms/Bayonetta 2" --out work/romfs --grep '^data00[0-9]\.cpk$'
uv run work/ext.py '(_us\.dat$|^(mm|ui|core|uisptex)/[^_]+\.dat$|_es\.dat$)'   # CPK -> work/x (later data00X overrides)
uv run tools/mcd.py            # asserts every MCD rebuilds byte-identically (569/569)
uv run tools/extract_text.py   # -> text/en.json + work/occ.json
uv run tools/split_chunks.py text/en.json --max 12000 --names-key '^mm' --names-max 40   # -> text/chunk_00..17
uv run tools/check_ar.py text/ar_NN.json --tokens '\{[^{}]*\}'   # 0 errors before building
uv run tools/catalog_ui.py     # crop every US UI sprite, compare with other languages -> work/ui_catalog.json, work/sheets
uv run tools/build_mod.py      # text + sprites + pack -> dist/iTzFaisal-Arabic/romfs/data005.cpk (local test only)
uv run tools/preview_sprites.py ui_hud1   # before/after sheets -> work/sprite_preview/<filter>/
```

## Formats (tools/)
- `cpk.py` reader, `cpk_build.py` rebuilder (keeps per-file `CRC` column; new files get CRC 0, which the game
  accepts). TOC sorted case-insensitively.
- `dat.py`: PlatinumGames `DAT\0` container. `build()` keeps member order and shifts later members by multiples of
  0x2000 (alignment safe); unchanged input -> identical bytes (813/813).
- `mcd.py`: MCD messages (layout in its docstring). Text = u16 pairs (symbol index, i16 kerning); 0x8001 <font id>
  = space (width = font record field 1), 0x8003 N = button icon, 0x8000 = end of line. Paragraph = one font; item
  names repeat the text in 2-3 paragraphs with different fonts. Event names are cp932.
- `wtp.py`: writes a single BC3 BNTX of any size from the file's own BNTX (patches BRTI w/h/block height/size,
  BRTD and _RLT sizes) + the `.wta` size field. `bntx.py` decodes.
- `mcd_build.py`: shapes each Arabic line (HarfBuzz via `artext.py`), cuts it into slices at advance edges, adds
  slices as glyphs + symbols (font = paragraph font, char = U+E000+n), repacks the atlas (original glyphs + slices).
  Per-font cell/baseline/cap in `METRIC` (measured by `work/metrics.py`); glyph colour per row in `tools/grad.json`
  (`work/grad.py`).
- `extract_text.py`: ids `<dat stem>/<EVENT_NAME>[#para][@msg]`; identical English shares the first id.

## Data flow
- `work/romfs/*.cpk` (dump) -> `work/x` (extracted DATs) -> `text/en.json` -> `text/chunk_NN.json` ->
  `text/ar_NN.json` (+ `text/fixups.json`) -> `work/out/romfs/**.dat` -> packed into `data005.cpk` -> `dist/`.
- Edit `text/` or `tools/`, never `work/out` or `dist/`.
- `work/`, `text/en.json`, `text/chunk_*.json` are game content: git-ignored, never committed or published.

## Easy to break
- **Loose RomFS files do NOT work in Bayonetta 2** (unlike Bayonetta 1): any loose `mm/*.dat`, even byte-identical
  to the original, hangs the boot on LOADING; a whole loose `mm/` folder crashed Eden. A loose unrelated file is
  harmless. The game binds a fixed CPK list (`data005, data000, 001, 002, 003, data006` in main's strings; paths
  like `Mm\mm%s%03x.dat`); `data005.cpk` (update content) overrides base files. So the mod replaces
  `data005.cpk` with a rebuilt one. That CPK contains original game files (KO/SC/TC menus etc.), so it can't be
  published as-is: distribution must be a patch/installer built from the user's own dump, or a data005 holding only
  our files plus what English play needs (decide in phase 9; see the skill's distribution-installer.md).
- The engine assumes **symbol i uses glyph i** (true in every original MCD); it ignores the symbol's glyph field.
  `mcd_build` reorders glyphs to match the sorted symbol table. Breaking this shows wrong Latin letters.
- Symbols are sorted by (font id, char) like the originals; text units are remapped after sorting.
- **Glyph advance = glyph width - 12 + kerning** for every font (`core/coreui.dat` `msgcomn.mst`: 30 fonts x
  (12,12,12)). Unpadded slices overlap 12 units each (crushed text). `mcd_build` pads every slice 6 px per side
  (2 px of real neighbour pixels against bilinear seams, rest transparent) and writes kerning 0. Kerning units are
  not plain pixels, so don't calibrate with kerning.
- Transparent atlas pixels must have RGB 0: grey under alpha 0 showed as a solid box on the title screen.
- Some screens add their own letter spacing (title wheel fonts 1/2, "NO DATA"): `mcd_build` therefore draws each
  run of text between icons as ONE slice (max `MAXW` 1000 texels). Many atlases become 2048x2048, two 4096x2048
  (mmTIT001, mmSUB035): fine so far in Eden.
- The engine left-aligns a paragraph's lines: `mcd_build.right_align` prepends a transparent spacer to shorter
  lines. Paragraphs pick a translation by English text; system-font paragraphs (font 0...) are skipped with the
  extractor's `wanted()` filter. DATs can hold several MCDs (mmSHOPIN, mmCHASEL): paired with .wtp/.wta by stem.
- Highlight codes `{x8008:65535}{x8006:1}`...`{x8007:32778}` are read left to right by the engine; since lines are
  reversed, `mcd_build.swap_highlights` swaps open/close groups before reversal. Keep it if you touch the composer.
- Case: the CPK holds both `mm/mmOPT000_us.dat` (data000) and `mm/mmopt000_us.dat` (data005, newer). On Windows
  `work/x` keeps one name with data005's content; `cpk_build` matches names case-insensitively.
- UI sprites: catalog numbers (`work/ui_catalog.json`) are the keys of `text/ui/*.json`; a translation applies to every
  sprite with the same pixel hash (`dup`). `cls=diff` = pixels differ from some other language; `same`/`allsame` may
  still hold English art (checked by eye; unused test sprites 1925-1951 in ui_test are skipped).
  `mixed` = text on a plate: box `[x0,y0,x1,y1]` in the sprite is inpainted, `erase: tile` rebuilds a patterned banner
  from mirrored tiles of the clean strip left of the box; boxes in transparent sprites are just cleared.
  `*_deco` sprites use Aref Ruqaa (`fonts/ArefRuqaa.ttf`); others El Messiri. ASTC uisptex textures (BC3 rewrite: fmt
  field patched to 0x1c01, `wtp.make(check_fmt=False)`); BC1/BC3/RGBA8 textures re-encoded only on touched blocks.
  Texture decode supports all ASTC block sizes now.
- Translations are keyed by `en.json` ids. `extract_text.py` now keeps existing ids (texts already in `en.json`
  keep their id; new texts are appended at the end), so re-running it after widening the filter is safe. Never
  reorder or re-chunk existing ids.
- Keep Arabic in logical order in JSON; the builder shapes and reverses. Don't pre-shape, and don't add RLM/LRM or
  kashida.

## Testing in the emulator
- Isolated Eden only (`work/eden_test`, made by `work/mkeden.py`). Never automate the user's own Eden profile.
- Deploy: `uv run work/deploy.py --title-id 01007960049A0000 --mod work/mod/iTzFaisal-Arabic --game "D:/Switch Games/Roms/Bayonetta 2/Bayonetta™ 2 [01007960049A0000][v0].nsp" --wait 60`
  (the v1.2 update next to it is applied automatically); drive with `work/ctl.py`, screenshots in `work/shots/`.
  Boot to the attract movie takes ~60 s. The image reader sometimes reports a fresh screenshot as missing for a few
  seconds; read it again.
- `work/eden_test` holds copied keys: delete it when finished.
