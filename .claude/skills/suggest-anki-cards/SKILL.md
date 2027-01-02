---
name: suggest-anki-cards
description: Suggest Anki card categories for German words, sentences or given cards to check, and print the chosen cards as rows to paste into a spreadsheet (Proton Sheets, Google Sheets, Excel, etc.).
argument-hint: <German words, sentences or cards to check>
allowed-tools:
  - Bash(just anki open)
  - Bash(just anki close)
  - Bash(just anki sync)
  - Bash(just anki search *)
  - Bash(just cards *)
  - Bash(just duden *)
  - Bash(just translate *)
  - Bash(xclip *)
---

# Suggest Anki Cards

Input: $ARGUMENTS

Category abbreviations the input may use:
- `EAP` = `DEU → ENG ⋀ ARTIKEL ⋀ PLURAL`
- `E` = `DEU → ENG`
- `AP` = `ARTIKEL ⋀ PLURAL`
- `DGV` = `DAS GEGENTEIL VON`
- `QF` = `QUIZFRAGE`

`show-formats` output with the categories and their formats and example cards, the translation separator, the no-plural value, the no-preposition value and the allowed suffix tags by the language of the term each follows:

!`just cards show-formats`

## Card Suggestion Workflow

1. Work from the `show-formats` output above for categories, formats, separators and suffix tags; never work from memory.
2. Check the Anki deck for every input entry on every run, before asking about categories or drafting, following `Anki Deck Check`.
3. For each input entry, use the categories the input names; when it names none, or names `QUIZFRAGE` for a fact another category can test, ask with one multi-select `AskUserQuestion` question per entry, quoting that entry's whole input line verbatim in the question and keeping its header from reading as part of another entry, offering up to 4 categories whose example shows the entry fits, with `QUIZFRAGE` only as a last resort per `QUIZFRAGE Card Selection and Wording`.
4. Draft one card per selected category, following `Card Text Conventions`:
   - When an input entry exists only as an Austrian, Swiss, regional or dialect variant, say so and suggest the word used in Germany instead of drafting its cards.
   - Draft a `QUIZFRAGE` card following `QUIZFRAGE Card Selection and Wording`.
   - Draft a two-part connector, such as `je … desto`, as one card per part, writing on each front the part followed by `(IN <whole connector>)`, e.g. `je (IN je … desto)` and `desto (IN je … desto)`.
5. Draft each English translation as its own card, e.g. `a` → `b` and `a` → `c`, following `English Translation Wording` and `Translation Disambiguation`.
6. Verify the cards:
   - Verify that every card is factually correct as a whole, including each suffix tag, `(e.g. …)` usage example and `(i.e. …)` gloss, which must hold for the German term in the sense and word class the card tests even when added to satisfy another rule; fix and recheck until a full pass finds nothing off.
   - Check each German word's article, plural, forms and senses against `just duden <word>`, passing the bare word without article or `*`; when it lists several matching words, rerun with `-r <n>` for each one the card could mean, e.g. `just duden Regen -r 1`.
   - Look words up in Duden only through `just duden`, one call at a time, since many requests in a short time can make duden.de block further ones.
   - When `just duden` fails with an HTTP error, stop calling it for the rest of the run, check the remaining facts against online sources instead, and tell the user the error and which words Duden didn't confirm.
   - Run `Translation Usage Test` on each translation, replacing one that fails with one that passes.
   - Leave the format checks that `just cards check-drafts --help` lists to `just cards check-drafts` rather than rechecking them here.
