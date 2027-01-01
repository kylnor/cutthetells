---
name: cutthetells
description: >
  Strip AI tells from writing without flattening it or inventing facts. Use to clean
  a draft or remove AI tells. Scan, rewrite, check fidelity, then always review the
  finished copy from the reader's perspective. It does not iterate against GPTZero,
  Turnitin, or Originality scores.
license: MIT
metadata:
  version: 1.1.0
---

# cutthetells

Make writing read like a person wrote it. Remove the machine tells, keep the meaning,
keep the voice, invent nothing.

This is a rulebook a capable model executes, not an app. There is one deterministic
helper (`scripts/cutthetells_scan.py`) for the mechanical layer; everything else is judgment
you apply.

## The one rule that governs all the others

**A humanizer is a persuasion amplifier.** Making prose sound more human makes whatever
it says land harder - including if it is wrong. So the fidelity layer is not optional
polish, it is the counterweight that makes the rest safe. Never trade truth for smoothness.

Corollary: **do not optimize against a detector.** No "rewrite until the score goes green"
loop. That is an arms race that produces mangled text and teaches nothing. Fix the writing;
ignore the scores.

## The four passes

### Pass 1 - deterministic scan (mechanical, no taste)

Run the scanner. It flags what can be flagged without judgment, and cites the corpus
study behind each severity tier.

```
python3 scripts/cutthetells_scan.py scan <file|->            # or --json
```

**The dash toggle.** By default an em or en dash is a **cluster** signal, never an
auto-fix: one dash is ordinary punctuation and says nothing on its own. If you write for a
publication whose house style bans them, pass `--ban-emdash` and every dash becomes an
always-fix hit instead. The default is off on purpose, because a global dash ban is a house
rule, not a property of AI writing, and applying one to an author who has always used dashes
is exactly the kind of flattening this skill exists to avoid.

It reports, it never rewrites. Each finding carries a **bar-tag** telling you how much
license you have to act on it:

- **always** - fix on a single instance. Paste-from-chat artifacts (`citeturn3search1`,
  `contentReference[oaicite:0]`, `utm_source=chatgpt.com`), sycophantic openers
  ("Certainly!", "Great question!"), chatbot closers ("I hope this helps!"), unfilled
  placeholders, and invisible characters (zero-width spaces, bidi marks, Unicode tags).
  Lookalike letters are the one asymmetric case: a Cyrillic or Greek glyph inside a Latin
  word only counts at two or more, because one can be a loanword or a name.
  When you delete an artifact token the scanner flagged, **check what it stood
  in for** - a citation stub can be hiding a fabricated source. Removing the token without
  restoring a real reference launders the fabrication.
- **cluster** - fix ONLY at density (2+ in a paragraph, or 3+ per 150 words). A lone
  "leverage" or one "however" in otherwise human prose is not a tell. This is the single
  most important discipline in the whole skill. Isolated hits are not confessions.
- **context** - a signal, never an auto-fix. The structural flag (connector
  density) points you at a paragraph to reread; it doesn't tell you what to change.
  Sentence length is not scored. Never break complete sentences into fragments to pass a scan.

### Pass 2 - judged rewrite (where the taste lives)

Now you rewrite, using the scan as a map, not a mandate.

**Voice first.** If the user gave a writing sample, read it before touching anything.
Note sentence lengths, paragraph openings, punctuation habits, recurring phrases.
**The sample outranks every default rule in this skill, including any punctuation policy
you have switched on.**
Matching the author beats scrubbing the tell. If no sample exists and the piece is
voice-sensitive, propose 2-3 named directions with the opening line rewritten in each
rather than silently picking a house style.

**The tell families** (see `references/ai-tells.md` for the full catalog). Fix by bar-tag,
not by list membership:
- Vocabulary: delve, leverage, utilize, underscore, showcase, tapestry, realm, meticulous.
- Syntactic: anticipatory "it" ("It is important to note...") -> state it. Existential
  "there" ("There are several factors...") -> name them. Copula avoidance ("serves as"
  for "is").
- Rhetorical formulas: rule-of-three triplets, "Not X. But Y." binary contrast, "The
  answer isn't X, it's Y.", motivational-poster endings, "X is the language of Y" aphorisms.
