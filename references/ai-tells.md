# AI-tell catalog

Loaded on demand by the Pass 2 rewrite. Fix by **bar-tag**, never by list membership.
`always` = one instance is enough. `cluster` = only at 2+/paragraph or 3+/150 words.
`context` = a signal to reread, never an auto-fix.

The deterministic subset of this catalog is enforced by `scripts/cutthetells_scan.py`; this
file is the fuller, judgment-requiring version for the LLM pass.

## Vocabulary (mostly cluster)

Corpus-ranked by excess frequency vs a pre-ChatGPT baseline (Kobak et al. 2025 on 15M
PubMed abstracts; Liang et al. 2024 on 950K papers). Higher tier = stronger signal.

- **critical**: delve / delving / delves / delved -> dig, explore, look into
- **high**: leverage -> use, utilize -> use, underscore -> show, showcase -> show,
  meticulous -> careful, intricate -> complex, realm -> area, pivotal -> key,
  tapestry -> mix, testament ("a testament to" -> state what it shows), facilitate -> help,
  endeavor -> try, commence -> start, streamline -> simplify
- **medium**: comprehensive -> thorough, crucial -> important, robust -> solid,
  seamless -> smooth, multifaceted, vibrant, groundbreaking / cutting-edge / revolutionary
  -> new / modern, insights (usually empty - name the finding), "navigate the complexities
  of", "evolving landscape"
- **low**: moreover / furthermore / additionally -> also, subsequently -> then,
  "in order to" -> to, "due to the fact that" -> because, "could potentially" -> could

## Syntactic tells (cluster)

- Anticipatory "it": "It is important to note that..." / "It is worth mentioning..." ->
  just state it.
- Existential "there": "There are several factors that..." -> name the factors.
- Copula avoidance: "serves as", "acts as", "functions as", "stands as" where "is" works.
- Passive where active is shorter and clearer (not a blanket ban - passive is sometimes right).
- Nominalization pileups: "the implementation of the optimization of..." -> verbs.

## Rhetorical formulas (always once you see the pattern)

- Rule of three: forced triplets ("fast, reliable, and scalable"). Cut to two, or one.
- Binary contrast: "Not X. But Y." / "The answer isn't X, it's Y." / "It's not about X.
  It's about Y." -> state Y.
- Negative parallelism: "It's not just A, it's B."
- Manufactured punchline: a one-word or staccato sentence deployed for fake drama. "And
  that changes everything." "Every time."
- Aphorism formula: "X is the language of Y", "X is just Y with extra steps."
- Conversational opener as throat-clearing, and its mid-flow twin, the infomercial
  reveal-teaser: "Honestly? It depends." "Here's the thing." "Let's be real." "The catch?"
  "The kicker?" "The best part?" "Plot twist:" Both stage a pause before ordinary
  information. Delete the hook and state the thing. The tell is the theatrical
  setup-and-reveal, not the word: "honestly" or "look" mid-sentence is ordinary English.
- Rhetorical question opener: "But what does this mean for developers?" "So why should
  you care?" "What's next?" A question dropped as a section transition stalls before the
  point. If you know the answer, say it.
- False concession: "While X is impressive, Y remains a challenge." Sounds balanced,
  weighs nothing, both halves vague. Name the actual thing or pick a side and argue it.
- Invented contrast-pair mirroring: one half of the pair is a real term of art, the other
  is a phantom counterpart generated for symmetry. "False precision rather than genuine
  accuracy" ("false precision" is statistics; "genuine accuracy" is not a thing). If no
  real opposite exists, drop the contrast and state the positive claim.
- Parenthetical hedging: "(and, increasingly, Z)", "(or, more precisely, Y)". Nuance
  theater. If the aside matters, give it a sentence. If it does not, cut it.
- Motivational-poster ending: a closing line that zooms out to an inspirational abstraction.

## Structure (context - reread, don't auto-cut)

- Mini-essay shape on a short answer: intro + three body beats + conclusion where two
  sentences would do.
- "In conclusion" / "In summary" / "Ultimately" summary paragraphs that restate.
- Section headings in Title Case; "Challenges and Future Prospects"-style boilerplate headers.
- Sentence-length variance is not a quality target. Do not manufacture burstiness.
  Similar lengths alone say nothing about whether the writing works.
- Inline-header vertical lists where prose would read better.
- Numbered list inflation: "Three key takeaways", "Five things to know", "the top seven".
  Numbered lists are structurally safe, so the model defaults to them. Only number a list
  when the content genuinely has that many discrete parallel items. Padding to hit the
  number means the list should not exist.

## Framing and stance tells (cluster)

These do not misstate a fact. They perform a posture the writing has not earned, which is
why a word list misses them and a reader does not.

- **Novelty inflation**: treating an established concept as if the subject invented it.
  "He introduced a term", "she coined the phrase", "the failure mode nobody's naming",
  "what nobody tells you about". Factually risky (the concept usually has a Wikipedia page)
  and it reads promotional rather than analytical. Describe what the person did *with* the
  idea. Same family: invented labels, pseudo-analytical compounds coined mid-sentence and
  never defined ("the supervision paradox", "a coordination tax"). Naming is not explaining.
