# carols
Website with holiday carols for Troop 380

The site is served by GitHub Pages at https://sbb151.github.io/carols/.

## Printable songbook

`print.html` is a numbered, two-column lyric booklet for scouts without a phone
(linked from the bottom of the song list). It is generated from the song pages,
so after adding or editing a song, rebuild it from the repository root:

    python3 tools/build_print.py

Open `print.html` in a browser and print it (Letter, default margins).
`assets/songbook-qr.svg` is the QR code on its cover and points at the site.
