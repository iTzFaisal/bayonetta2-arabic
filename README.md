# iTzFaisal-Arabic: Bayonetta 2 (Switch) in Arabic

An unofficial fan localization that replaces **English** with **العربية** in **Bayonetta 2**: cutscene subtitles,
menus, HUD verdicts, tutorials, item / weapon / accessory descriptions, the in-game lore files, and the enemy and
location name cards.

Title ID `01007960049A0000`, built for and tested with **v1.2.0** (update `01007960049A0800`, v131072). You need your
own copy of the game.

<div dir="rtl">

## بالعربية

**⬇️ [حمّل التعريب من صفحة الإصدارات](https://github.com/iTzFaisal/bayonetta2-arabic/releases/latest)**

تعريب غير رسمي للعبة **Bayonetta 2** على نينتندو سويتش، يحلّ محلّ اللغة الإنجليزية ويشمل:

- الترجمة النصية كاملة: 3,266 نصًا فريدًا (5,767 موضعًا) في المشاهد السينمائية والقوائم والشروحات وأوصاف الأسلحة والأدوات والإكسسوارات وكتب المعلومات.
- 323 صورة من صور اللعبة أُعيد رسمها بالعربية بأسلوب الأصل: عبارات الإنجاز في الواجهة (MEGATON، GIGATON، INFINITON...)، أسماء الميداليات، لافتات الصعوبة، رسائل النهاية، وبطاقات أسماء الملائكة والشياطين والأماكن.

**طريقة التثبيت على محاكي Eden:**

1. حمّل الملف `iTzFaisal-Arabic.zip` من [صفحة الإصدارات](https://github.com/iTzFaisal/bayonetta2-arabic/releases/latest) وفك ضغطه.
2. في Eden، انقر بالزر الأيمن على اللعبة واختر **Open Mod Data Location**.
3. الصق المجلد `iTzFaisal-Arabic` في المجلد الذي يُفتح.
4. شغّل اللعبة ولغة النظام هي **الإنجليزية** (الإعداد الافتراضي). اللعبة يجب أن تكون محدّثة إلى الإصدار **1.2.0**.

لإزالة التعريب، احذف المجلد. لا يعدّل التعريب أي ملف من ملفات اللعبة الأصلية.

</div>

## Install

**Eden and other yuzu-based emulators:**

1. Download `iTzFaisal-Arabic.zip` from the [releases page](https://github.com/iTzFaisal/bayonetta2-arabic/releases/latest) and extract it.
2. Right-click Bayonetta 2 in the game list and choose **Open Mod Data Location**.
3. Paste the whole `iTzFaisal-Arabic` folder into the folder that opens.
4. Start the game with the system language set to **English** and the game updated to **v1.2.0** (update `01007960049A0800`). The voices are not changed.

**Ryujinx:** right-click the game → **Open Mods Directory** and paste the `iTzFaisal-Arabic` folder there.

**Console (Atmosphère), untested:** copy `iTzFaisal-Arabic/romfs` to `sd:/atmosphere/contents/01007960049A0000/romfs` and set the system language to English.

To update, delete the old `iTzFaisal-Arabic` folder before pasting the new one. To uninstall, delete the folder.

## What is in the mod

The mod is a single file, `romfs/data005.cpk`. In Bayonetta 2 the update content lives in a CPK archive that overrides
the base archives, and loose RomFS files do not work (the game hangs on LOADING), so the mod supplies its own
`data005.cpk` that contains **only the 317 files this project rebuilds** (222 text files, 95 image files). Every other
file is read from your own copy of the game.

## Status

- All text (3,266 unique strings in 222 `DAT` files) and 323 sprites in 95 files are translated.
- Checked in-game: title screen, main menu, Options, Load screen and difficulty banners, chapter select, autosave notice, prologue cutscenes and subtitles, HUD.
- **Not fully checked in-game:** later chapters, results screens, the shop, and the name cards in the Gallery. Every sprite was checked against the original offline, but not each one on screen. Some cutscene lines were translated without seeing the scene, so an occasional "you" may have the wrong gender.
- Left in English: the BAYONETTA 2 logo, the "THE WORLD OF BAYONETTA 2" gallery title, the copyright line, staff credits and role names, the concept-art gallery pages (headings and handwritten notes), decorative text in the game's fantasy script, and a few tiny texts drawn with the game's system font ("PLEASE WAIT", "Store Manager", "DEMO"). Screens are not mirrored.

Found a mistake? Open an issue with a screenshot.

## Build from source

Requires [uv](https://docs.astral.sh/uv/) and your own copy of the game (base NSP + v1.2.0 update NSP). Developed on
Windows; the commands below work in Git Bash.

```sh
export PYTHONUTF8=1
uv sync
# 1. dump the base + update CPKs of your copy (needs prod.keys in your emulator's keys folder)
uv run tools/romfs_dump.py --title-id 01007960049A0000 --nsp "path/to/base.nsp" --nsp "path/to/update.nsp" \
    --out work/romfs --grep '^data00[0-9]\.cpk$'
uv run tools/extract_cpk.py         # every *_us.dat from data000..data006 -> work/x
uv run tools/extract_text.py        # -> text/en.json + work/occ.json
# 2. build (about 20 seconds)
uv run tools/build_mod.py           # text + sprites + pack -> dist/iTzFaisal-Arabic/romfs/data005.cpk
uv run tools/build_mod.py release   # -> dist/iTzFaisal-Arabic.zip + .sha256
```

`build_mod.py` steps can be run one at a time: `text`, `sprites`, `pack`, `release`.
`uv run tools/catalog_ui.py` rebuilds the sprite catalog (`work/ui_catalog.json`, `work/sheets/`), and
`uv run tools/preview_sprites.py ui_hud1` makes before/after sheets of the redrawn sprites in `work/sprite_preview/`.

## Edit the translation

| What | Where |
|---|---|
| Subtitles, menus, descriptions | `text/ar_00..18.json` (id → Arabic; English is regenerated into `text/en.json`; `\n` = line break, `{b:N}` = button icon, `{x8006:1}`… = highlighted words) |
| Corrections | `text/fixups.json` (`replace` pairs for every string, or whole `id` replacements) |
| Names glossary | `text/glossary_names.json` |
| Style guide and glossary | `text/GUIDE.md` |
| Menu/game images | `text/ui/hud.json`, `text/ui/cards.json` (keys are sprite numbers in `work/ui_catalog.json`), overrides in `text/ui_fixups.json` |

After editing text, check with `uv run tools/check_ar.py text/ar_NN.json --tokens '\{[^{}]*\}'` (0 errors) and rebuild.
`text/ar_18.json` holds the 26 entries added to the extraction later (chapter titles and other strings drawn with the
big title font); keep it separate when re-splitting into chunks.

## How it works

- **Container:** the mod replaces the update archive `data005.cpk` with a rebuilt CRI CPK that holds only the files
  this mod changes. The game's CPK list (`data005`, `data000`–`data003`, `data006`) makes it read our files first and
  everything else from your base archives. The affected `DAT` containers are rebuilt with the game's own alignment
  rules; in the CPK table, new entries get CRC 0, which the game accepts.
- **Text (`DAT` + `.mcd` + `.wtp`/`.wta`):** each `DAT` holds one or more MCD message tables and a per-file glyph
  atlas (BC3 BNTX texture + sprite table). The engine draws text glyph by glyph, left to right, with no shaping: each
  Arabic line is shaped with HarfBuzz, rasterised as a whole, and cut at glyph boundaries into slices that become new
  glyphs/symbols in the paragraph's own font. Every slice is padded by half of the engine's fixed 12-unit glyph
  spacing (the engine advances by `width − 12 + kerning`), the atlas is repacked at the next power-of-two size, and
  multi-line paragraphs get transparent spacers so the lines are right-aligned. Colour codes for highlighted words
  (font-change pairs) are re-ordered to survive the right-to-left line reversal.
- **Images (`ui/`, `uisptex/`):** text baked into sprites is redrawn in the measured style of the original (fill and
  vertical gradient, outline, glow, cap height) and fitted to the same box. Sprites that sit on a plate or banner are
  erased (inpainted, or rebuilt from the banner's own pattern) before drawing. BC1/BC3 textures are re-encoded only
  in the blocks they touch; the ASTC name-card textures are rewritten as BC3.
- **Fonts:** Markazi Text for game text, El Messiri for UI sprites, Aref Ruqaa for the Gothic-style name lines.

## License

- Everything in this project (code in `tools/`, the Arabic translation and guides in `text/`): [CC BY-NC-SA 4.0](LICENSE) (Attribution-NonCommercial-ShareAlike 4.0 International), to the extent of the authors' own rights
- Fonts (`fonts/`): Markazi Text, El Messiri and Aref Ruqaa, SIL Open Font License 1.1 (license texts alongside)

Bayonetta 2 and its content belong to SEGA, PlatinumGames and their respective owners. This project is not
affiliated with or endorsed by them or Nintendo. This repository contains no game files or keys; please don't ask for
them. The release archive contains only the project's own rebuilt files (plus documentation and licenses).
