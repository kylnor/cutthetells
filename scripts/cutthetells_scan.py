#!/usr/bin/env python3
"""cutthetells_scan - deterministic AI-tell scanner. Stdlib only, no network, no model.

This is pass 1 of the cutthetells pipeline: the fast, mechanical layer that runs before
any LLM judgment. It flags what can be flagged without taste, and gets out of the way.

It does NOT rewrite. It reports. Every hit is a warning, not a verdict - the LLM pass
(driven by SKILL.md) decides what to actually change, governed by the bar-tags below.

Severity tiers are corpus-grounded where a source exists (excess-frequency vs a
pre-ChatGPT baseline), not vibes. Sources cited inline.

Modes:
  scan     <path|->              flag tells in a file or stdin
  compare  <original> <revised>  fact-drift guard: did a rewrite invent/drop a fact?
  --self-test                    prove the scanner scores bad text bad and clean text clean
  --json                         machine-readable output
  --ban-emdash                   opt in to a house ban on em/en dashes (off by default)

Bar-tags (borrowed from human-copywrite): how confident a hit is.
  always   fix on a single instance (artifacts, sycophancy, invisible chars, invented specifics)
  cluster  fix only at density (2+/paragraph or 3+/150 words) - a lone one is fine
  context  a signal, never auto-fix - needs a human/LLM to judge in context
"""
import sys, re, json, argparse, statistics
from dataclasses import dataclass, field, asdict

# ---------------------------------------------------------------------------
# Word / phrase rules. tier drives severity; bar drives auto-fix confidence.
# repl="" means delete; repl=None means flag-only (needs judgment).
# source cites the corpus study behind the tier where one exists.
# ---------------------------------------------------------------------------
@dataclass
class Rule:
    pat: str          # lowercase phrase to match (word-boundaried)
    tier: str         # critical | high | medium | low
    bar: str          # always | cluster | context
    repl: str | None  # suggested replacement; "" = delete; None = flag only
    note: str = ""
    source: str = ""

