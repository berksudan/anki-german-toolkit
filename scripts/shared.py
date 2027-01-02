import dataclasses
import enum
import functools
import html
import typing

import pydantic


class CardCategory(enum.StrEnum):
    ABKUERZUNG = "ABKÜRZUNG"
    ADJEKTIVDEKLINATION_AKK = "ADJEKTIVDEKLINATION ⋀ AKKUSATIV"
    ADJEKTIVDEKLINATION_DATIV = "ADJEKTIVDEKLINATION ⋀ DATIV"
    ADJEKTIVDEKLINATION_NOMINATIV_BESTIMMT = "ADJEKTIVDEKLINATION ⋀ NOMINATIV"
    ADVERBIALE_ANGABE_TEKAMOLO = "ADVERBIALE ANGABE (TE/KA/MO/LO)"
    AKKUSATIVFORM = "AKKUSATIVFORM"
    ARTIKEL_PLURAL = "ARTIKEL ⋀ PLURAL"
    AUF_DEUTSCH = "AUF DEUTSCH"
    DAS_GEGENTEIL_VON = "DAS GEGENTEIL VON"
    DATIVFORM = "DATIVFORM"
    DEU_TO_ENG = "DEU → ENG"
    DEU_TO_ENG_ARTIKEL_PLURAL = "DEU → ENG ⋀ ARTIKEL ⋀ PLURAL"
    ENG_TO_DEU = "ENG → DEU"
    GENITIV_TRANSFORMATION = "GENITIV TRANSFORMATION"
    HAT_IST_PERFEKT = "HAT/IST + PERFEKT"
    IMPERATIV_DU_FORM = "IMPERATIV DU-FORM"
    IMPERATIV_IHR_FORM = "IMPERATIV IHR-FORM"
    IMPERATIV_SIE_FORM = "IMPERATIV SIE-FORM"
    INDEFINITPRONOMEN = "INDEFINITPRONOMEN (EIN-/KEIN-/WELCH-)"
    KOLLOKATION_VERB = "KOLLOKATION VERB"
    KOMPARATIV_SUPERLATIV = "KOMPARATIV ⋀ SUPERLATIV"
    KONJUGATION_ICH_DU_ES = "KONJUGATION (ICH/DU/ES)"
    KONJUGATION_WIR_IHR_SIE = "KONJUGATION (WIR/IHR/SIE)"
    KONJUNKTIV_II_ICH_ES = "KONJUNKTIV II (ICH/ES)"
    KONNEKTOR_WORTSTELLUNG = (
        "KONNEKTOR WORTSTELLUNG (POS. 0/POS. 1/POS. 3/VERB AM ENDE)"
    )
    LOKALE_PRAEPOSITION_BEDEUTUNG = "LOKALE PRÄPOSITION BEDEUTUNG"
    LUECKENSATZ_PRAEPOSITION = "LÜCKENSATZ PRÄPOSITION"
    PASSIVERSATZ = "PASSIVERSATZ"
    PRAEPOSITIONALERGAENZUNG_AKK_DATIV = "PRÄPOSITIONALERGÄNZUNG (AKKUSATIV/DATIV)"
    PRAEPOSITION_REKTION = "PRÄPOSITION REKTION"
    PRAETERITUM_HAT_IST_PERFEKT = "PRÄTERITUM ⋀ HAT/IST + PERFEKT"
    QUIZFRAGE = "QUIZFRAGE"
    REFLEXIVPRONOMEN_DATIV = "REFLEXIVPRONOMEN ⋀ DATIV"
    SUFFIX_ARTIKEL_MIT_AUSNAHMEN = "SUFFIX-ARTIKEL (MIT AUSNAHMEN)"
    TEMPORALE_PRAEPOSITION_BEDEUTUNG = "TEMPORALE PRÄPOSITION BEDEUTUNG"
    VERB_ADJEKTIVBILDUNG = "VERB ADJEKTIVBILDUNG (-BAR/-LICH/-ABEL)"


class PassiversatzForm(enum.StrEnum):
    BAR_LICH_ABEL = "-BAR/-LICH/-ABEL"
    MAN = "MAN"
    SEIN_ZU = "SEIN + ZU"
    SICH_LASSEN = "SICH LASSEN"


class SuffixTagLanguage(enum.Enum):
    BOTH = "German and every English"
    EITHER = "German or English"
    ENGLISH = "English"
    GERMAN = "German"


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class SuffixTagSpec:
    text: str
    language: SuffixTagLanguage