- **Social endorsement closers**: the curatorial sign-off on a share post, usually a colon
  teeing up a link. "This one is worth your time:", "a must-read", "do yourself a favor and
  read this", "bookmark this", "thank me later". It performs a recommendation without giving
  a reason to click, which is exactly why it fits under any link. Say what the thing is and
  who it is for, then drop the call to action.
- **Emotional flatline**: claiming an emotion instead of conveying it. "What surprised me
  most", "I was fascinated to discover", "what struck me was", and the header variant
  "Interesting part of the project:". If the thing is surprising the reader should feel it
  from the content. Also lazy human writing, so flag it either way.
- **Lingering-attention claims**: "the line I keep coming back to", "I can't stop thinking
  about this", "still thinking about this one". A claim about the writer's attention, not
  the thing, arriving before the reader has a reason to care, and unfalsifiable. Carve-out:
  keep it when the sentence says *why* it recurred ("because it predicts which engineers
  quit"). The tell is the bare frame with the reason missing.
- **Self-labeling significance**: after a list, pointing back and labeling one item
  contrarian, clever, counterintuitive, or key. "That last move is the contrarian one."
  The label does the work the content was supposed to do. Cut the label; if the item
  matters, position it first or expand it with specifics.
- **Narrated candor**: announcing the disclosure instead of disclosing. "I want to be
  upfront:", "to be fully transparent:", "rather than bury this, I'll say it plainly:".
  Apply the deletion test: cut the frame, and if the sentence loses no information it was
  never content. Carve-outs that stay: the substantive admission itself ("I have not tested
  this on Windows"), and conventional conflict-of-interest disclosure ("I own shares in the
  company discussed here"). Judgment only, deliberately: every regex tight enough to spare
  the carve-outs stops matching the tell.
- **Confidence calibration**: "It's worth noting that", "Interestingly", "Notably",
  "Importantly", "Undoubtedly", plus the authority variants "the real question is", "at its
  core", "fundamentally", "make no mistake", "the truth is". They tell the reader how to
  feel about a fact, or assert depth, instead of letting the fact carry it. One "notably"
  in 2,000 words is fine. Three in 500 is emphasis stacking. Flag by density.
- **Acknowledgment loops**: restating the prompt before answering ("You're asking about",
  "To answer your question"), or opening a section by summarizing the previous one. The
  reader knows what they asked.
- **Speculative gap-filling**: guesses formatted as background. "Maintains a relatively low
  public profile", "is believed to have", "likely began his career in". Worse than a
  cutoff disclaimer, which at least admits the gap; this hides it behind plausible filler
  so the reader cannot tell what is known from what is invented. Cut it or source it.

## Communication artifacts (always)

- Sycophantic openers: "Certainly!", "Great question!", "Absolutely!", "I'd be happy to".
  The reader-validating variants belong here too: "Excellent point!", "You're absolutely
  right!", "That's a really insightful observation." Sycophancy validates the reader;
  the plain artifacts perform helpfulness. Both are chat-interface rewards, not writing.
- Chatbot closers: "I hope this helps!", "Let me know if you need anything", "Feel free to".
- Assistant self-reference: "As an AI language model...", training-cutoff disclaimers.
- Reasoning chain artifacts: "Let me think step by step", "breaking this down", "to approach
  this systematically", "here's my thought process", "first, let's consider". Chain-of-thought
  scaffolding leaking into published prose. The reader does not need the scaffolding. State
  the conclusion, then the evidence. Also watch numbered steps that read as internal
  monologue rather than an argument aimed at anyone.
- Paste-from-chat citation stubs: `citeturn3search1`, `contentReference[oaicite:0]{index=0}`,
  `oai_citation`, `[web:1]`, `<grok-card>`, lenticular `【85†L261-269】`.
- AI-referrer URL parameters: `utm_source=chatgpt.com`, `utm_source=claude.ai`,
  `utm_source=perplexity.ai`, `referrer=grok.com`. The parameter is the signature. Strip
  it and keep the link; a functional parameter like `?page=2` is not evidence of anything.
- Unfilled placeholders left in: `[Your Name]`, `[INSERT SOURCE URL]`, `[Describe the
  specific section]`, `2025-XX-XX`, and comment slots like `<!-- add citation -->`.
- Decorative emoji, boldface overuse, curly-quote inconsistency.
- Invisible characters: zero-width spaces, soft hyphens, bidi marks, Unicode tag
  codepoints. Humans do not type these into their own prose, so a single one in a
  paragraph is near-dispositive. Lookalike letters (Cyrillic or Greek glyphs inside a
  Latin word) need two or more, because one can be a legitimate loanword or a false
  positive. The scanner enforces both thresholds.

## Integrity tells (always - these are the dangerous ones)

Not style - truth. The whole reason the fidelity pass exists.

- Certainty escalation: "may reduce" -> "reduces" -> "eliminates". A rewrite that upgrades
  confidence beyond the evidence.
- Invented specifics: a vague claim silently made precise with a number/name/date not in
  the source.
- Dropped caveats: a medical/legal/financial qualifier cut for smoothness.
- Manufactured social proof: testimonials, reviews, scarcity ("only 3 left"), urgency that
  weren't in the source.
- Inversion / role-swap: meaning flipped while words stay similar ("faster"->"slower",
  "A sued B"->"B sued A").
