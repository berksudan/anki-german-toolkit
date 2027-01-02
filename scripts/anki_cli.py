import argparse
import collections.abc
import enum
import typing

from scripts.anki_app import (
    close_anki_app_if_started_by_toolkit,
    keep_anki_app_open,
    start_anki_app_if_closed,
)
from scripts.anki_connect_client import AnkiConnectClient
from scripts.card_sessions import (
    add_cards_until_interrupted,
    edit_cards_until_interrupted,
)
from scripts.reverse_cards import OUTPUT_FILEPATH, write_upserted_reverse_cards


class _Command(enum.StrEnum):
    OPEN = "open"
    CLOSE = "close"
    SYNC = "sync"
    SEARCH = "search"
    ADD_CARDS = "add-cards"
    EDIT_CARDS = "edit-cards"
    GENERATE_REVERSE_CARDS = "generate-reverse-cards"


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


def _sync_anki_collection() -> None:
    with keep_anki_app_open():
        AnkiConnectClient().sync()
    print("Synced with AnkiWeb")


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


def _build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="just anki",
        description="Control the Anki app and work on its deck.",
        epilog=(
            "Every command that needs the Anki app starts it when it isn't "
            "running and, except for `open`, closes it afterwards only in that "
            "case; run `open` first to reuse one app for several commands."
        ),
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    commands.add_parser(
        _Command.OPEN, help="start the Anki app minimized, unless it is already open"
    )
    commands.add_parser(
        _Command.CLOSE, help="close the Anki app, only if `just anki` started it"
    )
    commands.add_parser(_Command.SYNC, help="sync the Anki collection with AnkiWeb")
    search_summary = "print the deck's cards that match each Anki browser search"
    search_parser = commands.add_parser(
        _Command.SEARCH,
        help=search_summary,
        description=f"{search_summary}, as tab-separated note ID, front and back",
    )
    search_parser.add_argument(
        "searches",
        nargs="+",
        metavar="SEARCH",
        help="one quoted Anki browser search, e.g. '*leben* or *haben*'",
    )
    commands.add_parser(
        _Command.ADD_CARDS,
        help="ask for new cards and add each to the deck, until Ctrl+C, then sync",
    )
    commands.add_parser(
        _Command.EDIT_CARDS,
        help="search the deck for cards and rewrite them, until Ctrl+C, then sync",
    )
    commands.add_parser(
        _Command.GENERATE_REVERSE_CARDS,
        help=(
            "write the missing or outdated `ENG → DEU` cards to "
            f"{OUTPUT_FILEPATH} for a manual import"
        ),
    )
    return parser


def _dispatch_command_from_cli() -> None:
    arguments = _build_argument_parser().parse_args()
    match _Command(arguments.command):
        case _Command.OPEN:
            _open_anki_app()
        case _Command.CLOSE:
            _close_anki_app()
        case _Command.SYNC:
            _sync_anki_collection()
        case _Command.SEARCH:
            _print_stored_cards(searches=arguments.searches)
        case _Command.ADD_CARDS:
            with keep_anki_app_open():
                add_cards_until_interrupted()
        case _Command.EDIT_CARDS:
            with keep_anki_app_open():
                edit_cards_until_interrupted()
        case _Command.GENERATE_REVERSE_CARDS:
            with keep_anki_app_open():
                write_upserted_reverse_cards()
        case unreachable:
            typing.assert_never(unreachable)


if __name__ == "__main__":
    _dispatch_command_from_cli()