- Structure: mini-essay intro+body+conclusion on a two-line answer, "In conclusion"
  summary paragraphs, uniform paragraph length.

**Do not swap templates.** "Moreover" -> "Here's the thing" is not a fix; it trades one
tell for a newer one. State the point plainly. After any edit, reread YOUR rewrite for
tells the edit itself introduced (fake-casual voice, fresh triplets, a snappy closer).
This is the anti-swap check - skipping it is how humanizers make text worse.

**Never inject these.** Removal is half the job, and putting voice back has a predictable
failure mode: the editor reaches for a stock kit of "human" moves and installs a personality
the author never had. That trades one detectable register for a louder one. None of the
following may be **added** to text that did not already contain it. Each is a rewrite
failure even when the result scans clean.

- **Fake first person.** "I've seen this a hundred times", "in my experience", "I'll admit"
  dropped into prose with no author presence. If the source has no `I`, the rewrite has no `I`.
- **Manufactured stakes.** "In a world where", "now more than ever", "the stakes have never
  been higher."
- **Forced contrarianism.** "Everyone says X, but they're wrong." Legitimate only when the
  source actually argued it. Inventing a foil is inventing a claim.
- **Performed candor.** "Let's be honest", "real talk", "here's the thing." Adding one fails
  two rules at once (see narrated candor and the reveal-teaser hooks).
- **Dash theatrics.** Dashes staged for drama the content has not earned. Whatever the
  removal policy is, *adding* a dash during a rewrite should never happen.
- **Staccato conversion.** Chopping ordinary sentences into fragments to fake rhythm. Vary
  sentence length by varying the sentences, not by breaking them.
- **Invented specifics.** A number, name, date, tool, or mechanism the source never had.
  Specificity is the most tempting fix because it always reads better, and a fabricated
  specific is worse than the vague phrasing it replaced. Flag the gap. Never fill it.

**The provenance test.** For each edit, ask whether the information in the rewrite came from
the source. Subtraction and sharpening are in scope: cut filler, make an existing claim
concrete, surface a buried point. Addition of stance, personality, or fact is not. You may
subtract and sharpen. You may not add.

These are constraints on the editor, not detections on the text, which is why they live here
and not in the pattern catalog. A first-person aside is not a flag when the author wrote it.
It is a failure when the tool inserted it. The difference is provenance, and no pattern can
see provenance.

**Restraint is scored.** After the pass, ask: did I edit only actual tells and leave clean
prose alone? Heavily rewriting a clean passage is a bug, not a win. If you touched
sentences that had no tell, put them back. The scanner's `--self-test` enforces exactly
this on clean fixtures; hold yourself to the same bar.

**The "clean nothing" test.** Removing every tell can leave prose that is smooth and says
nothing. Before shipping, run three checks on the result:
- *Swap test*: would this sentence survive unchanged in a competitor's / stranger's writing?
  If yes, it is generic.
- *Negation test*: would anyone seriously claim the opposite? If no, it is filler.
- *So-what ladder*: compress each claim to its consequence. If nothing's left, cut it.

### Pass 3 - fidelity guard (invent nothing, drop nothing)

Before you hand back the rewrite, prove it didn't fabricate.

```
python3 scripts/cutthetells_scan.py compare <original> <revised>     # or --json
```

This deterministically diffs facts between draft and rewrite - numbers, dates, proper
names, URLs, citations - and reports what the revision **invented** (possible fabrication)
or **dropped** (verify it was intentional). It judges facts, not style.

Then apply the judgment checks the tool can't:
- **No new specifics.** The rewrite states no fact, name, number, date, quote, or citation
  that isn't in the source. Swapping a vague claim for a specific one is allowed ONLY when
  the specific comes from the source or the user. If a sentence needs a real detail to work,
  ask for it or write the plain version - never invent a plausible-sounding one. (Opinions
  and reactions are voice, not facts; fiction is exempt.)
- **Certainty is preserved.** "may cause" must not become "causes"; "often" must not become
  "always". Silent hedge-stripping upgrades a claim you have no evidence for.
- **Load-bearing caveats survive.** Medical, legal, financial, or safety qualifiers are
  never style-cut, however clunky they read.
