# IO Games site tools

Not published: GitHub Pages skips folders that start with an underscore.

- `build_game.py wordtangle|pemdash|meld`: rebuilds `<game>/index.html` from `_tools/<game>/template.html` and `puzzles.enc`.
- `codec.py`: decode a puzzles.enc to JSON for editing, and encode it back. Answers are lightly obfuscated, not secret.
- `wordtangle/gen.py`: finds word rectangles (needs `pip install wordfreq`). Clues are written by hand.
- `meld/gen.py`: generates Rummy Run hands (code name meld) with exactly one way to split them into sets and runs; aces high or low, no wrapping.
- `pemdash/gen.py`: generates order-of-operations puzzles with exactly one solution.
- `home/build.py`: builds the home page (`python3 _tools/home/build.py index.html`).
- `counter/Code.gs`: the Apps Script play counter (copy of what is deployed). When a game's queue grows, raise its number in GAMES there and redeploy a new version. It also serves each puzzle's results for the percentile panel.
- `after.js`: the panel under every finished puzzle (percentile and links to the other games), added by build_game.py.
- `crazypath/`: built but not yet published; publish with `python3 _tools/build_game.py crazypath` once the counter lists it.
- `pokerrows/`: built but not yet published. `gen.py` makes 3x3 and 4x4 grids with exactly one answer. Preview without the counter: `python3 _tools/build_game.py pokerrows /path/preview.html`.
- `nextinline/`: version 2 (patterns, bounces and bumps; four frames shown, draw the fifth). `gen.py` keeps version 1 puzzles 1 to 3 and writes the new ladder as #4 to #35.
- `scales/`: built. Every puzzle in these can always be finished (unlimited checks; score counts them).
- `assist/`: built but not yet published. Time-scored; hints add 10 seconds. `gen.py` checks every rink can be finished and that thin ice matters.
- Home page: daily puzzle tiles come from HOME_GAMES in `home/build.py`; a tile appears once its game page exists. `PREVIEW_ALL=1` shows every tile.

Puzzle ids are play order. The counter serves today's puzzle number per game and moves on overnight only if the current puzzle was played.

## Past puzzles (archive)
- Every live game page accepts `?p=<n>` to open an earlier puzzle (only puzzles before today's; anything else opens today's).
- Past puzzles are reported to the counter under their own number, so each one has a leaderboard. They never change the player's streak or stats, and never move the daily queue (the counter only advances when today's puzzle was played). No Apps Script change was needed.
- The "Past puzzles" list, the leaderboard and the "Play past puzzle" button live in `after.js`; the `?p=` handling, the past-puzzle banner and the streak guard are added by `build_game.py`.
- The home page shows a "Past puzzles" row with a link for each game that has any.

## Look: light and dark mode
- `theme.py` holds both color sets (light "puzzle box", dark "arcade"), the Archivo font face and the mode toggle. Every page follows the visitor's device setting until they tap the toggle, then remembers their choice on that device (`iogames-theme` in localStorage).
- `build_game.py` and `home/build.py` both call `theme.apply()`, so a rebuild picks up any color change in one place.
- Game templates use named colors (for example `--ok-bg` for a correct, locked square, `--btn` for the main button). Add new colors to both sets in `theme.py`.
- The font lives at `/fonts/archivo.woff2` (SIL Open Font License, `fonts/OFL.txt`), hosted on the site so no outside service is loaded.
- Home tile drawings are in `home/tileart.py`; tile colors per game are `TILE_COLORS` in `home/build.py`.