7. Merge each entry's translation cards of one category with the translation separator into `a` → `b | c`.
8. Trim each merged card to the most common senses, with one translation per sense and at most two per card:
   - Prefer moving a common sense tied to a specific expression or noun to its own card with that phrase on the front, e.g. `ein Medikament ab*setzen` → `to stop taking a medication`.
   - Keep a third translation only when its sense is as common as the other two and fits no card of its own.
   - Before choosing the translation for a sense, list every translation that any source in `Translation Source Ranking` gives for that sense; from that list, keep the everyday word over a formal or technical one, then the translation the highest-ranked source confirms, then the one the most sources confirm.
   - Replace a translation rarely used in everyday English with an everyday word for the same sense that passes `Translation Usage Test`, keeping the rare one only when no such everyday word exists.
   - On the trimmed card, keep an `[adj]` or `[adv]` tag on the German term only when every remaining translation carries it; otherwise drop that tag from the German term and every translation, and tell the senses apart with `(e.g. …)` usage examples or `(i.e. …)` glosses instead.
9. Print one Markdown table covering every entry with a translation, one row per translation, with the bold header `| **Entry** | **Translation** | **Why** | **DEU** | **ENG** |`; in each row put the card's front in bold, the translation, one short sentence justifying it, and one example sentence with its English translation, taken from the German uses that `Translation Usage Test` ran on, with the entry and its translation in `***…***`.
10. Pass the trimmed cards as one JSON argument to `just cards check-drafts` (see `just cards check-drafts --help` for the input), fix any card it rejects, and print its output unchanged in one code block. Do not edit repository files.
11. Re-assess the cards in the `check-drafts` output, each against every rule in this skill and against the other cards; on any issue, revise from the relevant step and start a new pass, until a full pass finds no issue, then tell the user the number of passes and what they changed.
12. Ask for approval with single-select `AskUserQuestion` questions:
   - Ask each yes/no choice left for the user, such as whether to add a card for another common use of an entry, as its own question with the options `Yes` and `No`, in calls of up to 4 questions each, and revise from the relevant step on each `Yes` before asking the approval question.
   - Before asking the approval question, write the final `check-drafts` output to a temporary file outside the repository and pick the clipboard command the current environment provides that copies that file with its tabs and without a trailing newline, so copying after `Approve` takes one command.
   - Ask whether the user approves the cards in a call without other kinds of questions, with the options `Approve` and `Chat about this`, each with only a `label` and a `description`, and list every card in the question text as its own numbered line `<category>: <front> → <back>`, with the wording from the `check-drafts` output unchanged.
   - Keep each approval question's text under 1,500 characters, so the dialog shows it whole, by splitting a longer card list between cards over several approval questions with continuous numbering.
   - After `Approve` on every approval question, run the clipboard command picked for the `check-drafts` output file as the next tool call, with no other step before it.
   - When an answer asks for a change, copy nothing: after `Chat about this`, wait for the user's feedback in the chat, and take a typed `Other` answer to any question as feedback; then revise from the relevant step and ask again.

## Anki Deck Check

- Run `just anki open` before the run's first `just anki sync` or `just anki search`, so the Anki app starts at most once and every later deck command reuses it.
- Run `just anki close` once the drafted cards need no further deck search, before asking for approval or ending the run without cards, even when a deck command failed, so the Anki app doesn't stay open while the user decides; it leaves an app the user opened running.
- Search the deck for all input entries with one `just anki search <search>...` call holding one quoted search per entry.
- Match each German word in a deck search by its stem between `*` wildcards, joining its related forms with ` or `, and for a separable verb also the form with its `*` escaped, e.g. `'*aufreg* or *aufgeregt* or *auf\*reg*'`.
- Draft no card whose tested fact an existing card already covers, whatever that card's exact front or category; name the existing card to the user instead.
- When an existing card asks the same question as a drafted card, in the same or other words, but lacks part of its back, print the existing card with its proposed new front and back as an update, together with every reverse card whose text the update makes stale, and keep the drafted card out of the `check-drafts` input, since a second card with that question would be a duplicate.
- Only read from the deck during `Anki Deck Check`; change existing cards only when the user asks for it.
- When `just anki search` fails, read its error, fix the cause and retry, and then try every other way to read the deck that `AGENTS.md` describes, such as calling AnkiConnect directly while the app is open.
- Continue without the deck check only after every way to read the deck has failed, and then put `**⚠️ ANKI DECK NOT CHECKED: <reason>. These cards may duplicate existing ones.**` as the first line of the reply that prints the cards and repeat that warning without the bold markers at the top of every approval question.

