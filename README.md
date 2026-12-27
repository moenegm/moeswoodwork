# Moe's Woodwork

The website for moeswoodwork.com. Plain static pages, served from `docs/`.

## Run it

```bash
python3 build.py
python3 -m http.server 4173 --directory docs
```

Then open http://localhost:4173.

## Change things

- `settings.json` has the contact info, headline, colors, links, categories and cover photos.
- `booking` and `booking_note` in `settings.json` are the notice on the home and quote pages. Empty `booking` hides it.
- `deposit` is the line on the quote page and under prices. Empty hides it.
- In `settings.json`, each category has `sets`: the photos of one piece. The first one is the cover.
  A photo that is in no set gets its own tile.
- `named` in a category puts one design under its own heading. List the cover photo of each of its sets. Its `price` box shows under the heading. A category can have its own `price` too, and a `note` line.
- `price` has `from` (the big number, also on the category tiles), `for`, `options` (rows of name and price) and `note`. Leave out any part you don't need.
- `tags` puts a small label on a piece, like "Hardwood". Use the piece's cover photo name.
- `reviews.json` has the reviews and replies. To add one, copy an entry and edit it.
- Run `python3 build.py` after any change.
- New photos go in `docs/img/work/` as `name-07.jpg` (large) and `name-07-s.jpg` (small), with the size added to `tools/dims.json`.

## Logo

- The site uses two small copies: `docs/img/logo.png` (480 px) and `docs/img/icon.png` (180 px, the browser tab).

## Forms

The quote and review forms send to the address in `form_url`. New reviews arrive by email.
Nothing shows on the site until it is added to `reviews.json`.

## Controls

Click a cover to open that piece. Use the arrows, arrow keys, thumbnails or a swipe to move, and Esc to close.