@enum.unique
class SuffixTag(enum.Enum):
    ADJECTIVE = SuffixTagSpec(text="[adj]", language=SuffixTagLanguage.BOTH)
    ADVERB = SuffixTagSpec(text="[adv]", language=SuffixTagLanguage.BOTH)
    CONJUNCTION = SuffixTagSpec(text="[conj]", language=SuffixTagLanguage.EITHER)
    FEMININE = SuffixTagSpec(text="[f.]", language=SuffixTagLanguage.EITHER)
    FORMAL = SuffixTagSpec(text="[frml]", language=SuffixTagLanguage.EITHER)
    INFORMAL = SuffixTagSpec(text="[infml]", language=SuffixTagLanguage.EITHER)
    MASCULINE = SuffixTagSpec(text="[m.]", language=SuffixTagLanguage.EITHER)
    NOUN = SuffixTagSpec(text="[noun]", language=SuffixTagLanguage.EITHER)
    PARTIZIP_II = SuffixTagSpec(text="[part.II]", language=SuffixTagLanguage.GERMAN)
    PAST_PARTICIPLE = SuffixTagSpec(text="[pp]", language=SuffixTagLanguage.ENGLISH)
    PLURAL = SuffixTagSpec(text="[pl]", language=SuffixTagLanguage.EITHER)
    SINGULAR = SuffixTagSpec(text="[sg]", language=SuffixTagLanguage.EITHER)


NO_PLURAL = "NO PLURAL"
NO_PREPOSITION = "NO PREPOSITION"
NO_SINGULAR = "NO SINGULAR"
TRANSLATION_SEPARATOR = " | "


class BackAlternatives(enum.Enum):
    NOT_ALLOWED = enum.auto()
    JOINED_BY_TRANSLATION_SEPARATOR = enum.auto()


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class CardFormat:
    template: str
    example: str
    back_alternatives: BackAlternatives = BackAlternatives.NOT_ALLOWED


CATEGORY_TO_FORMAT: dict[CardCategory, CardFormat] = {
    CardCategory.ABKUERZUNG: CardFormat(
        template="{STR_GERMAN_1};{STR_GERMAN_2}", example="Whg.;Wohnung"
    ),
    CardCategory.ARTIKEL_PLURAL: CardFormat(
        template="{NOUN_SINGULAR};{ARTIKEL} {NOUN_SINGULAR}, {OPTIONAL_PLURAL}",
        example="Brot;das Brot, die Brote",
    ),
    CardCategory.AKKUSATIVFORM: CardFormat(
        template="{STR_GERMAN_1};{STR_GERMAN_2}", example="ich;mich"
    ),
    CardCategory.IMPERATIV_DU_FORM: CardFormat(
        template="{VERB_PRESENT};{STR_GERMAN}", example="helfen;hilf"
    ),
    CardCategory.IMPERATIV_IHR_FORM: CardFormat(
        template="{VERB_PRESENT};{STR_GERMAN}", example="helfen;helft"
    ),
    CardCategory.IMPERATIV_SIE_FORM: CardFormat(
        template="{VERB_PRESENT};{STR_GERMAN}", example="helfen;helfen Sie"
    ),
    CardCategory.DATIVFORM: CardFormat(
        template="{STR_GERMAN_1};{STR_GERMAN_2}", example="ich;mir"
    ),
    CardCategory.HAT_IST_PERFEKT: CardFormat(
        template="{VERB_PRESENT};{HAT_IST} + {VERB_PERFEKT}",
        example="ab*holen;HAT + abgeholt",
    ),
    CardCategory.PRAETERITUM_HAT_IST_PERFEKT: CardFormat(
        template="{VERB_PRESENT};{VERB_PRÄTERITUM}, {HAT_IST} + {VERB_PERFEKT}",
        example="spielen;spielte, HAT + gespielt",
    ),
    CardCategory.DEU_TO_ENG_ARTIKEL_PLURAL: CardFormat(
        template="{NOUN_SINGULAR};{STR_ENGLISH}, {ARTIKEL} {NOUN_SINGULAR}, {OPTIONAL_PLURAL}",
        example="Daumen;thumb, der Daumen, die Daumen",
    ),
    CardCategory.DEU_TO_ENG: CardFormat(
        template="{STR_GERMAN};{STR_ENGLISH}", example="die Jura;law"
    ),
    CardCategory.KOMPARATIV_SUPERLATIV: CardFormat(
        template="{ADJEKTIV};{ADJEKTIV_KOMPARATIV}, am {ADJEKTIV_SUPERLATIV}",
        example="teuer;teurer, am teuersten",
    ),
    CardCategory.KONJUGATION_ICH_DU_ES: CardFormat(
        template="{VERB_PRESENT_OR_PRÄTERITUM};{ICH_DU_ES}",
        example="mit*nehmen;ICH nehme mit, DU nimmst mit, ER/SIE/ES nimmt mit",
    ),
    CardCategory.KONJUGATION_WIR_IHR_SIE: CardFormat(
        template="{VERB_PRESENT_OR_PRÄTERITUM};{WIR_IHR_SIE}",
        example="mit*nehmen;WIR nehmen mit, IHR nehmt mit, SIE (PLURAL)/SIE (HÖFLICH) nehmen mit",
    ),
    CardCategory.KONJUNKTIV_II_ICH_ES: CardFormat(
        template="{VERB_PRESENT};{STR_GERMAN}", example="wissen;wüsste"
    ),
    CardCategory.PRAEPOSITIONALERGAENZUNG_AKK_DATIV: CardFormat(
        template="{VERB_PRESENT};{VERB_PRESENT} + {PREPOSITION} + {AKK_DAT}",
        example="berichten;berichten + ÜBER + AKKUSATIV | berichten + VON + DATIV",
        back_alternatives=BackAlternatives.JOINED_BY_TRANSLATION_SEPARATOR,
    ),
    CardCategory.DAS_GEGENTEIL_VON: CardFormat(
        template="{STR_GERMAN_1};{STR_GERMAN_2}", example="schwierig;einfach | leicht"
    ),
    CardCategory.PRAEPOSITION_REKTION: CardFormat(
        template="{STR_GERMAN};{CASE_SECTION}", example="bis;AKKUSATIV"
    ),
    CardCategory.LUECKENSATZ_PRAEPOSITION: CardFormat(
        template="{STR_GERMAN_1};{STR_GERMAN_2}",
        example="Nach der Grundschule geht er ___ Gymnasium. (mit Artikel);AUFS | ZUM",
        back_alternatives=BackAlternatives.JOINED_BY_TRANSLATION_SEPARATOR,
    ),
    CardCategory.INDEFINITPRONOMEN: CardFormat(
        template="{STR_GERMAN_1};{STR_GERMAN_2}",
        example="Ich habe ein Auto. – Ich habe auch ___!;EINS",
    ),
    CardCategory.QUIZFRAGE: CardFormat(
        template="{STR_ANY_1};{STR_ANY_2}",
        example="NICHT einfügen in „Wir sind wegen des Regens gekommen“ (Satznegation)?;Wir sind wegen des Regens NICHT gekommen.",
    ),
    CardCategory.ADVERBIALE_ANGABE_TEKAMOLO: CardFormat(
        template="{STR_GERMAN_1};{STR_GERMAN_2}", example="nach dem Essen;TE (Temporal)"
    ),
    CardCategory.KONNEKTOR_WORTSTELLUNG: CardFormat(
        template="{STR_GERMAN_1};{STR_GERMAN_2}",
        example="doch;POSITION 0 (zB. „Wir sind klein, doch wir haben andere Stärken.“) | POSITION 1 (zB. „Wir sind klein, doch haben wir andere Stärken.“)",
        back_alternatives=BackAlternatives.JOINED_BY_TRANSLATION_SEPARATOR,
    ),
    CardCategory.KOLLOKATION_VERB: CardFormat(
        template="{STR_GERMAN_1};{STR_GERMAN_2}",
        example="ein gutes Verhältnis zu jmdm.;haben",
    ),
    CardCategory.VERB_ADJEKTIVBILDUNG: CardFormat(
        template="{VERB_PRESENT};{ADJEKTIV}",
        example="lösen;lösbar | löslich",
        back_alternatives=BackAlternatives.JOINED_BY_TRANSLATION_SEPARATOR,
    ),
    CardCategory.PASSIVERSATZ: CardFormat(
        template="(mit {PASSIVERSATZ_FORM}) {STR_GERMAN_1};{STR_GERMAN_2}",
        example="(mit SEIN + ZU) Der Antrag muss ausgefüllt werden.;Der Antrag IST AUSZUFÜLLEN.",
    ),
}