## Card Text Conventions

- Base every German word, article, plural, form, sense and grammar fact on a card, and every German use a step relies on, on standard German (Hochdeutsch) as used in Germany, leaving out Austrian, Swiss, regional and dialect variants, such as those `just duden` labels `österreichisch`, `schweizerisch` or `süddeutsch`.
- Shape each card like its category's example, in plain text without HTML tags such as `<br>` unless the example has them.
- Keep `→` and every similar character or symbol, such as `->` or `=>`, out of a card's back and out of its front after the category name, because an arrow inside one side reads as the step from front to back; mark a change of speaker with an en dash instead, e.g. `Hast du Haustiere? – Nein, ich habe ___.`.
- Widen a card instead of adding an exception to it: when its front would need words that rule out an answer just as correct for the fact it tests, put that answer on the back too, joined by the translation separator, and word the front to fit every answer on the back, e.g. `Welche ZWEI Präpositionen bedeuten "because of" (mit Genitiv)?` → `AUFGRUND | WEGEN`, not `Welche Präposition (NICHT aufgrund) bedeutet "because of"?` → `WEGEN`.
- Write German nouns on a card with their definite article unless the card tests it, and separable verb infinitives with `*`, e.g. `ab*holen`.
- On the German term of a translation card (a category starting with `DEU → ENG`), write the case a preposition governs after the preposition and a space as `+ Akk.`, `+ Dat.` or `+ Gen.`, e.g. `sich wehren gegen + Akk.`, even when the input writes it another way, such as `(+A)` or `(+D)`.
- Give each object on a card one placeholder, for either a person or a thing, never both as alternatives such as `jmdn./etw.` or `sb./sth.`; when both are in common use, draft one card for each, even when the input combines them, e.g. `jmdn. aus*beuten` → `to exploit sb.` and `etw. aus*beuten` → `to exploit sth.`.
- Start every parenthesis that holds examples on a card with the abbreviation for “for example” in the language of those examples, `z. B.` for German and `e.g.` for English, so they never read as part of the answer, e.g. `IRGEND- (z. B. irgendjemand, irgendetwas)`.
- Choose each example on a new or existing card from at least three candidates, giving ones from the conversation no preference; keep the typical, easy one that shows the tested fact most clearly, and tell the user the runner-up and why it lost.

## English Translation Wording

- Synthesize the best translation from every source in `Translation Source Ranking`, trusting them in that ranking's order without discarding a lower source just because a higher one has an answer.
- Use the shortest common equivalent that translates back to this German word, not to a near-synonym, in US spelling, e.g. `to organize`, not `to organise`. If the meaning depends on context, draft one translation per common sense.
- Start verbs with `to`, and mark `[adj]` or `[adv]` on both the German word and the translation, e.g. `witzig [adj]` → `witty [adj]`.
- Mark `[pl]` on a term that is grammatically plural and `[sg]` on a term that looks plural but is singular, judging the German word and the translation each on its own, e.g. `die Möbel [pl]` → `furniture` and `die Nachricht` → `news [sg]`.
- For a person noun that has both a male and a female form, mark `[m.]` or `[f.]` on the translation, and also on the German word when its form is the same for both genders, e.g. `Prominente [f.]` → `celebrity [f.]` but `Richterin` → `judge [f.]`.
- Match the translation's `sth.`/`sb.` to the German word's `etw.`/`jmdn.`/`jmdm.`/`jmds.`, e.g. `etw. ab*geben` → `to submit sth.`; leave out senses whose placeholders don't match.
- Put a German suffix tag at the end of the German term and an English suffix tag at the end of the English term, as `show-formats` assigns them, e.g. `gekommen [part.II]` → `come [pp]`.

## Translation Disambiguation

### Translation Ambiguity Check

