import argparse
import collections.abc
import enum
import typing

import pydantic

from scripts.anki_app import (
    close_anki_app_if_started_by_toolkit,
    keep_anki_app_open,
    start_anki_app_if_closed,
)
from scripts.anki_connect_client import AnkiConnectClient
from scripts.card_draft import DRAFT_CARD_CHECKS_DESCRIPTION, DraftCard
from scripts.shared import (
    CATEGORY_TO_FORMAT,
    NO_PLURAL,
    NO_PREPOSITION,
    TRANSLATION_SEPARATOR,
    AnkiCard,
    SuffixTag,
    SuffixTagLanguage,
)
from scripts.translation_suggestions import print_translation_suggestions


class _Command(enum.Enum):
    LIST = "list"
    BUILD = "build"
    FIND = "find"
    LOOKUP = "lookup"
    SYNC = "sync"
    OPEN = "open"
    CLOSE = "close"


def _print_suggestible_categories() -> None:
    print(f"Translation separator: {TRANSLATION_SEPARATOR!r}")
    print(f"{{OPTIONAL_PLURAL}} for a noun without a plural: {NO_PLURAL!r}")
    print(f"{{PREPOSITION}} for a case without a preposition: {NO_PREPOSITION!r}")
    for language in SuffixTagLanguage:
        tags = ", ".join(
            tag.value.text for tag in SuffixTag if tag.value.language is language
        )
        print(f"Suffix tags after the {language.value} term: {tags}")
    for category, card_format in CATEGORY_TO_FORMAT.items():
        print(f"{category}\t{card_format.template}\te.g. {card_format.example}")


def _print_validated_rows(*, drafts_json: str) -> None:
    drafts = pydantic.TypeAdapter(list[DraftCard]).validate_json(drafts_json)
    cards = [
        AnkiCard(front=f"{draft.category}: {draft.front}", back=draft.back)
        for draft in drafts
    ]
    for card in cards:
        print(f"{card.category}\t{card.front_without_category}\t{card.back}")


def _print_stored_cards(*, searches: collections.abc.Collection[str]) -> None:
    with keep_anki_app_open():
        anki_connect_client = AnkiConnectClient()
        for search in searches:
            stored_cards = anki_connect_client.find_cards(query=search)
            print(f"{search}: {len(stored_cards)} cards")
            for stored_card in stored_cards:
                print(
                    f"{stored_card.note_id}"
                    f"\t{stored_card.card.front}\t{stored_card.card.back}"
                )


def _sync_anki_collection() -> None:
    with keep_anki_app_open():
        AnkiConnectClient().sync()
    print("Synced with AnkiWeb")


def _open_anki_app() -> None:
    if start_anki_app_if_closed():
        print("Started the Anki app")
    else:
        print("The Anki app was already open")


def _close_anki_app() -> None:
    if close_anki_app_if_started_by_toolkit():
        print("Closed the Anki app")
    else:
        print("Nothing to close: no Anki app started by this tool is running")


def _dispatch_command_from_cli() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "`list`: print the translation separator, the no-plural value, "
            "the no-preposition value, "
            "the allowed `[…]` suffix tags by the language of the term they "
            "follow and the suggestible "
            "categories with their `front;back` format and an example card. "
            '`build JSON`: take a JSON list of {"category", "front", "back"}, '
            "shaped like each category's example, validate each card against "
            f"{DRAFT_CARD_CHECKS_DESCRIPTION}, and print it "
            "as a tab-separated spreadsheet row. "
            "`find SEARCH...`: print the cards of the Anki deck that match each "
            "Anki browser search as tab-separated note ID, front and back, "
            "starting the Anki app when it isn't running and closing it "
            "afterwards only in that case (needs the variables from `.env`). "
            "`lookup WORD...`: print a Markdown table of Azure dictionary "
            "translations per German word with part of speech, confidence, "
            "back-translations with their frequency counts and, when another "
            "German word is the most frequent back-translation, that word "
            "(needs the variables from `.env`). "
            "`sync`: sync the Anki collection with AnkiWeb, starting and "
            "closing the Anki app like `find` (needs the variables from `.env`). "
            "`open`: start the Anki app minimized when it isn't running and leave "
            "it open, so the `find` and `sync` calls after it reuse it. "
            "`close`: close the Anki app only when this tool started it."
        )
    )
    parser.add_argument("command", choices=[command.value for command in _Command])
    parser.add_argument("inputs", nargs="*")
    arguments = parser.parse_args()
    match _Command(arguments.command):
        case _Command.LIST:
            _print_suggestible_categories()
        case _Command.BUILD:
            (drafts_json,) = arguments.inputs
            _print_validated_rows(drafts_json=drafts_json)
        case _Command.FIND:
            _print_stored_cards(searches=arguments.inputs)
        case _Command.LOOKUP:
            print_translation_suggestions(german_words=arguments.inputs)
        case _Command.SYNC:
            _sync_anki_collection()
        case _Command.OPEN:
            _open_anki_app()
        case _Command.CLOSE:
            _close_anki_app()
        case unreachable:
            typing.assert_never(unreachable)


if __name__ == "__main__":
    _dispatch_command_from_cli()
