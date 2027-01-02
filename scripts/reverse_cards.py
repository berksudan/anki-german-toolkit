import collections
import dataclasses
import pathlib
import pprint
import typing

from scripts.anki_connect_client import AnkiConnectClient
from scripts.shared import (
    NO_SINGULAR,
    TRANSLATION_SEPARATOR,
    AnkiCard,
    CardCategory,
    SuffixTag,
)

_OUTPUT_FILE_DELIMITER = ";"
OUTPUT_FILEPATH = pathlib.Path("output/upserted_translations.csv")


@dataclasses.dataclass(frozen=True, kw_only=True)
class _TranslationPair:
    deu: str
    eng: str


def _load_cards() -> list[AnkiCard]:
    anki_cards = [stored.card for stored in AnkiConnectClient().find_all_cards()]
    print(f"[INFO] Collected `{len(anki_cards)}` cards.")
    anki_card_categories: list[CardCategory] = [ac.category for ac in anki_cards]
    print(f"[INFO] Collected `{len(set(anki_card_categories))}` categories.")
    return anki_cards


def _split_strict(s: str, *, delimiter: str) -> typing.Generator[str]:
    for part in s.split(delimiter):
        if part != part.strip():
            raise ValueError(f"String=`{part}` has leading or trailing whitespace")
        yield part


def _fetch_deu_to_eng_pairs(*, cards: list[AnkiCard]) -> list[_TranslationPair]:
    deu_to_eng_pairs: list[_TranslationPair] = []
    for card in cards:
        match card.category:
            case CardCategory.DEU_TO_ENG:
                deu_word: str = card.front_without_category
                for eng_word in _split_strict(
                    card.back, delimiter=TRANSLATION_SEPARATOR
                ):
                    pair = _TranslationPair(deu=deu_word, eng=eng_word)
                    deu_to_eng_pairs.append(pair)
            case CardCategory.DEU_TO_ENG_ARTIKEL_PLURAL:
                eng_words_part, singular, plural = _split_strict(
                    card.back, delimiter=", "
                )
                deu_word = (
                    f"{plural} {SuffixTag.PLURAL.value.text}"
                    if singular == NO_SINGULAR
                    else singular
                )
                for eng_word in _split_strict(
                    eng_words_part, delimiter=TRANSLATION_SEPARATOR
                ):
                    pair = _TranslationPair(deu=deu_word, eng=eng_word)
                    deu_to_eng_pairs.append(pair)
    return deu_to_eng_pairs


def _fetch_eng_to_deu_pairs(*, cards: list[AnkiCard]) -> list[_TranslationPair]:
    eng_to_deu_pairs: list[_TranslationPair] = []
    for card in cards:
        match card.category:
            case CardCategory.ENG_TO_DEU:
                eng_word: str = card.front_without_category
                for deu_word in _split_strict(
                    card.back, delimiter=TRANSLATION_SEPARATOR
                ):
                    pair = _TranslationPair(deu=deu_word, eng=eng_word)
                    eng_to_deu_pairs.append(pair)
    return eng_to_deu_pairs


def _group_pairs_by_eng_word(
    *,
    pairs: list[_TranslationPair],
) -> dict[str, list[_TranslationPair]]:
    pairs_by_eng: dict[str, list[_TranslationPair]] = collections.defaultdict(list)
    for pair in pairs:
        pairs_by_eng[pair.eng].append(pair)
    return pairs_by_eng


def _write_upserted_translation_pairs(
    *,
    output_file_delimiter: str,
    output_filepath: pathlib.Path,
    deu_to_eng_pairs: list[_TranslationPair],
    eng_to_deu_pairs: list[_TranslationPair],
) -> None:
    unique_deu_to_eng_pairs: list[_TranslationPair] = sorted(
        set(deu_to_eng_pairs).difference(eng_to_deu_pairs), key=lambda x: x.eng
    )

    unique_deu_to_eng_pairs_by_eng: dict[str, list[_TranslationPair]] = (
        _group_pairs_by_eng_word(pairs=unique_deu_to_eng_pairs)
    )

    eng_to_eng_deu_pairs: dict[str, list[_TranslationPair]] = _group_pairs_by_eng_word(
        pairs=eng_to_deu_pairs
    )

    if not unique_deu_to_eng_pairs_by_eng:
        print("[INFO] No unique deu_to_eng_pairs found, translations are up-to-date.")
        return

    output_filepath.parent.mkdir(parents=True, exist_ok=True)
    with output_filepath.open("w", encoding="utf-8") as fp:
        for eng_word, deu_eng_pairs in unique_deu_to_eng_pairs_by_eng.items():
            all_pairs_per_eng_word = deu_eng_pairs + eng_to_eng_deu_pairs.get(
                eng_word, []
            )
            deu_words = TRANSLATION_SEPARATOR.join(
                sorted({pair.deu for pair in all_pairs_per_eng_word})
            )
            fp.write(
                f"{CardCategory.ENG_TO_DEU}: {eng_word}{output_file_delimiter}{deu_words}\n"
            )
    print(
        f"[INFO] Wrote `{len(unique_deu_to_eng_pairs_by_eng)}` cards to "
        f"`{output_filepath}`, import them in Anki."
    )


def write_upserted_reverse_cards() -> None:
    anki_cards: list[AnkiCard] = _load_cards()
    deu_to_eng_pairs: list[_TranslationPair] = _fetch_deu_to_eng_pairs(cards=anki_cards)
    eng_to_deu_pairs: list[_TranslationPair] = _fetch_eng_to_deu_pairs(cards=anki_cards)

    if eng_to_deu_pairs_unique := set(eng_to_deu_pairs).difference(deu_to_eng_pairs):
        formatted = pprint.pformat(eng_to_deu_pairs_unique)
        raise ValueError(
            f"There are ENG to DEU but not DEU to ENG translations:\n{formatted}"
        )

    _write_upserted_translation_pairs(
        output_file_delimiter=_OUTPUT_FILE_DELIMITER,
        output_filepath=OUTPUT_FILEPATH,
        deu_to_eng_pairs=deu_to_eng_pairs,
        eng_to_deu_pairs=eng_to_deu_pairs,
    )
