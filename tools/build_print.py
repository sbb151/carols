#!/usr/bin/env python3
"""Build print.html, a printable lyric booklet, from the songbook pages.

Run from the repository root after adding or editing a song:

    python3 tools/build_print.py

Songs appear in the same order as the list on index.html and are numbered,
so a leader can call out "song 12" to everyone holding a paper copy.
A chorus is printed in full the first time and as a short cue after that,
and a verse that repeats an earlier one is printed as a cue too.
"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_URL = "sbb151.github.io/carols"


def text_of(fragment):
    fragment = re.sub(r"<[^>]+>", "", fragment)
    return html.unescape(fragment).strip()


def read_song(path):
    page = path.read_text(encoding="utf-8")
    title = text_of(re.search(r"<h1>(.*?)</h1>", page, re.S).group(1))
    lyrics = re.search(r'<div class="lyrics" id="lyrics">(.*?)\n        </div>\n        <nav', page, re.S).group(1)
    blocks = [(kind, "\n".join(line.strip() for line in text_of(body).splitlines()))
              for kind, body in re.findall(r'<div class="(verse|chorus)">\s*<p>(.*?)</p>\s*</div>', lyrics, re.S)]
    footer = re.search(r'<footer class="song-footer">.*?<p>(.*?)</p>', page, re.S).group(1)
    credit = " · ".join(part for part in (text_of(p) for p in footer.split("|")) if part and part != "Troop 380")
    return title, blocks, credit


def lines_html(text):
    return "".join(f'<span class="line">{html.escape(line)}</span>' for line in text.splitlines())


def render_blocks(blocks):
    """Number the verses, print the chorus once, and turn repeats into cues."""
    out, seen, verse_no, chorus_text = [], {}, 0, None
    i = 0
    while i < len(blocks):
        kind, text = blocks[i]
        if kind == "chorus":
            if chorus_text is None or text != chorus_text:
                if chorus_text is None:
                    label = "Chorus"
                elif i == len(blocks) - 1:
                    label = "Last chorus"
                else:
                    label = "Chorus (adds a line)" if text.endswith(chorus_text) else "Chorus (new words)"
                chorus_text = chorus_text or text
                out.append(f'<div class="chorus"><span class="label">{label}</span>{lines_html(text)}</div>')
            else:
                out.append('<p class="cue">Chorus</p>')
            i += 1
            continue
        if text in seen:
            # Gather a run of repeated blocks into one cue.
            first = seen[text]
            j = i
            while j < len(blocks) and (blocks[j][1] in seen or blocks[j][0] == "chorus"):
                j += 1
            ends_with_chorus = blocks[j - 1][0] == "chorus"
            repeated_verses = sum(1 for k in range(i, j) if blocks[k][0] == "verse")
            if repeated_verses == 1:
                cue = f"Repeat verse {first}"
            else:
                cue = f"Repeat from verse {first}"
            if ends_with_chorus and repeated_verses == 1:
                cue += " and chorus"
            out.append(f'<p class="cue">{cue}</p>')
            i = j
            continue
        verse_no += 1
        seen[text] = verse_no
        out.append(f'<div class="verse"><span class="num">{verse_no}</span>{lines_html(text)}</div>')
        i += 1
    if verse_no == 1:  # A one-verse song needs no number.
        out = [b.replace('<span class="num">1</span>', "") for b in out]
    return "\n".join(out)


ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth",
            "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"]


def render_twelve_days(blocks):
    """Print the cumulative song compactly: the pattern, then the gift list."""
    last = blocks[-1][1].splitlines()
    gifts = [g.rstrip(",.!") for g in last[2:]]
    gifts[-1] = re.sub(r"^and ", "", gifts[-1], flags=re.I)
    intro = lines_html("On the first day of Christmas\nmy true love sent to me\nA partridge in a pear tree.")
    rows = "".join(f"<li><span class=\"day\">{ORDINALS[11 - n]}</span>{html.escape(g)}</li>"
                   for n, g in enumerate(gifts[:-1]))
    return (f'<div class="verse">{intro}</div>'
            '<div class="keep"><p class="cue">Each day, add the next gift and count back down:</p>'
            f'<ol class="gifts">{rows}<li><span class="day">first</span>A partridge in a pear tree</li></ol></div>')


def main():
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    slugs = re.findall(r'<li><a href="songs/([^"]+)\.html">', index)
    songs = [(slug, *read_song(ROOT / "songs" / f"{slug}.html")) for slug in slugs]

    contents = "\n".join(f'<li><span class="n">{n}</span>{html.escape(title)}</li>'
                         for n, (_, title, _, _) in enumerate(songs, 1))
    sheets = []
    for n, (slug, title, blocks, credit) in enumerate(songs, 1):
        body = render_twelve_days(blocks) if slug == "the-twelve-days-of-christmas" else render_blocks(blocks)
        sheets.append(f'''<article class="song" id="{slug}">
<header><h2><span class="n">{n}</span>{html.escape(title)}</h2><p class="credit">{html.escape(credit)}</p></header>
{body}
</article>''')

    page = TEMPLATE.format(count=len(songs), contents=contents, songs="\n".join(sheets), url=SITE_URL)
    (ROOT / "print.html").write_text(page, encoding="utf-8")
    print(f"Wrote print.html with {len(songs)} songs")


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Printable Songbook · Troop 380 Christmas Carols</title>
<!-- Generated by tools/build_print.py from the song pages. Edit the songs, then rebuild. -->
<style>
@font-face {{ font-family: "DM Sans"; src: url("assets/fonts/dm-sans-normal.woff2") format("woff2"); font-weight: 400 700; }}
@font-face {{ font-family: "DM Serif Text"; src: url("assets/fonts/dm-serif-text-normal.woff2") format("woff2"); }}
@font-face {{ font-family: "DM Serif Text"; src: url("assets/fonts/dm-serif-text-italic.woff2") format("woff2"); font-style: italic; }}
@page {{ size: letter; margin: .5in .55in .6in; }}
:root {{ --ink: #111827; --midnight: #192755; --cranberry: #a91e41; --rule: #9aa6bb; --muted: #4b5563; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0; color: var(--ink); font: 11pt/1.3 "DM Sans", system-ui, sans-serif; background: #e7ebf3; }}
.sheet {{ width: 8.5in; margin: 1.5rem auto; padding: .5in .55in .6in; background: #fff; box-shadow: 0 2px 18px rgb(0 0 0 / .15); }}
.screen-note {{ max-width: 8.5in; margin: 1.25rem auto 0; padding: 0 .25rem; display: flex; gap: 1rem; align-items: center; justify-content: space-between; font-size: .95rem; }}
.screen-note a {{ color: var(--midnight); }}
.screen-note button {{ font: inherit; font-weight: 700; padding: .6rem 1.2rem; border: 0; border-radius: 999px; background: var(--cranberry); color: #fff; cursor: pointer; }}
.cover {{ display: grid; grid-template-columns: 1fr auto; gap: .2in; align-items: center; padding-bottom: .14in; border-bottom: 2.5pt solid var(--cranberry); }}
.imprint {{ margin: 0; color: var(--cranberry); font-size: 9pt; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; }}
h1 {{ margin: .02in 0 .04in; font: 400 30pt/1 "DM Serif Text", Georgia, serif; color: var(--midnight); letter-spacing: -.01em; }}
h1 em {{ color: var(--cranberry); }}
.lede {{ margin: 0; color: var(--muted); font-size: 10pt; max-width: 4.6in; }}
.qr {{ display: grid; justify-items: center; gap: 3pt; font-size: 8.5pt; color: var(--muted); text-align: center; }}
.qr img {{ width: .95in; height: .95in; }}
.contents {{ margin: .16in 0 .1in; }}
.contents h2 {{ margin: 0 0 .06in; font: 700 9pt/1 "DM Sans", sans-serif; letter-spacing: .14em; text-transform: uppercase; color: var(--midnight); }}
.contents ol {{ margin: 0; padding: 0; list-style: none; columns: 3; column-gap: .25in; font-size: 10pt; line-height: 1.45; }}
.contents li {{ break-inside: avoid; display: flex; gap: .45em; }}
.n {{ display: inline-block; min-width: 1.6em; font-weight: 700; color: var(--cranberry); font-variant-numeric: tabular-nums; }}
.songs {{ columns: 2; column-gap: .38in; column-rule: .75pt solid #d6dbe5; padding-top: .14in; border-top: .75pt solid var(--rule); }}
.song {{ margin: 0 0 .2in; }}
.song header {{ margin: 0 0 .07in; break-inside: avoid; break-after: avoid; }}
.song h2 {{ display: flex; align-items: baseline; gap: .2em; margin: 0; font: 400 15pt/1.1 "DM Serif Text", Georgia, serif; color: var(--midnight); break-after: avoid; }}
.song h2 .n {{ font: 700 11pt "DM Sans", sans-serif; min-width: 1.75em; }}
.verse, .chorus {{ position: relative; margin: 0 0 .075in; padding-left: 1.75em; break-inside: avoid; }}
.line {{ display: block; padding-left: 1em; text-indent: -1em; }}
.verse .num {{ position: absolute; left: 0; top: 0; font-size: 9pt; font-weight: 700; color: var(--muted); }}
.chorus {{ margin-left: .1em; padding: .03in 0 .03in calc(1.75em - 3pt); border-left: 3pt solid var(--cranberry); font-style: italic; }}
.chorus .label, .cue {{ display: block; font: 700 8pt/1.3 "DM Sans", sans-serif; letter-spacing: .1em; text-transform: uppercase; color: var(--cranberry); font-style: normal; }}
.cue {{ margin: 0 0 .075in 1.75em; break-before: avoid; }}
.keep {{ break-inside: avoid; }}
.gifts {{ margin: 0 0 .075in 1.75em; padding: 0; list-style: none; break-inside: avoid; }}
.gifts li {{ display: flex; gap: .5em; }}
.gifts .day {{ min-width: 5.6em; color: var(--muted); font-size: 9.5pt; }}
.credit {{ margin: .02in 0 0 2.15em; font-size: 8pt; color: var(--muted); }}
@media screen and (max-width: 8.8in) {{
  .sheet {{ width: auto; margin: 1rem .5rem; padding: 1.25rem; }}
  .songs {{ columns: 1; }}
  .contents ol {{ columns: 2; }}
}}
@media print {{
  body {{ background: none; }}
  .screen-note {{ display: none; }}
  .sheet {{ width: auto; margin: 0; padding: 0; box-shadow: none; }}
}}
</style>
</head>
<body>
<div class="screen-note">
  <a href="index.html">← Back to the song list</a>
  <button type="button" id="print-button">Print the songbook</button>
</div>
<main class="sheet">
  <header class="cover">
    <div>
      <p class="imprint">✦ Troop 380 Songbook</p>
      <h1>Christmas <em>Carols</em></h1>
      <p class="lede">{count} songs, numbered so the leader can call out a song by number. A chorus is printed once in full; after that, sing it wherever you see <strong>Chorus</strong>.</p>
    </div>
    <div class="qr">
      <img src="assets/songbook-qr.svg" alt="QR code linking to the songbook website">
      <span>Same songs on your phone:<br><strong>{url}</strong></span>
    </div>
  </header>
  <section class="contents" aria-label="Contents">
    <h2>Contents</h2>
    <ol>
{contents}
    </ol>
  </section>
  <section class="songs">
{songs}
  </section>
</main>
<script>document.getElementById("print-button").addEventListener("click", () => window.print());</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