WORD_RULES = [
    # --- critical: highest excess-frequency, near-zero false positive ---
    Rule("delve", "critical", "cluster", "dig", "25x excess vs pre-2023 baseline", "Kobak et al. 2025, Science Advances (15M PubMed abstracts)"),
    Rule("delving", "critical", "cluster", "digging", "", "Kobak et al. 2025"),
    Rule("delves", "critical", "cluster", "digs", "", "Kobak et al. 2025"),
    Rule("delved", "critical", "cluster", "dug", "", "Kobak et al. 2025"),
    # sycophantic openers / chatbot closers - paste-from-chat tells, delete on sight
    Rule("certainly!", "critical", "always", "", "chatbot opener", "Juzek & Ward 2025 (RLHF sycophancy)"),
    Rule("great question!", "critical", "always", "", "chatbot opener", "Juzek & Ward 2025"),
    Rule("absolutely!", "critical", "always", "", "chatbot opener", "Juzek & Ward 2025"),
    Rule("i'd be happy to", "critical", "always", "", "chatbot opener", "Juzek & Ward 2025"),
    Rule("i hope this helps", "critical", "always", "", "chatbot closer", "Juzek & Ward 2025"),
    # position-sensitive: as a sign-off line these are chatbot closers, but mid-prose
    # ("let me know if Tuesday works") they are ordinary human scheduling language -
    # so bar=context (judge placement), never auto-delete on sight.
    Rule("let me know if", "critical", "context", None, "chatbot closer WHEN a sign-off; human when mid-prose", "Juzek & Ward 2025"),
    Rule("feel free to", "critical", "context", None, "chatbot closer WHEN a sign-off; human when mid-prose", "Juzek & Ward 2025"),
    # --- high ---
    Rule("leverage", "high", "cluster", "use", "", "Liang et al. 2024 (950K papers)"),
    Rule("leveraging", "high", "cluster", "using", "", "Liang et al. 2024"),
    Rule("utilize", "high", "cluster", "use", "", "Liang et al. 2024"),
    Rule("utilizing", "high", "cluster", "using", "", "Liang et al. 2024"),
    Rule("underscore", "high", "cluster", "show", "", "Liang et al. 2024"),
    Rule("underscores", "high", "cluster", "shows", "", "Liang et al. 2024"),
    Rule("showcase", "high", "cluster", "show", "", "Liang et al. 2024"),
    Rule("showcasing", "high", "cluster", "showing", "", "Liang et al. 2024"),
    Rule("meticulous", "high", "cluster", "careful", "", "Liang et al. 2024"),
    Rule("meticulously", "high", "cluster", "carefully", "", "Liang et al. 2024"),
    Rule("intricate", "high", "cluster", "complex", "", "Liang et al. 2024"),
    Rule("realm", "high", "cluster", "area", "", "Liang et al. 2024"),
    Rule("pivotal", "high", "cluster", "key", "", "Liang et al. 2024"),
    Rule("tapestry", "high", "cluster", "mix", "", "Liang et al. 2024"),
    Rule("testament", "high", "cluster", None, "'a testament to' -> state what it shows", "Liang et al. 2024"),
    Rule("facilitate", "high", "cluster", "help", "", "Liang et al. 2024"),
    Rule("endeavor", "high", "cluster", "try", "", "Liang et al. 2024"),
    Rule("commence", "high", "cluster", "start", "", "Liang et al. 2024"),
    Rule("streamline", "high", "cluster", "simplify", "", "Liang et al. 2024"),
    # --- medium ---
    Rule("comprehensive", "medium", "cluster", "thorough", "", "Liang et al. 2024"),
    Rule("crucial", "medium", "cluster", "important", "", "Liang et al. 2024"),
    Rule("robust", "medium", "cluster", "solid", "", "Liang et al. 2024"),
    Rule("seamless", "medium", "cluster", "smooth", "", "Liang et al. 2024"),
    Rule("seamlessly", "medium", "cluster", "smoothly", "", "Liang et al. 2024"),
    Rule("multifaceted", "medium", "cluster", None, "", "Liang et al. 2024"),
    Rule("vibrant", "medium", "cluster", None, "", "Liang et al. 2024"),
    Rule("groundbreaking", "medium", "cluster", "new", "", "Liang et al. 2024"),
    Rule("cutting-edge", "medium", "cluster", "modern", "", "Liang et al. 2024"),
    Rule("game-changer", "medium", "cluster", None, "marketing filler", "Liang et al. 2024"),
    Rule("insights", "medium", "cluster", None, "often empty; name the actual finding", "Liang et al. 2024"),
    Rule("evolving landscape", "medium", "always", None, "formula", "Rosenfeld 2024"),
    Rule("navigate the", "medium", "cluster", None, "'navigate the complexities of' formula", ""),
    # --- low: discourse connectors, hedges, filler ---
    Rule("moreover", "low", "cluster", "also", "", "Rosenfeld 2024"),
    Rule("furthermore", "low", "cluster", "also", "", "Rosenfeld 2024"),
    Rule("additionally", "low", "cluster", "also", "", "Rosenfeld 2024"),
    Rule("subsequently", "low", "cluster", "then", "", "Rosenfeld 2024"),
    Rule("in conclusion", "low", "always", None, "cut the summary paragraph", "Rosenfeld 2024"),
    Rule("it is worth noting that", "low", "always", "", "hedge; state it", ""),
    Rule("it is important to note that", "low", "always", "", "hedge; state it", ""),
    Rule("in order to", "low", "cluster", "to", "", ""),
    Rule("due to the fact that", "low", "cluster", "because", "", ""),
    Rule("could potentially", "low", "cluster", "could", "", ""),
]