- Read each English translation, whichever source it came from, also as the question of the `ENG → DEU` card that `just anki generate-reverse-cards` later makes from it, merging the German terms of every translation with the exact same English string, suffix tags, `(e.g. …)` and `(i.e. …)` included.
- Treat an English translation as ambiguous when its `ENG → DEU` question could also lead to another common German word or sense that isn't interchangeable with this German term in the card's sense, checking every common German translation of that English string.
- Count another German word as interchangeable only when it fits every common use of this German term in the card's sense.
- Make an ambiguous translation unambiguous with an `(e.g. …)` usage example and/or the fewest of the suffix tags `show-formats` prints (such as `[noun]`, never a made-up `[…]` tag), picking ones this German term fits and the other one doesn't.
- Use an `(i.e. …)` gloss instead of a usage example when no example that follows `Translation Usage Example Choice` shows the sense.
- Add no usage example, gloss or tag against another German word that none of them rules out.

### Translation Usage Example Choice

- Take each `(e.g. …)` usage example from a typical German use of the card's sense, one that German speakers often say or write today, as an object, subject, complement or modifier of the English translation, never from an invented situation, e.g. `waste (e.g. from the kitchen)` for `der Abfall`, after `Küchenabfälle`.
- Confirm that the German use behind a usage example is typical before putting the example on a card, by finding that use in a German dictionary's example sentences or collocation list, such as the `Typical compounds` that `just duden` prints, or in several independent present-day German texts about everyday life; a translation dictionary, a word-formation list such as `Wortbildung` on dwds.de or a common English phrase shows only that the use exists.
- When several typical usage examples rule out the other German word, pick one from everyday life that a learner pictures at once over a technical or specialist one, however common that one is, e.g. `waste (e.g. from the kitchen)` rather than `waste (e.g. radioactive)`; among everyday ones, pick the most typical, then the shortest.
- Give a translation one usage example of at most four common English words a learner knows, adding a second only when no single one rules out every other German word that examples can rule out.
- Word a usage example so it combines with the translation into natural English, e.g. `to assign sb. (e.g. to a task)`, `equipment (e.g. of a car)`.
- Keep hints at the German term out of a usage example or `(i.e. …)` gloss, so the card tests recall: don't repeat the translation, and don't use an English cognate or literal translation of any part of the German term.

## Translation Source Ranking

- Rank translation sources from most to least trusted in this order:
  1. Translator: run `just translate <German words>` once with every entry's German words and weigh its candidates by confidence and back-translations; stop and show the error if it fails.
  2. Online searches, all issued in parallel in one turn.
  3. Your own validated memory.
  4. The user's notes and any card text in the input, always only suggestions.

## Translation Usage Test

- Run `Translation Usage Test` on a translation by putting it in place of the German word in 2–3 of that sense's most common German uses, taken from the `Typical compounds` that `just duden` lists and from online sources, never chosen to suit the translation.
- A translation passes `Translation Usage Test` when it reads naturally in every one of those uses or, when no translation of that sense reads naturally in all of them, when no other translation of that sense reads naturally in more of them.

## QUIZFRAGE Card Selection and Wording

### QUIZFRAGE Card Requirements

