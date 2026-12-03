# cutthetells provenance - what came from where

Built 2026-08-16 from a complete-source teardown of eight open-source humanizer tools.
Every repo was cloned and read in full (not the README - the actual files), per the
"download the entire repo" rule. Findings below are what survived that read.

## The eight, ranked

| Tool | Verdict | What it actually is |
|------|---------|---------------------|
| `ssamba1/untell` | Rigorous | Claude skill + Python lib. Sentinel fact-lock, NLI/role-swap/hedge meaning gates. Detector-evasion half excluded. |
| `forint573/human-copywrite` (repo: miAI-Humanizer-Skill-Awesome) | Rigorous | Agent skill + stdlib scanner + self-test harness (68/68 CI). Bar-tag taxonomy, integrity module, "clean nothing" tests. |
| `eddyplolz/humanizer-pro` | Rigorous | Agent skill + stdlib CLI (verified: builds, runs, matches README). Artifact sweep, restraint dimension + regression test, `--compare` fidelity. MIT rebuild of blader. |
| `blader/humanizer` | Solid | Single SKILL.md, Wikipedia "Signs of AI writing"-grounded. No-fabrication audit, "what NOT to flag", voice-outranks-style. The origin the three above descend from. |
| `DadaNanjesha/AI-Text-Humanizer-App` | Thin, honest | Streamlit + spaCy/WordNet. One real idea: embedding-gated synonym selection. Author already abandoning it. |
| `Firdavs-coder/ai_humanizer` | Slop + 1 | Streamlit + Ollama. Real Ollama wiring but a params bug likely makes its one knob inert; "typos" perturbation injects machine-glitch noise. Salvage: two-stage shape, burstiness-as-signal. |
| `mabdullahab614-alt/phantom-writer` | Theater | Static HTML demo. "AI probability" = 3 hardcoded buckets gated on the word *furthermore*; "burstiness index" = `Math.random()`; 1.5MB detector model never loaded. Nothing salvaged. |
| `HugoLopes45/llmstrip` | Rigorous (deterministic) | Rust CLI, 122/122 tests. Corpus-grounded severity tiers with citations. Note: pitched as "regex + AST" - it is neither (substring matching, no parser). |

## The second round, four more

Read 2026-08-16, after the eight above. No repo appears in both sets, so twelve in total.

| Tool | Verdict | What it actually is |
|------|---------|---------------------|
| `conorbronsdon/avoid-ai-writing` (MIT, Conor Bronsdon) | Merged | The deepest tell catalog in the field, and the carve-outs are the strength: it names when a pattern is legitimate, and reverted its own narrated-candor detector because no regex tight enough to spare the carve-outs still matched the tell. Source of the rhetorical and framing families, the "never inject these" editor constraints, the AI-referrer URL fingerprints, and the asymmetric normalization thresholds. |
| `mikiane/claude-watermark-cleaner` (NO license file, French comments) | Adapted concept | Two ideas worth having: a well-chosen invisible-codepoint range table, and locking fenced code, inline code, and URLs out of a text sweep before anything runs. Both reimplemented from scratch, since the absence of a license means nothing may be copied. Its rephrasing half (Ollama / Codex driven) is out of scope. |
| `avectats7/anti-ai-writing` (MIT, Tato Polanco) | Skipped | Subsumed. Nothing it covers is absent from the merged catalog. |
| `wiltodelta/remove-ai-watermarks` (Apache 2.0) | Skipped | Serious engineering, wrong product: per-vendor image and video watermark engines plus C2PA, EXIF, XMP, and IPTC metadata handling. Out of scope by decision; cutthetells is text only. |

## What cutthetells lifted, by pass

**Pass 1 (deterministic scan)** - `llmstrip` + `humanizer-pro`
- Corpus-grounded severity tiers (critical/high/medium/low) from published excess-frequency
  data, not a flat banned-word list. Sources: Kobak et al. 2025 (Science Advances, 15M
  PubMed abstracts), Liang et al. 2024 (950K papers), Rosenfeld 2024 (discourse structure),
  Juzek & Ward 2025 (RLHF sycophancy).
- Word-boundary + backtick-span + fenced-code + URL exclusion logic (kills false positives
  on substrings like `pivotale`, `commencement`, and words inside code).
- Paste-from-chat artifact catalog: `citeturn`, `contentReference[oaicite]`, Perplexity
  `[web:N]`, Grok cards, lenticular brackets, `utm_source=chatgpt.com`.
- Structural checks: discourse-connector density, sentence-length uniformity (burstiness).

**Pass 2 (judged rewrite)** - `human-copywrite` + `blader` + `humanizer-pro`
- Bar-tag taxonomy (always/cluster/context) - the fix for treating a lone tell like a cluster.
- Voice-sample-outranks-house-style precedence.
- Anti-swap check (don't trade "Moreover" for "Here's the thing").
- Restraint as a scored, tested dimension (over-editing clean prose is a bug).
- "What NOT to flag" false-positive guardrails + "signs of human writing to protect".
- "Clean nothing" swap/negation/so-what tests.

**Pass 3 (fidelity guard)** - `untell` + `humanizer-pro` + `human-copywrite`
- `--compare` fact-drift mode: deterministic diff of numbers/dates/names/URLs/citations
  between draft and rewrite (concept from untell's sentinel-lock + humanizer-pro's --compare).
- No-new-specifics rule + self-audit question (blader).
- Certainty preservation / hedge-retention (untell's hedge gate).
- Load-bearing caveat protection (human-copywrite integrity module).
- Inversion + role-swap awareness (untell's NLI + spaCy role-swap gates, applied as
  LLM judgment rather than a local model).
- Visible `[ADD VERIFIED METRIC]` placeholders instead of invented facts.

## Deliberately excluded

The detector-evasion core, in every tool that had one: untell's detector ensemble and
`attacks/` directory, its commercial-API wrappers, the score->rewrite->rescore loops, and
the fake "detection risk" scorers in ai_humanizer and phantom-writer. cutthetells fixes writing;
it does not play games with detector thresholds. Also dropped: ai_humanizer's typo/word-
doubling perturbations (read as machine-glitched, not human) and AI-Text-Humanizer-App's
random transition-word injection (a tell, not a fix).