# ---------------------------------------------------------------------------
# Artifact rules: paste-from-chat tokens. ALWAYS-fix. These are regex because
# they carry variable IDs. Deleting the token without checking what it stood in
# for can hide a fabricated source - so bar is 'always' but note warns to verify.
# (catalog from humanizer-pro / eddyplolz)
# ---------------------------------------------------------------------------
ARTIFACT_RULES = [
    (r"(?:cite)?turn\d+(?:search|image|news|file|view)\d+", "ChatGPT citation stub - VERIFY the source it hid"),
    (r":?contentReference\[oaicite:\d+\]\{index=\d+\}", "ChatGPT oaicite reference - VERIFY source"),
    (r"\boai_citation\b[^\s]*", "ChatGPT oai_citation token - VERIFY source"),
    (r"\[(?:web|attached_file|attachment):\d+\]", "Perplexity citation stub - VERIFY source"),
    (r"<grok-card\b[^>]*>", "Grok card markup"),
    (r"\bgrok_card\b", "Grok card token"),
    (r"【\d+†[^】]*】", "lenticular-bracket citation stub"),
    # AI-referrer tracking params. The host is the signature, not the query string:
    # strip only this parameter and leave functional params (?page=2) alone.
    (r"utm_source=(?:chatgpt\.com|openai(?:\.com)?|copilot\.com|claude\.ai|perplexity\.ai|gemini\.google\.com)",
     "AI-tool tracking param in a pasted URL - strip the param, keep the link"),
    (r"referrer=grok\.com", "AI-tool referrer param in a pasted URL - strip the param, keep the link"),
    # unfilled slot-fillers: bracketed template verbs, XX dates, and comment TODOs
    # the lookahead spares markdown links: [Add to cart](url) is a link, not a slot
    (r"\[(?:Your|Insert|Add|Enter|Describe|Specify|Choose)\b[^\]\n]*\](?!\()", "unfilled placeholder"),
    (r"\b20\d{2}-XX-XX\b", "unfilled date placeholder"),
    (r"<!--\s*(?:add|fill in|todo|insert)\b[^>]*-->", "unfilled placeholder comment"),
    (r"\bas an ai language model\b", "assistant self-reference leaked into prose"),
    (r"\bas of my (?:last )?(?:knowledge|training) (?:cut[- ]?off|update)\b", "training-cutoff disclaimer"),
]

EMDASH = re.compile(r"[—–]")  # em / en dash - see --ban-emdash

# ---------------------------------------------------------------------------
# THE PROTECTED-REGION GUARD. One implementation, used by every pass that
# reads prose: word rules, dashes, and the invisible-character scan.
# Regions that are not prose (fenced code, inline code, URLs, mailto links,
# template placeholders) get blanked so nothing inside them can fire.
# Offsets are preserved, so a match in the masked copy indexes the original.
#
# `mask_urls=False` is the one deliberate opt-out: the AI-referrer artifact
# rules exist to find a tracking param that only ever lives inside a URL, so
# masking URLs there would blind the rule to its own target.
# (word-boundary + span-exclusion logic from llmstrip; locking code and URLs out
# of a text sweep is the concept from claude-watermark-cleaner's LOCK_RE. The
# patterns below are our own, derived independently; no expression was copied.)
#
# Known limitation, accepted: an unclosed fence masks nothing, because the fence
# pattern requires a matching closing delimiter to form a span.
# ---------------------------------------------------------------------------
# The fence delimiter is captured and back-referenced, so a run of backticks can
# only be closed by the identical run and never by a tilde fence.
_FENCE_RE = re.compile(r"(?ms)^ {0,3}(?P<f>`{3,}|~{3,}).*?^ {0,3}(?P=f)[ \t]*$")
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_URL_RE = re.compile(r"(?:https?://|mailto:)[^\s<>)\"\]]+")
_TEMPLATE_RE = re.compile(r"\{\{[^\n{}]*\}\}|\$\{[^\n{}]*\}")

