# cutthetells

Strip AI tells from writing without flattening it or inventing facts.

See [interactive examples](https://elorati.com/cutthetells/) or download the skill from the
[latest release](https://github.com/kylnor/cutthetells/releases/latest). Cut the Tells is an
[Elorati](https://elorati.com/) project.

cutthetells is a skill, not an app: a rulebook a capable model executes, with one stdlib Python
helper for the mechanical layer. Point it at an essay, a draft, or generated copy. It makes
the text read like a person wrote it, and it leaves the meaning and the voice alone.

## What it is not

**cutthetells is not a detector-bypass tool.** It will not iterate your text against GPTZero,
Turnitin, ZeroGPT, or Originality.ai scores. There is no rewrite-until-the-number-goes-green
loop, by design. That arms race produces mangled prose and teaches the writer nothing. Fix
the writing; ignore the score.

Several tools in this space ship a detector-evasion core. Every one of them was read during
the teardown that produced cutthetells, and every one of those cores was left out on purpose.

## The four passes

**Pass 1, deterministic scan.** No taste, no model, no network. `scripts/cutthetells_scan.py`
flags what can be flagged mechanically and cites the corpus study behind each severity tier
(Kobak et al. 2025 on 15M PubMed abstracts, Liang et al. 2024 on 950K papers). It reports.
It never rewrites.

```
python3 scripts/cutthetells_scan.py scan <file|->          # or --json
```

Every finding carries a **bar-tag** for how much license you have to act on it:

- `always` fix on a single instance. Paste-from-chat artifacts, sycophantic openers,
  invisible characters, unfilled placeholders.
- `cluster` fix only at density, 2 or more per paragraph. A lone "leverage" in otherwise
  human prose is not a confession. This is the single most important discipline in the tool.
- `context` a signal to reread, never an auto-fix. Connector density can prompt a reread; sentence-length uniformity is not scored.

**Pass 2, judged rewrite.** Where the taste lives. A supplied writing sample outranks every
default rule in the skill. The catalog in `references/ai-tells.md` covers vocabulary,
syntactic tells, rhetorical formulas, framing and stance tells, and structure. The rewrite
side carries its own constraint list: "human" moves the editor may never inject. Trading
generic AI phrasing for a recognizable humanizer voice is a new fingerprint, not the absence
of one.

**Pass 3, fidelity guard.** A humanizer is a persuasion amplifier. Making prose sound human
makes whatever it says land harder, including when it is wrong, so the fidelity layer is the
counterweight that makes the rest safe.

```
python3 scripts/cutthetells_scan.py compare <original> <revised>
```

It diffs facts between draft and rewrite, numbers, dates, proper names, URLs, citations, and
reports what the revision invented or dropped. On top of it sit the judgment checks a tool
cannot make: certainty is preserved, load-bearing caveats survive, no new specifics,
and no inversion or role-swap.

**Pass 4, reader review.** Runs every time after the fidelity check. The skill checks the
opening, headings, internal terms, and ending, plus badges or emoji where present. It can
show up to three suggestions anchored in the reader-facing wording. You decide which
edits to apply.

## Options

`--ban-emdash` treats every em and en dash as always-fix. **Off by default.** Out of the box
a dash is a cluster signal only. A global dash ban is a house style rule, not a property of
AI writing, and imposing one on an author who has always used dashes is the flattening this
tool exists to prevent. Turn it on if your publication bans them.

`--self-test` proves the scanner scores bad text bad and clean text clean. The restraint
checks are the point: over-editing clean prose is a bug, not a win.

```
python3 scripts/cutthetells_scan.py --self-test
```

## Install as a Claude skill

Clone into your skills directory and the skill is available by name:

```
git clone https://github.com/kylnor/cutthetells.git ~/.claude/skills/cutthetells
```

Then ask for it: "cut the tells in this draft", "kill the AI tells in this", "clean this copy".
`SKILL.md` is the rulebook the model reads; `references/` loads on demand.

Requires Python 3.10 or newer. Standard library only, no dependencies, no network calls.

## Attribution

cutthetells merges work from other open tools. Two are the direct sources for the current
catalog and detection layer:

- [`conorbronsdon/avoid-ai-writing`](https://github.com/conorbronsdon/avoid-ai-writing)
  (MIT, Copyright (c) 2026 Conor Bronsdon). The rhetorical and framing tell families in
  `references/ai-tells.md`, the "never inject these" editor constraints in `SKILL.md`, the
  AI-referrer URL parameter fingerprints, and the asymmetric normalization thresholds
  (zero-width characters flag at one, lookalike letters need two).
- [`mikiane/claude-watermark-cleaner`](https://github.com/mikiane/claude-watermark-cleaner).
  Concept adapted, reimplemented. The invisible-codepoint range table and the idea of
  locking fenced code, inline code, and URLs out of any text sweep. That repository carries
  no license file, so no code was copied from it: the Unicode ranges are public factual
  data, rewritten here with our own grouping and commentary.

cutthetells descends from a wider teardown of the open humanizer field.
`references/provenance.md` lists the first eight tools from the original teardown; the
second round's sources are credited above. Each entry records what the tool actually turned
out to be, and what cutthetells took from it or refused to.

## License

MIT. See `LICENSE`.

Sentence-length variance is not scored. Similar sentence lengths do not establish an AI tell, and shortening prose into fragments to alter a score makes it worse. Keep complete thoughts and endings that follow from the explanation.
