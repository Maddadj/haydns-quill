# Haydn's Quill

A D&D-style story game and Dungeon Master tool, built as a single-page app (`index.html`) that runs as a Claude artifact or as a plain web page.

Try it: https://maddadj.github.io/haydns-quill/

## What it does

- **AI storyteller** that keeps a chronicle of the saga (people, places, quests, consequences) and continues from it every turn
- **Solo or DM mode**, with companions who approve or disapprove of the party's choices, and camp scenes
- **Full character sheets**: abilities, saves, skills, weapons, armour class, spells and slots, features, inventory, coin, rests and level-up
- **Live tracker and combat tracker** for the whole party
- **Players' table**: players open the shared link on their own phones, see the revealed story, their sheet, the party, turn order and the map, and send actions to the DM
- **Loot generator** with one-of-a-kind relics or the SRD 5.2 magic item list
- **Map table**: AI-charted realms, random realms and dungeons, hand painting, or a photo of your own map, with a party token and trail
- **Painted scene art** for each story moment, lore generators, a guide and a walkthrough bot (Wisp)
- **Import and backup**: paste a story from anywhere and continue it, or save and restore every tale

## Art

The home scene (`hero.jpg`) and the d20 (`d20.webp`) are 3D renders made in Blender 5 with the scripts in `art/` (`scene.py` builds and renders the scene with Cycles, `post.py` adds glow and exports).

## Running it

The app is meant to be opened inside Claude as an artifact. The storyteller, saving to your account, photo maps, backups to file and the players' table all use capabilities Claude provides to the page (`sample`, `db`, `user`, `assets`, `downloads`, `room`, `tts`).

Opened as a plain web page (the link above), the AI parts are off, but everything else works: sheets, dice, combat and live tracker, loot rolls, random maps and the quick lore tables. Data stays in that browser.

**Playing together on the web version:** the Dungeon Master opens a tale in The Tale tab and taps *Open the table to players* to get a table code, a join link and a QR code. Players open the same page, tap *Join a game* and enter the code. Messages are relayed through free public MQTT brokers (shiftr.io, Eclipse, EMQX and HiveMQ; it uses whichever it can reach), so it works on any network; the DM keeps their page open while playing. Anyone who learned a table code could look in on that table, so close the table when the session ends.

## Notes

- No build step: `index.html` plus two images. Fonts load from Google Fonts, the QR code library from cdnjs and MQTT.js from cdnjs.
- Rules terms and classic magic item names come from the System Reference Document 5.2 by Wizards of the Coast, used under CC-BY-4.0. Not affiliated with Wizards of the Coast.