def _mask_spans(text, mask_urls=True):
    """Return a copy of text with non-prose regions replaced by spaces, so
    offsets stay identical but matches inside them can't fire."""
    out = list(text)
    def blank(m):
        for i in range(m.start(), m.end()):
            if out[i] != "\n":
                out[i] = " "
    for rx in (_FENCE_RE, _INLINE_CODE_RE, _TEMPLATE_RE):
        for m in rx.finditer(text):
            blank(m)
    if mask_urls:
        for m in _URL_RE.finditer(text):
            blank(m)
    return "".join(out)

def _word_iter(phrase, haystack):
    """Yield (start,end) of phrase in haystack at word boundaries, case-insensitive.
    Handles multi-word phrases; boundary = non-alnum on both sides."""
    ph = re.escape(phrase)
    # \b doesn't play nice with leading/trailing punctuation like 'certainly!', so
    # build boundaries manually: require non-word char (or string edge) around alnum edges.
    left = r"(?<![\w])" if phrase[0].isalnum() else ""
    right = r"(?![\w])" if phrase[-1].isalnum() else ""
    for m in re.finditer(left + ph + right, haystack, re.IGNORECASE):
        yield m.start(), m.end()

@dataclass
class Finding:
    line: int
    col: int
    tier: str
    bar: str
    match: str
    suggest: str | None
    note: str
    source: str
    kind: str  # word | artifact | emdash | structural

def _linecol(text, idx):
    pre = text[:idx]
    line = pre.count("\n") + 1
    col = idx - (pre.rfind("\n"))  # 1-based within line
    return line, col

def scan_text(text, ban_emdash=False):
    findings = []
    masked = _mask_spans(text)
    # word/phrase rules against the masked copy (offsets aligned to original)
    for r in WORD_RULES:
        for s, e in _word_iter(r.pat, masked):
            line, col = _linecol(text, s)
            findings.append(Finding(line, col, r.tier, r.bar, text[s:e],
                                    r.repl if r.repl != "" else "(delete)",
                                    r.note, r.source, "word"))
    # artifacts through the guard with URLs left visible: an AI-referrer param
    # lives inside a URL by definition, but a citation stub quoted inside a code
    # fence is documentation, not a leak.
    artifact_view = _mask_spans(text, mask_urls=False)
    for pat, note in ARTIFACT_RULES:
        for m in re.finditer(pat, artifact_view, re.IGNORECASE):
            line, col = _linecol(text, m.start())
            findings.append(Finding(line, col, "critical", "always", m.group(0),
                                    "(remove; verify source)", note, "", "artifact"))
    # em/en dashes (masked - don't flag inside code).
    # Default is cluster: a lone dash is ordinary punctuation, and only a pile of
    # them alongside other tells means anything. Publications with a house ban on
    # dashes turn that off with --ban-emdash, which promotes the hit to always-fix.
    for m in EMDASH.finditer(masked):
        line, col = _linecol(text, m.start())
        if ban_emdash:
            tier, bar = "high", "always"
            note = "--ban-emdash is on: dashes are always-fix in this run"
        else:
            tier, bar = "medium", "cluster"
            note = "dash: a cluster signal, not a tell on its own (see --ban-emdash)"
        findings.append(Finding(line, col, tier, bar, text[m.start()],
                                "period / comma / colon / parens / restructure",
                                note, "", "emdash"))
    findings.extend(_unicode_scan(text))
    findings.extend(_structural(text))
    findings.sort(key=lambda f: (f.line, f.col))
    return findings

# ---------------------------------------------------------------------------
# structural checks (from llmstrip): connector density + low burstiness.
# These catch what word-lists miss. bar=context - a signal, never auto-fix.
# ---------------------------------------------------------------------------
_CONNECTORS = ("however", "moreover", "furthermore", "additionally", "therefore",
               "consequently", "thus", "hence", "nevertheless", "nonetheless")
_SENT_SPLIT = re.compile(r"[.!?]+(?:\s+|$)")