- Suggest `QUIZFRAGE` only for a semi-structured or unstructured fact that no other category can test, since its free-form cards lack the fixed format that keeps the other categories consistent.
- When the input names `QUIZFRAGE` for a fact that another category can test, offer the fitting categories before drafting, with `QUIZFRAGE` as the last option so the user can still keep it, and draft the categories the user picks along with any others the input names.
- Make a `QUIZFRAGE` card test the fact the input names, and ask the user for that fact when the input leaves it unclear, instead of guessing one or falling back to a translation or a grammar term the input doesn't mention.
- Word a `QUIZFRAGE` front so its complete answer, whether one item or several interchangeable ones, is definite and a learner can mark it right or wrong without weighing their wording, never as an open-ended comparison, explanation or request for a meaning or definition, whose answer is a paraphrase; when no such front can test the fact, draft no `QUIZFRAGE` card for it and tell the user why.
- Give a `QUIZFRAGE` front only enough context to make clear which fact it tests, without hinting at the answer.
- Describe the case a `QUIZFRAGE` rule card asks about by what a learner can see in a sentence, not by grammar terms the learner must first decode, e.g. `Wo steht HÄTTE im Nebensatz mit ZWEI INFINITIVEN?` rather than `Position von HÄTTE im Nebensatz mit Modalverb (Konjunktiv II der Vergangenheit)?`.
- Keep hedges such as `meistens` off a `QUIZFRAGE` back; name on the front the case the answer always holds for, and test a case with a different answer on its own card.
- Test one fact per `QUIZFRAGE` card, splitting a combined question into several cards.
- Test each grammar rule behind `QUIZFRAGE` cards from both directions: cards that apply the rule to an example, and as few cards as possible that ask for the rule itself, e.g. `Welches ES kann wegfallen, wenn man den Satz umstellt?` → `ES als PLATZHALTER`.
- When trimming or revising `QUIZFRAGE` cards, reword an unclear rule card instead of dropping it, and never count a rule stated in parentheses on an example card's back as tested.
- Keep `:` off a `QUIZFRAGE` front, since `AnkiCard` rejects any `:` after the category prefix, and keep off it any symbol that adds no meaning or already means something else in the deck.

### QUIZFRAGE Wording Defaults

- Treat every rule under `QUIZFRAGE Wording Defaults` as a default, not a checklist: judge each card by how well it teaches, and break such a rule when following it makes the card worse, telling the user which rule and why.
- Write a `QUIZFRAGE` card in German, joining the options on its front with ` ODER ` only when picking among them takes real knowledge; ask for free recall instead when the choice is a near 50/50 guess or the front already gives the answer away.
- Word every `QUIZFRAGE` front as a short question understood at a glance, even when another wording default pulls the other way: lead with what is asked, put any context after it, and quote only the example word, phrase or sentence the question asks about in „…“, never the question's own words, e.g. `Akkusativergänzung in „Sie informierte den Kunden“?` rather than `„Sie informierte den Kunden“ — Akkusativergänzung = ?`.
- Ask about a sentence on a `QUIZFRAGE` front by quoting it whole with a gap or with the word to place, not by listing loose words to assemble under extra conditions.
- Write the word or part a `QUIZFRAGE` card tests in upper case on its front and back, e.g. `NICHT einfügen in „Wir sind wegen des Regens gekommen“ (Satznegation)?` → `Wir sind wegen des Regens NICHT gekommen.`, keeping context labels and any noun whose spelling the card tests in normal case.
- Put the bare answer on a `QUIZFRAGE` back, adding one short example in parentheses only when it shows something the answer alone doesn't.

## Category Names

- Create or rename a category in `CardCategory` and `CATEGORY_TO_FORMAT` in `scripts/shared.py`, never only in a drafted card, and after a rename update every mention of the old name in the repository's tracked files.
- Describe the cards a rule in this skill covers by what they test, so the rule also applies to categories added later, and name a category only when the rule is about that category itself.
- Write a category name as upper-case German grammar terms with umlauts kept, leading with the term that lets a learner tell the category apart from every other one at a glance, e.g. `KOLLOKATION VERB`.
- Choose a new category and its name by what its cards test, never by treating an existing category as precedent or reusing its words or pattern for consistency.
- Pick the precise grammar term over a word with an everyday meaning, e.g. `ADVERBIALE ANGABE` over `ANGABE`.
- Join two tested properties in a category name with ` ⋀ `, e.g. `ARTIKEL ⋀ PLURAL`, and put its scope or answer options in parentheses, e.g. `KONJUGATION (ICH/DU/ES)`.
- Keep `:` out of category names, since `AnkiCard` splits a card's front on `: `.
- Name a `CardCategory` member after the value in ASCII upper snake case with umlauts spelled `AE`/`OE`/`UE`, e.g. `PRAEPOSITION_REKTION`, and keep members alphabetical.
