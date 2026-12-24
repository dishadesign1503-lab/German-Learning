# Topic file format

Each topic: a header, then exactly **5 `@set` blocks**, each with exactly **10 item lines** (50 questions per topic).
One item per line, fields separated by `|`. Never use `|`, backticks, `${` or backslashes inside a field.
Lines starting with `//` are comments.

```
@topic a2-06
lv: A1.2
n: 6
t: Adjektive
de: Menschen, Dinge und Orte beschreiben
en: Describing people, objects and places
ic: 🎨
rule: Adjectives describe nouns. After sein, werden or finden the adjective never changes: Das Haus ist groß. Many adjectives come in opposite pairs.
row: groß ↔ klein | big ↔ small
row: alt ↔ neu / jung | old ↔ new / young
row: Das Auto ist schnell. | The car is fast.
row: Ich finde den Film gut. | I think the film is good.
@set Gegenteile
G|🐘|Der Elefant ist _ .|groß|klein|kurz|The elephant is big.|Elephants are big: groß (opposite klein).
T|🐭|Die Maus ist nicht groß, sie ist _ .|klein|The mouse isn't big, it's small.|groß ↔ klein is an opposite pair.
B|🚗|The car is very fast.|Das Auto ist sehr schnell.|langsam schnelle|After sein the adjective has no ending.
R|🧑|Wie ist das Wetter?|Es ist sonnig und warm.|Es ist mein Bruder.|Ich bin 20 Jahre.|How is the weather? → It's sunny and warm.|Wie ist …? asks for a description.
C|👩|Die Frau ist sehr freundlich.|Tippe das Adjektiv|Tap the adjective|freundlich|Die Frau|ist|The woman is very friendly.|freundlich describes the woman.
S|positiv 😊|negativ 😞|schön/0;hässlich/1;gut/0;schlecht/1;lecker/0;langweilig/1|Learn adjectives together with their feelings.
M|🔥=heiß;🧊=kalt;🐢=langsam;🚀=schnell;🐘=groß|Opposites are easiest to learn as pairs.
...(10 lines per set)
@set ...
```

## Header (all required)
- `lv:` `A1.1` or `A1.2` · `n:` the topic number · `t:` the German topic title
- `de:` a short German subtitle (max 45 chars) · `en:` what you learn, in English · `ic:` ONE emoji
- `rule:` 1–3 SHORT, plain English sentences explaining the rule for a beginner
- `row:` 4–12 lines `German | English`: the key table or examples (shown as the cheat sheet)

## Item kinds (exact field counts)
| kind | fields | meaning |
|---|---|---|
| `G` | `G|emoji|sentence with one _|answer|wrong1|wrong2|English translation|why` | pick the word for the gap (3 buttons) |
| `T` | `T|emoji|sentence with one _|answer|English translation|why` | TYPE the missing word (1–2 words; umlauts are accepted as ae/oe/ue) |
| `B` | `B|emoji|English sentence|German sentence|1-3 distractor words separated by spaces|why` | build the German sentence from word tiles (3–10 words; distractors must NOT appear in the sentence) |
| `R` | `R|emoji|German question or situation|correct reply|wrong1|wrong2|English: question → reply|why` | choose the right reply |
| `C` | `C|emoji|German sentence|German instruction|English instruction|correct part|wrong part 1|wrong part 2|English translation|why` | tap a part of the sentence; all three parts must be exact pieces of the sentence |
| `S` | `S|category A|category B|item/0;item/1;...(exactly 6 items)|why` | sort words into 2 groups (0 = A, 1 = B; at least 2 in each) |
| `M` | `M|emoji=German;emoji=German;...(4-5 pairs)|why` | match pictures to words (emojis and words all different) |

`why` = the memory-card explanation shown after the answer: ONE short plain-English sentence (max ~100 chars) telling the learner WHY the answer is right / the thing to remember.

## Quality rules
- Level A1. Short sentences, everyday vocabulary (family, food, city, home, work, school, doctor, hobbies, travel).
- 100% correct standard German. Exactly one correct option; wrong options must be clearly wrong but plausible (typical learner mistakes).
- Every item has a fitting emoji (visual learner!). Vary the emojis.
- Each set of 10: mix kinds — roughly 4 G, 1–2 T, 2 B, 1 R or C, 1 S or M. At least 3 different kinds per set.
- Sets go from easy (set 1) to harder (set 5). Give each set a short German title (2–4 words).
- No duplicate questions inside a topic.
- Color-coded nouns are handled by the app; just write normal German.


## Added: book units, new-word sets and the dictionary

- `buch_netzwerk.txt`, `buch_momente.txt`, `pruefung.txt`: units with `grp: netz | momente | exam` and an optional `marg:` line (keys of the left Merkzettel). They may have any number of blocks.
- `@words Title` starts a word list: `emoji=German=English;emoji=German=English;...` (8 words or more, no emoji twice).
- `neu_a11.txt`, `neu_a12.txt`: `@add a1-01` + one `@set` with 10 items = the extra "Neue Woerter" lesson of a grammar topic.
- `L|emoji|line 1;line 2|question|answer|wrong|wrong or -|English|why` = read a card and answer.
- In `B` items, `sentence one // sentence two` gives another correct word order; `~` separates whole lines.
- `woerter.dict` holds the English meanings for the right margin (`lemma|English|forms`; the rules are at the top of the file). Words from `@words` lists are added automatically. `alt_woerter.lst` lists the words the site had before the books; every other word is marked NEU.

Build: `python build_topics.py`, then `python merge.py`.