def _structural(text):
    out = []
    paras = re.split(r"\n\s*\n", text)
    offset = 0
    for p in paras:
        pstart = text.find(p, offset) if p.strip() else offset
        offset = pstart + len(p)
        low = p.lower()
        conn = sum(low.count(c) for c in _CONNECTORS)
        if conn >= 3:
            line, col = _linecol(text, pstart)
            out.append(Finding(line, 1, "medium", "context", f"{conn} discourse connectors",
                               None, "connector density >=3 reads as machine transitions",
                               "Rosenfeld 2024", "structural"))
        sents = [s for s in _SENT_SPLIT.split(p) if len(s.split()) > 2]
        if len(sents) >= 4:
            lens = [len(s.split()) for s in sents]
            if statistics.mean(lens) > 5 and statistics.pstdev(lens) < 3.0:
                line, col = _linecol(text, pstart)
                out.append(Finding(line, 1, "medium", "context",
                                   f"sentence-length stdev {statistics.pstdev(lens):.1f}",
                                   None, "uniform sentence length = low burstiness (LLM tell)",
                                   "Rosenfeld 2024", "structural"))
    return out

# ---------------------------------------------------------------------------
# Invisible characters and lookalike letters.
#
# Concept adapted from mikiane/claude-watermark-cleaner (no LICENSE file, French
# comments): the codepoint set below is a factual list of Unicode ranges,
# reimplemented here with our own grouping and commentary, not copied.
# Threshold rationale from conorbronsdon/avoid-ai-writing detector/patterns.js.
#
# Why the two thresholds are asymmetric: nobody types a zero-width space into
# their own prose, so one is near-dispositive. A single Cyrillic or Greek letter
# inside a Latin word can be a loanword, a name, or a Markdown artifact, so a
# lookalike needs a second one before it means anything.
#
# Detection only. This reports what to delete; it never edits the file.
# ---------------------------------------------------------------------------
INVISIBLE_RANGES = (
    # Formatting marks that render as nothing at all
    (0x00AD, 0x00AD),    # soft hyphen
    (0x034F, 0x034F),    # combining grapheme joiner
    (0x115F, 0x1160),    # Hangul choseong / jungseong fillers
    (0x17B4, 0x17B5),    # Khmer inherent vowels, invisible by design
    (0x3164, 0x3164),    # Hangul filler
    (0xFFA0, 0xFFA0),    # halfwidth Hangul filler
    # Zero-width joiners, non-joiners and the byte-order mark
    (0x200B, 0x200D),    # zero-width space, non-joiner, joiner
    (0x2060, 0x2064),    # word joiner and invisible math operators
    (0xFEFF, 0xFEFF),    # zero-width no-break space, also the BOM
    # Bidirectional controls: reorder text without showing anything
    (0x061C, 0x061C),    # Arabic letter mark
    (0x200E, 0x200F),    # left-to-right and right-to-left marks
    (0x202A, 0x202E),    # bidi embeddings and overrides
    (0x2066, 0x2069),    # bidi isolates
    # Variation and annotation controls
    (0x180B, 0x180F),    # Mongolian free variation selectors and separator
    (0x2065, 0x2065),    # unassigned, reserved, should never appear
    (0x206A, 0x206F),    # deprecated shaping and digit-form controls
    (0xFFF9, 0xFFFB),    # interlinear annotation anchors
    (0xFE00, 0xFE0F),    # variation selectors 1-16
    # Tag characters: a full invisible ASCII alphabet, the classic carrier for
    # a hidden payload smuggled inside ordinary-looking text
    (0xE0000, 0xE007F),
)

# Letters that are visually identical (or near enough) to a Latin letter.
# Presence inside an otherwise-Latin word is the signal; we do not substitute.
_CYRILLIC = (0x0400, 0x04FF)
_GREEK = (0x0370, 0x03FF)
_LATIN_RE = re.compile(r"[A-Za-z]")
_TOKEN_RE = re.compile(r"\w+", re.UNICODE)

def _is_invisible(ch):
    cp = ord(ch)
    return any(lo <= cp <= hi for lo, hi in INVISIBLE_RANGES)

def _is_lookalike(ch):
    cp = ord(ch)
    return _CYRILLIC[0] <= cp <= _CYRILLIC[1] or _GREEK[0] <= cp <= _GREEK[1]

