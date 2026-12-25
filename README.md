# Haydn's Quill

A D&D-style story game and Dungeon Master tool, built as a single-page app (`index.html`) that runs as a Claude artifact.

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

## Running it

The app is meant to be opened inside Claude as an artifact. The storyteller, saving to your account, photo maps, backups to file and the players' table all use capabilities Claude provides to the page (`sample`, `db`, `user`, `assets`, `downloads`, `room`, `tts`).

Opened as a plain web page, only the offline parts work: dice, sheets, combat, loot rolls, random maps and the quick lore tables. Data then stays in that browser only.

## Notes

- One file, no build step. Fonts load from Google Fonts and the QR code library from cdnjs.
- Rules terms and classic magic item names come from the System Reference Document 5.2 by Wizards of the Coast, used under CC-BY-4.0. Not affiliated with Wizards of the Coast.
