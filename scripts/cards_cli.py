import argparse
import enum
import typing

import pydantic

from scripts.card_draft import DRAFT_CARD_CHECKS_DESCRIPTION, DraftCard
from scripts.shared import (
    CATEGORY_TO_FORMAT,
    NO_PLURAL,
    NO_PREPOSITION,
    TRANSLATION_SEPARATOR,
    AnkiCard,
    PassiversatzForm,
    SuffixTag,
    SuffixTagLanguage,
)


class _Command(enum.StrEnum):
    SHOW_FORMATS = "show-formats"
    CHECK_DRAFTS = "check-drafts"


def _print_card_formats() -> None:
    print(f"Translation separator: {TRANSLATION_SEPARATOR!r}")
    print(f"{{OPTIONAL_PLURAL}} for a noun without a plural: {NO_PLURAL!r}")
    print(f"{{PREPOSITION}} for a case without a preposition: {NO_PREPOSITION!r}")
    print(f"{{PASSIVERSATZ_FORM}} options: {', '.join(PassiversatzForm)}")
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


def _build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="just cards",
        description="Prepare new cards without touching the Anki deck.",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    commands.add_parser(
        _Command.SHOW_FORMATS,
        help=(
            "print the card categories with their `front;back` formats and "
            "examples, the separators and the allowed suffix tags"
        ),
    )
    check_drafts_parser = commands.add_parser(
        _Command.CHECK_DRAFTS,
        help=(
            "check drafted cards against the card rules and, if all pass, "
            "print them as rows to paste into a spreadsheet"
        ),
        description=(
            f"Check each drafted card against {DRAFT_CARD_CHECKS_DESCRIPTION}. "
            "If all pass, print each as a tab-separated spreadsheet row."
        ),
    )
    check_drafts_parser.add_argument(
        "drafts_json",
        metavar="JSON",
        help=(
            'a JSON list of {"category", "front", "back"}, shaped like the '
            f"examples that `{_Command.SHOW_FORMATS}` prints"
        ),
    )
    return parser


def _dispatch_command_from_cli() -> None:
    arguments = _build_argument_parser().parse_args()
    match _Command(arguments.command):
        case _Command.SHOW_FORMATS:
            _print_card_formats()
        case _Command.CHECK_DRAFTS:
            _print_validated_rows(drafts_json=arguments.drafts_json)
        case unreachable:
            typing.assert_never(unreachable)


if __name__ == "__main__":
    _dispatch_command_from_cli()