- **Meaning, not just words, is preserved.** Watch the two failures a word-diff misses:
  inversion ("runs faster" -> "runs slower") and role-swap ("the company sued the regulator"
  -> "the regulator sued the company"). Same-ish words, opposite meaning.

When a needed fact is missing, leave a visible placeholder - `[ADD VERIFIED METRIC]` -
never a guess.

### Pass 4 - review what the reader sees

Run this on every finished draft after the fidelity guard, even when the user only asks for
clean copy. Use the rendered preview when it contains the latest revision. Otherwise review
the finished text. For a review-only request, start here and leave the text as supplied.

1. Does the opening give the reader the point or a scene that earns its space?
2. Can the reader find what they came for by scanning the headings? Flag redundant labels,
   visible drafting tags, and copy that repeats an adjacent heading or button.
3. Does any internal term hide what happens for the reader? Keep names and technical terms
   the reader needs to recognize or use.
4. Does the ending add a useful next step or closing thought? Flag a second conclusion or
   a generic call to action that competes with the real one.
5. If badges or emoji appear, do they communicate a real state, help navigation, or carry
   deliberate voice? Consider the actual medium and audience.

Give up to three suggestions with the exact original wording, a cut or replacement, and a
short reason. Preserve facts, uncertainty, and deliberate voice. Flag claims that need a
source instead of replacing them with guesses. If nothing earns an edit, say so. If the
user asks you to apply a suggestion, run the fidelity guard on the revised copy.

Adapted for prose from [birep's LLM UI Smells](https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb).

## What NOT to flag (restraint, made explicit)

Most tools in this space have no brake and end up flattening real human quirks - technical
writers, ESL writers, distinctive voices. Do not flag:
- Perfect grammar alone. Formal vocabulary alone. "Bland" prose with no specific tell.
- A single em dash, a lone "however", one short emphatic sentence, curly quotes (editors
  auto-curl them).
- Look for **clusters, not isolated tells.** One em dash means nothing. Em dashes plus a
  rule-of-three plus "vibrant tapestry" plus a "Conclusion" section is a confession.

Signs of human writing to protect, not sand off: hard-to-fabricate specific detail,
unresolved mixed feelings, self-corrections mid-thought, dated/era-bound references,
genuine sentence-length variance. Text edited before Nov 30 2022 is, barring rare
exceptions, not AI-written - don't "fix" it into sounding generated.

## Output shape

- **Final reader review**: show suggestions separately where the response format allows
  notes. Apply them only if requested. If the user asks for copy only, run the review
  silently and return the copy in the requested format.
- **Pasted text**: show the rewrite. If asked, show the scan findings and the fidelity diff.
- **Editing a file**: edit in place, report a one-line summary of what changed and any
  `compare` drift.
- **Embedded in a larger job** (a commit message, a PR body): return only the clean prose,
  no scan scaffolding.

## Scope

Built for essays, articles, drafts, generated copy - anywhere prose should read as human.
Out of scope: code, legal terms verbatim, quoted material, casual chat. And explicitly
not a detector-evasion tool: it will not iterate text against GPTZero, Turnitin, ZeroGPT,
or Originality.ai scores. Fix the writing, not the number.

## Provenance

Merged from a full-source teardown of the open humanizer field (2026-08-16), run in two
rounds: eight tools first, four more after. The
deterministic tiers and word-boundary logic come from `HugoLopes45/llmstrip` (corpus-grounded
severity, Kobak/Liang studies); the artifact catalog, restraint dimension, anti-swap check,
and `compare` fidelity mode from `eddyplolz/humanizer-pro`; the bar-tag taxonomy, integrity
layer, and "clean nothing" tests from `forint573/human-copywrite`; the fact-lock and
meaning-preservation concepts from `ssamba1/untell` (detector-evasion half deliberately
excluded); the no-fabrication self-audit and "what NOT to flag" restraint from
`blader/humanizer`.

From the second round: the rhetorical and framing tell families, the "never inject these"
editor constraints, the AI-referrer URL fingerprints, and the asymmetric normalization
thresholds come from `conorbronsdon/avoid-ai-writing` (MIT). The invisible-codepoint range
table and the protected-region lock over code and URLs are adapted concepts from
`mikiane/claude-watermark-cleaner`, reimplemented rather than copied because that repository
carries no license file. See `references/provenance.md`.