def _unicode_scan(text):
    """Findings for invisible characters and lookalike-letter swaps in prose.

    Runs against the shared protected-region guard, so a zero-width space
    demonstrated inside a fenced code block or a URL is documentation, not a leak.
    """
    out = []
    prose = _mask_spans(text)
    # zero-width and friends: threshold is > 0, so every hit is reported
    for i, ch in enumerate(prose):
        if _is_invisible(ch):
            line, col = _linecol(text, i)
            out.append(Finding(line, col, "critical", "always",
                               f"U+{ord(ch):04X}", "(delete the invisible character)",
                               "invisible character in prose; humans do not type these",
                               "avoid-ai-writing detector/patterns.js normalization flag",
                               "unicode"))
    # lookalike letters: threshold is >= 2, reported as one aggregate finding
    swaps = []
    for m in _TOKEN_RE.finditer(prose):
        tok = m.group(0)
        if not _LATIN_RE.search(tok):
            continue  # a wholly Cyrillic or Greek word is just that language
        for off, ch in enumerate(tok):
            if _is_lookalike(ch):
                swaps.append((m.start() + off, ch))
    if len(swaps) >= 2:
        line, col = _linecol(text, swaps[0][0])
        chars = ", ".join(f"U+{ord(c):04X}" for _, c in swaps[:6])
        out.append(Finding(line, col, "high", "always",
                           f"{len(swaps)} lookalike letters in Latin words ({chars})",
                           "(retype the affected words from your own keyboard)",
                           "Cyrillic/Greek glyphs inside Latin words; one can be innocent, two is not",
                           "avoid-ai-writing detector/patterns.js normalization flag",
                           "unicode"))
    return out

# ---------------------------------------------------------------------------
# compare / fact-drift guard (concept from untell + humanizer-pro --compare).
# Deterministic: extract facts from both, report what the revision dropped or
# invented. Does NOT judge style. This is the no-fabrication tripwire.
# ---------------------------------------------------------------------------
_FACT_PATTERNS = {
    "number": r"(?<![\w.])[-+]?\d[\d,]*(?:\.\d+)?%?",
    "date": r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}(?:,?\s+\d{4})?\b|\b\d{4}-\d{2}-\d{2}\b",
    "url": r"https?://[^\s)]+",
    "capname": r"\b(?:[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b",  # multi-word proper nouns
    "citation": r"\[[0-9]+\]|\(?[A-Z][a-z]+(?:\s+et al\.?)?,?\s+\d{4}\)?",
}

def _facts(text):
    out = {}
    for k, pat in _FACT_PATTERNS.items():
        out[k] = set(m.group(0).strip() for m in re.finditer(pat, text))
    return out

def compare(orig, rev):
    fo, fr = _facts(orig), _facts(rev)
    report = {"dropped": {}, "invented": {}}
    for k in _FACT_PATTERNS:
        dropped = sorted(fo[k] - fr[k])
        invented = sorted(fr[k] - fo[k])
        if dropped:
            report["dropped"][k] = dropped
        if invented:
            report["invented"][k] = invented
    return report

# ---------------------------------------------------------------------------
# self-test: the restraint discipline (from humanizer-pro / human-copywrite).
# Prove the scanner flags slop AND leaves clean human prose nearly alone.
# ---------------------------------------------------------------------------
SLOP_FIXTURE = """Certainly! Let me delve into this comprehensive and robust framework.

Moreover, it is important to note that we leverage cutting-edge tools. Furthermore, this serves as a testament to our meticulous approach. Additionally, the vibrant tapestry of insights showcases a pivotal shift.

I hope this helps! Let me know if you need anything. utm_source=chatgpt.com"""

CLEAN_FIXTURE = """I rebuilt the parser last night. It broke twice before I found the off-by-one
in the offset math - a stray byte from a multibyte character. Fixed it, shipped it,
went to bed. The tests pass now. Whether they cover the Turkish-i case is another
question, and I doubt they do."""

