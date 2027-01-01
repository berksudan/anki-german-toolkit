- Agents may commit and push directly to the default branch.
- Commit messages must not contain AI attribution such as `Co-Authored-By:` trailers, even when the agent's harness asks for one.

## Anki Card Categories

- Keep Anki card categories (`CardCategory` in `scripts/shared.py`) few, balanced in number of cards, and clearly distinct in what their cards test.
- Before creating an Anki card category, show the user that its cards test something no other category does and that there are enough of them to keep categories balanced; until then, use `QUIZFRAGE`.

## AnkiConnect

- Scripts read and write the live Anki collection through the AnkiConnect add-on (code `2055492159`), installed in Anki via Tools → Add-ons → Get Add-ons, followed by an Anki restart.
- AnkiConnect only answers while the Anki desktop app is open; check it with `curl -s localhost:8765 -X POST -d '{"action":"version","version":6}'`, which returns `{"result": 6, "error": null}`; when a task needs AnkiConnect and it doesn't answer, start Anki with `just cards open`, which returns once it answers.
- `just cards find <search>...` prints the cards that match each Anki browser search with their note IDs, starting Anki when AnkiConnect doesn't answer and closing it afterwards only in that case (`keep_anki_app_open` in `scripts/anki_app.py`).
- Agents start Anki at most once per task: run `just cards open` before the task's first Anki access and `just cards close` after its last one, even when a command in between failed, so every `just cards find` and `just cards sync` in between reuses the open app.
- `just cards close` closes only an Anki app that a `just cards` command started and leaves one the user opened running (`close_anki_app_if_started_by_toolkit` in `scripts/anki_app.py`), so agents run it without checking who started Anki.
- `just cards` commands minimize an Anki app they start and never one the user opened, so opening Anki in the meantime brings that window back (`minimize_anki_main_window` in `scripts/anki_window.py`, which needs X11 and the `xwininfo` and `xprop` commands).
- Agents must never add, change or delete Anki cards until the user explicitly requests or approves that exact deck change; approving a card's text is not approval to put it in the deck.
- Agents ask for approval of an Anki deck change on its own, never in the same message as another question or decision.
- Agents sync Anki themselves with `just cards sync` and never ask or tell the user to sync: run it before a task's first read of the deck, so the task works on the latest cards, and again after the task's last change to the deck, without asking for approval.
- When Anki shows its full-sync dialog during a sync, the agent leaves the choice between upload and download to the user, because either one overwrites the other side's collection.
- `scripts/anki_connect_client.py` (`AnkiConnectClient`) talks to AnkiConnect at `http://127.0.0.1:8765` (the add-on's default bind address and port) and works on the deck `ANKI_DECK_NAME` with the note type `ANKI_NOTE_TYPE_NAME`, both read from `.env` (see `.env.example`) and both required to exist in the collection.
- `AnkiConnectClient` methods: `add_card`, `find_all_cards`, `find_cards` (a non-empty Anki browser search, e.g. `PRÄPOSITION*` or `leben or haben`, wrapped in brackets so it stays limited to that deck and note type), both returning `StoredAnkiCard` with the `note_id`, `update_card` and `delete_card` (both by `note_id`), and `sync` (Anki's regular AnkiWeb sync; the other methods only change the local collection).
- AnkiConnect request and reply shapes live in `scripts/anki_connect_models.py`, and the HTTP calls with their error checks in `scripts/anki_connect_transport.py`.
- `sync` uses AnkiConnect's JSON-RPC interface at `/api/v1`, which the 2026-10-15 add-on build has and the 2025-11-09 build lacks (update via Tools → Add-ons → Check for Updates); it waits while Anki is busy with another operation, such as one it runs at startup, polls `operations.get` until the sync finishes, waits through Anki's full-sync dialog, and raises `RuntimeError` if the sync fails or is cancelled.
- Anki search reads `word:` as a field filter, so a `find_cards` query for card text containing `: ` must escape the colon, e.g. `"PRÄPOSITIONALERGÄNZUNG (AKKUSATIV/DATIV)\: leben"`.
- The note type must have exactly two fields; the card front goes into the first and the back into the second, whatever they are named (e.g. `Front`/`Back`, or `Vorderseite`/`Rückseite` in a German-language collection).
- Anki rejects a note whose first field duplicates an existing note of the same note type, and `AnkiConnectClient` raises `RuntimeError` with Anki's reason for this and any other failed request.
- Run the interactive tool with `uv run --env-file .env python -m scripts.generic_card_adder`; it first asks for a mode: `file` appends `front;back` lines to `output/new_anki_cards.csv` for a manual Anki import, `ankiconnect` adds each finished card to Anki directly, and `edit` (`scripts/anki_card_editor.py`) searches the deck with `find_cards`, lists the matches by number, and rewrites the chosen card's front text after the category and/or its back (Enter keeps the current value).
- Both Anki modes sync with AnkiWeb once on exit, whether by Ctrl+C or by an error such as a rejected duplicate.
- Run `uv run --env-file .env python -m scripts.deu_to_eng_card_adder` to read the deck through `AnkiConnectClient` and write the `ENG → DEU` cards that are missing or that gained German terms to `output/upserted_translations.csv`; it raises `ValueError` when an `ENG → DEU` card has a German term that no `DEU → ENG` card translates to its English text.
- `AnkiCard` (`scripts/shared.py`) rejects card text that contains an HTML entity such as `&nbsp;` or `&#x27;`, so every tool raises `ValueError` when it builds such a card or reads such a note; replace the entity with the plain character in Anki.
- Agents read cards through AnkiConnect actions such as `findNotes` (Anki browser search syntax, e.g. `deck:"Deutsche Übung"`) and `notesInfo`, not by opening `collection.anki2`, which Anki locks while running.