class ColorCode(enum.StrEnum):
    BACK_CYAN = "\x1b[46m"
    BACK_YELLOW = "\x1b[43m"
    FORE_BLACK = "\x1b[30m"
    FORE_RED = "\x1b[31m"
    STYLE_RESET_ALL = "\x1b[0m"

    @classmethod
    def block(cls, *codes: typing.Self, text: str) -> str:
        concatenated_codes = "".join(code.value for code in codes)
        return f"{concatenated_codes}{text}{cls.STYLE_RESET_ALL}"


class AnkiCard(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(frozen=True)
    front: str = pydantic.Field(..., pattern=r"^\S[^:]*: [^:]*\S$")
    back: str = pydantic.Field(..., pattern=r"^\S.*\S$")

    @pydantic.field_validator("front", "back")
    @classmethod
    def _reject_html_entities(cls, text: str) -> str:
        if html.unescape(text) != text:
            raise ValueError("HTML entity in card text", text)
        return text

    @pydantic.field_validator("front")
    @classmethod
    def _validate_passiversatz_form(cls, front: str) -> str:
        category_prefix = f"{CardCategory.PASSIVERSATZ}: "
        allowed_starts = tuple(
            f"{category_prefix}(mit {form}) " for form in PassiversatzForm
        )
        if front.startswith(category_prefix) and not front.startswith(allowed_starts):
            raise ValueError("front must start with one of", allowed_starts, front)
        return front

    @functools.cached_property
    def to_str(self) -> str:
        return f"{self.front};{self.back}"

    @functools.cached_property
    def to_colored_str(self) -> str:
        return ColorCode.block(
            ColorCode.BACK_CYAN, ColorCode.FORE_BLACK, text=self.to_str
        )

    @functools.cached_property
    def _split_front(self) -> list[str]:
        return self.front.split(": ")

    @functools.cached_property
    def category(self) -> CardCategory:
        card_category_str, _ = self._split_front
        return CardCategory(card_category_str)

    @functools.cached_property
    def front_without_category(self) -> str:
        _, front_without_category = self._split_front
        return front_without_category