def self_test():
    ok = True
    slop = scan_text(SLOP_FIXTURE)
    clean = scan_text(CLEAN_FIXTURE)
    slop_crit = [f for f in slop if f.tier == "critical"]
    clean_alwaysfix = [f for f in clean if f.bar == "always"]
    checks = [
        ("slop fixture flags >=8 tells", len(slop) >= 8, len(slop)),
        ("slop fixture flags critical tells", len(slop_crit) >= 2, len(slop_crit)),
        ("slop fixture catches the artifact", any(f.kind == "artifact" for f in slop), None),
        ("RESTRAINT: clean prose has 0 always-fix hits", len(clean_alwaysfix) == 0, len(clean_alwaysfix)),
        ("RESTRAINT: clean prose has <=1 total hit", len(clean) <= 1, len(clean)),
    ]
    for name, passed, got in checks:
        mark = "PASS" if passed else "FAIL"
        extra = "" if got is None else f" (got {got})"
        print(f"  [{mark}] {name}{extra}")
        ok = ok and passed
    # compare tripwire
    drift = compare("We saw 12 sales in 2024, per Smith et al., 2023.",
                    "We saw 40 sales, a huge jump.")
    inv = drift["invented"].get("number", [])
    drp = drift["dropped"].get("citation", [])
    c1 = "40" in inv
    c2 = bool(drp)
    print(f"  [{'PASS' if c1 else 'FAIL'}] compare: catches invented number 40 (got {inv})")
    print(f"  [{'PASS' if c2 else 'FAIL'}] compare: catches dropped citation (got {drp})")
    ok = ok and c1 and c2
    print("\n" + ("ALL PASS" if ok else "FAILURES ABOVE"))
    return 0 if ok else 1

# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="cutthetells deterministic AI-tell scanner")
    sub = ap.add_subparsers(dest="cmd")
    sp = sub.add_parser("scan"); sp.add_argument("path"); sp.add_argument("--json", action="store_true")
    sp.add_argument("--ban-emdash", action="store_true",
                    help="treat every em/en dash as always-fix (off by default: dashes are a cluster signal)")
    cp = sub.add_parser("compare"); cp.add_argument("original"); cp.add_argument("revised"); cp.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        sys.exit(self_test())
    if args.cmd == "scan":
        text = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
        findings = scan_text(text, ban_emdash=args.ban_emdash)
        if args.json:
            print(json.dumps({"schema": "cutthetells.v1", "findings": [asdict(f) for f in findings]}, indent=2))
        else:
            if not findings:
                print("clean - no tells flagged.")
            for f in findings:
                sug = f" -> {f.suggest}" if f.suggest else ""
                src = f"  [{f.source}]" if f.source else ""
                print(f"{f.line}:{f.col}  {f.tier:8} {f.bar:7} {f.kind:10} {f.match!r}{sug}{src}")
            if findings:
                tally = {}
                for f in findings: tally[f.tier] = tally.get(f.tier, 0) + 1
                print(f"\n{len(findings)} findings: " + ", ".join(f"{v} {k}" for k, v in tally.items()))
        return
    if args.cmd == "compare":
        o = open(args.original, encoding="utf-8").read()
        r = open(args.revised, encoding="utf-8").read()
        rep = compare(o, r)
        if args.json:
            print(json.dumps({"schema": "cutthetells-compare.v1", **rep}, indent=2))
        else:
            if not rep["dropped"] and not rep["invented"]:
                print("no fact drift - numbers, dates, names, urls, citations all preserved.")
            if rep["invented"]:
                print("INVENTED (in revision, not in original - possible fabrication):")
                for k, v in rep["invented"].items(): print(f"  {k}: {v}")
            if rep["dropped"]:
                print("DROPPED (in original, gone from revision - verify intentional):")
                for k, v in rep["dropped"].items(): print(f"  {k}: {v}")
        return
    ap.print_help()

if __name__ == "__main__":
    main()
