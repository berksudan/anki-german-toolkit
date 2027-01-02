import argparse

from scripts.translation_suggestions import print_translation_suggestions

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog="just translate",
        description=(
            "Print a Markdown table of Azure dictionary translations per German "
            "word with part of speech, confidence, back-translations with their "
            "frequency counts and, when another German word is the most frequent "
            "back-translation, that word."
        ),
    )
    parser.add_argument("german_words", nargs="+", metavar="GERMAN_WORD")
    print_translation_suggestions(german_words=parser.parse_args().german_words)
