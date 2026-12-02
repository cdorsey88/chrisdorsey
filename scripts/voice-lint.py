#!/usr/bin/env python3
"""
voice-lint.py — flag AI-writing "tells" in a draft before you publish.

v10.2 (Dec 2, 2026): self-similarity check skips a post's own logged closer (6 false "Repeated
    ending" flags).
v10.1 (Dec 2, 2026): decode &apos;/&#39;/&quot; in to_prose (43 posts were invisible to
    contraction-dependent checks).
v10 (Dec 1, 2026): Fable 5.1 semicolon density (Arena.ai/The Decoder), Wikipedia
    Nov 2026 revision (GPT-6 vocab, mid-2026 corrective framings, Title Case headers),
    CapX editor tells (need-reframe couplet, "on the one hand"), Forbes/GPT-6.2
    therapist-mode and coaching lines, Gemini 4 Argon email-register leaks (Puter),
    roadmap openers and recap closers (growthx Nov 18), uniform-paragraph check.
v9 (Nov 15, 2026): Gemini 4 Argon stock idioms (Graphite Oct 21), Opus 5.5 helper
    register + "not only about", editor-flagged hedges (Poynter Sept 28), false-balance
    templates, chatbot conversational leaks, anaphora check, false-range and
    "Despite its challenges" closers (Wikipedia), LinkedIn reach study (magicpost).
v8 (Nov 1, 2026): LinkedIn slop CTAs/openers (FeedHive detector, Creative Bloq,
    LexiConn), Wikipedia Oct 2026 revision (distinction-matters editorializing,
    canned coverage/attribution, outlook headers), Fable 5.1 density, colon-label
    staccato, clock-time anecdote openers, question-opener and one-word-paragraph checks.
v7 (Oct 16, 2026): post-em-dash tells (Opus 5.5 / GPT-6 frames from Graphite,
    TechCrunch, Remio), op-ed comma antithesis, engagement-bait closers,
    structural checks: flat rhythm, no contractions, header inflation,
    bold-stem bullets, emoji.
v6 (Oct 1, 2026): Wikipedia Sept 2026 revision (chatbot markup leaks, copula
    avoidance), slogan/tricolon shapes, P.S. closer, seamslop check.
v5 (Sept 25, 2026): 2026-survey tells added, .tsx sources array ignored, staccato check.

Usage:
    python3 voice-lint.py path/to/draft.md [more files ...]
    cat draft.md | python3 voice-lint.py          # read from stdin
    python3 voice-lint.py --quiet path/to/draft.md # only print if something is found

What it does:
    Scans prose for the patterns from your June 2026 site audit + writing-voice
    skill: the banned "it's not X, it's Y" negation, rhythmic triplets, AI
    vocabulary, moralizing closers, vague attribution, em-dash overload, and
    self-similarity against your previous post closers.

Exit codes:
    0 = clean (or only soft flags)
    1 = at least one HARD-ban tell found
    2 = bad usage / file not found

No dependencies — just Python 3. Tune the lists below freely; they're plain data.
"""

import sys, os, re

# Where we remember the closing lines of posts you've already shipped, so we can
# warn when a new ending repeats an old one. Lives next to this script.
HERE = os.path.dirname(os.path.abspath(__file__))
CLOSERS_LOG = os.path.join(HERE, ".voice-lint-closers.txt")

# ----------------------------------------------------------------------------
# 1. HARD bans — these are the "a machine wrote this" giveaways. Fix every one.
# ----------------------------------------------------------------------------
HARD_REGEX = [
    # "it's not X, it's Y" and "not just X but Y"
    (r"\bnot just\b[^.?!\n]{1,80}?,?\s*but\b",
     'negation: "not just X, but Y"'),
    (r"\b(it'?s|it is|this is) not\b[^.?!\n]{1,80}?,\s*(it'?s|it is|this is|it'?s about)\b",
     'negation: "it\'s not X, it\'s Y"'),
    # "isn't X. It's Y" / "is not X. That is Y" across a sentence break
    (r"\b(is|are|was|were)n'?t\b[^.?!\n]{0,80}[.?!]\s+(it'?s|it is|that'?s|that is|they'?re)\b",
     'negation: "isn\'t X. It\'s Y."'),
    (r"\b(is|are|was|were) not\b[^.?!\n]{0,80}[.?!]\s+(it'?s|it is|that'?s|that is|they'?re)\b",
     'negation: "is not X. That is Y."'),
    # "won't be X. They'll be Y."
    (r"\bwon'?t be\b[^.?!\n]{0,80}[.?!]\s+(it'?ll|they'?ll|it will|they will)\b",
     'negation: "won\'t be X. They\'ll be Y."'),
    # "X is over. Y is just beginning."
    (r"\bis over\.\s+[^.?!\n]{0,70}(just (beginning|getting started|started)|begins|is beginning)",
     'cliche: "X is over. Y is just beginning."'),
    # rhythmic triplet of negated fragments: "Not X. Not Y."
    (r"\bNot\b[^.?!\n]{1,30}[.?!]\s+Not\b[^.?!\n]{1,30}[.?!]",
     'tricolon: "Not X. Not Y." fragment stack'),
    # explicitly-banned reveal phrases (your memory)
    (r"\bquiet(er)? (tell|truth|confidence|part|rebellion)\b",
     'banned reveal: "quiet ___" family'),
    (r"\bthe line that stuck with me\b",
     'banned reveal: "the line that stuck with me"'),
    (r"\bhere'?s the (kicker|thing|part most people)\b",
     'banned reveal: "here\'s the kicker/thing"'),
    (r"\bthe best part\??\b",
     'banned reveal: "the best part?"'),
    (r"\b(let'?s be honest|and honestly\??|make no mistake|the reality is|let'?s dive in)\b",
     'throat-clearing / faux-intimacy opener'),
    (r"\b(in today'?s|now more than ever)\b",
     'hype filler'),
    # --- added Jul 2026: CLAUDE.md tells that weren't yet encoded ---
    # "isn't just X, it's Y" (the linter caught "not just...but" but not this)
    (r"\b(is|are)n'?t just\b[^.?!\n]{1,60}[,;—]\s*(it|they|that)\b",
     'negation: "isn\'t just X, it\'s Y"'),
    # framing crutches: "the read is simple", "here's the read"
    (r"\b(the read is simple|here'?s the read)\b",
     'framing crutch: "the read is simple / here\'s the read"'),
    # unearned honesty: "the honest framing/version/answer is"
    (r"\bthe honest (framing|version|answer|take|read|question)\b",
     'unearned-honesty framing: "the honest ___"'),
    (r"\bthe real (question|story|opportunity) is\b",
     'unearned-honesty framing: "the real question/story is"'),
    # prescriptive tee-ups: "the durable play is", "the smart move is"
    (r"\bthe (durable|smart|winning|real|right) (play|move|bet) (is|here)\b",
     'prescriptive tee-up: "the durable/smart play is"'),
    (r"\bthe play here is\b",
     'prescriptive tee-up: "the play here is"'),
    # insight-tease: announcing a buried deeper point instead of making it
    (r"\b(buried|hiding|hidden) (one layer|a layer|underneath|beneath)\b",
     'insight-tease: "buried one layer down"'),
    (r"\bthe part (nobody|no one)('?s| is)? (talking about|noticing|pricing)\b",
     'insight-tease: "the part nobody\'s talking about"'),
    (r"\bdig a little deeper\b",
     'insight-tease: "dig a little deeper"'),
    # significance-flagging: telling the reader a point is significant
    (r"\b(that|this|it|which) is the tell\b|\bthat'?s the tell\b",
     'significance-flag: "that\'s the tell"'),
    (r"\bthe (pattern|picture) is (clear|hard to miss)\b",
     'significance-flag: "the pattern is clear"'),
    (r"\byou can see where this is going\b",
     'significance-flag: "you can see where this is going"'),
    (r"\b(let that sink in|sit with that|read that again|full stop\.)\b",
     'reader-instruction: "let that sink in / read that again / full stop"'),
    (r"\b(stay with me|pay attention to this|here'?s what happened next)\b",
     'reader-instruction: "stay with me / here\'s what happened next"'),
    (r"\bwatch what \w[\w\s]{0,30}(did|does) next\b",
     'reader-instruction: "watch what X did next"'),
    # compute-imperative: ordering the reader to do a calculation you're about to
    # do for them anyway. Just state the result.
    (r"\b(run|do|check|crunch|work out) the (math|arithmetic|numbers|calculation)\b",
     'compute-imperative: "run the math/arithmetic/numbers" — just state the result'),
    (r"\bthe (math|arithmetic) (is|here is|on this is) (simple|brutal|ugly|straightforward|not complicated)\b",
     'compute tee-up: "the math is simple" — give the number instead'),
    (r"\b(put|stack|hold) (that|those|these|it) (up )?(side by side|next to|against)\b",
     'reader-instruction: "put those side by side" — do the comparison on the page'),
    (r"\b(this|that|it) is the (playbook|blueprint|template)\b",
     'significance tee-up: "this is the playbook/blueprint/template"'),
    # labeled-musing tee-ups
    (r"\bI keep (landing on|coming back to|chewing on|wrestling with)\b",
     'labeled-musing tee-up: "the thing I keep coming back to"'),
    # "feature, not a bug" cliche (both directions)
    (r"\b(a )?(feature,? not a bug|bug,? not a feature)\b",
     'cliche: "feature, not a bug"'),
    # "quietly [verb]ing" insinuation
    (r"\bquietly (rewriting|drawing|placing|building|becoming|reshaping|redrawing|assembling|winning|eating)\b",
     'insinuation: "quietly [verb]ing" — say plainly what happened'),
    # --- added Aug 2026: 2026-vintage tells ---
    # "Enter <Proper Noun>." — the blog-transition tic
    (r"(^|[.?!]\s+)Enter\s+[A-Z][\w.\-]*[.,]",
     'transition tic: "Enter <Company>."'),
    (r"\b(cue the|welcome to the (era|age|world) of|in a world where)\b",
     'hype transition: "cue the / welcome to the era of / in a world where"'),
    (r"\b(let me (explain|be clear)|spoiler( alert)?:|hot take:)\b",
     'faux-intimacy / faux-precision opener'),
    (r"\bstop me if you'?ve heard this (one|before)\b",
     'faux-intimacy opener: "stop me if you\'ve heard this"'),
    (r"\b(buckle up|strap in)\b",
     'hype filler: "buckle up"'),
    # --- added Sept 7, 2026 (Chris caught "and no transcript is going to tell you that") ---
    (r"\b(and|but) (no \w+( \w+)?|nothing( else)?|nobody|no one) (is |are |was |were )?(going to|will|would|can|could|ever) (tell|show|catch|save|fix|give|teach|do|say|explain)( you| them| that)? (that|this|it)\b",
     'kicker tail: "...and no X is going to tell you that" (sentence-final zinger; end on the fact instead)'),
    (r"\b(that|this) is (not )?(something|the part|the kind of thing) (that )?(no|a|any) \w+( \w+)? (can|will|could|would)( ever)? (tell|show|catch|see|teach) you\b",
     'kicker tail: "that is the kind of thing no X can tell you"'),
    # structural narration — describing your own essay instead of writing it
    (r"\b(the )?(through-?line|punchline) (is|here is)\b",
     'structural narration: "the throughline/punchline is"'),
    (r"\bwhat'?s (actually|really) (happening|going on) (here )?is\b",
     'significance-flag: "what\'s really happening is"'),
    (r"\bhere'?s what (that|this) means for (you|your)\b",
     'signposting: "here\'s what that means for you"'),
    (r"\bso what does (this|that) mean\??",
     'signposting: "so what does this mean?"'),
    # sibling of the banned "quiet truth" family
    (r"\bthe (uncomfortable|inconvenient|unglamorous|unsexy) (truth|reality|answer|part|math)\b",
     'banned reveal: "the uncomfortable truth" family'),
    (r"\bnobody (wants to|is willing to) (say|admit) (this|it)\b",
     'insight-tease: "nobody wants to say this"'),
    # 2026 commentary tics
    (r"\b(is|are|was|were)\s+doing (a lot of|most of|all of|the) (the )?(work|heavy lifting)\b",
     'commentary tic: "doing a lot of work here"'),
    (r"\bif you squint\b",
     'commentary tic: "if you squint"'),
    # dead metaphors
    (r"\b(the writing is on the wall|canary in the coal ?mine|tip of the iceberg|double-?edged sword|the genie is out of the bottle|moving the goalposts?)\b",
     'dead metaphor'),
    (r"\b(seismic|tectonic) (shift|change)\b|\bsea change\b",
     'dead metaphor: "seismic/tectonic shift"'),
    (r"\ba masterclass in\b",
     'cliche: "a masterclass in"'),
    (r"\b(living rent[- ]free|make it make sense|chef'?s kiss|it'?s giving)\b",
     'social slop phrasing'),
    (r"\b\w+ walked so \w+ could run\b",
     'cliche: "X walked so Y could run"'),
    (r"\bthe (question|issue|problem) (is|isn'?t|is not) (whether|if)\b[^.?!\n]{1,80}\bit'?s\b",
     'negation: "the question isn\'t X, it\'s Y"'),
    # --- added Aug 2026 (v4): shapes pulled from a live edit pass ---
    # anaphoric negate-then-restate: "The X was never A. ... The X was B."
    (r"\b(The \w+) was (almost never|never|rarely|not|hardly ever)\b[^.?!\n]*[.?!](?:[^.?!\n]*[.?!])?\s*\1 was\b",
     'anaphoric negate-restate: "The X was never A... The X was B"'),
    # balanced metaphor couplet: "The fee was the appetizer. The window was the check."
    (r"\bThe \w+ (was|is) the \w+\.\s+The \w+ (was|is) the \w+\.",
     'aphoristic couplet: "The X was the A. The Y was the B."'),
    # verbless two-beat verdict fragment: "Better ceiling, same shape."
    (r"(^|[.?!]\s+)(Better|Bigger|Smaller|Higher|Lower|Faster|Slower|Newer|Older|Same|More|Less|Different)\s+\w+,\s*(same|different|new|old|better|worse|bigger|smaller|higher|lower|fewer|more|less)\s+\w+\.",
     'verbless verdict fragment: "Better ceiling, same shape."'),
    # significance-flagging the paragraph you are about to write
    (r"\b(this|that|here) is the part (that|where)\b",
     'significance-flag: "this is the part that..."'),
    (r"\bgets? (misdiagnosed|misread|misunderstood|overlooked|underrated)\b",
     'significance-flag: "the part that gets misread"'),
    # tired idiom for self-interest
    (r"\b(grading|marking) (their|his|her|its|your|my) own homework\b",
     'dead idiom: "grading their own homework"'),
    # strawman reader / preemptive insult
    (r"\banyone (who|walking|coming|showing up|going|reading)\b[^.?!\n]{0,90}\b(is going to|will|would) (sound|look|come off|come across)\b",
     'strawman-reader insult: "anyone who X will sound like Y"'),
    # mirrored imperative-conditional pair
    (r"\b(Run|Put|Push|Feed|Send|Take) (that|this|the same) \w+ through\b[^.?!\n]{0,90}\band it (is|becomes|turns)\b",
     'imperative-conditional mirror: "Run X through A and it is B"'),
    # self-congratulatory novelty claim
    (r"\b(I|we) (have not|haven'?t|had not) seen\b[^.?!\n]{0,50}\b(written|said|covered|reported|made|anywhere|by anyone)\b",
     'novelty self-congratulation: "I haven\'t seen this written anywhere"'),
    (r"\bthe (shift|thing|part|point|angle) (I|we) (have not|haven'?t) seen\b",
     'novelty self-congratulation: "the part I haven\'t seen"'),
    # parallel-preposition antithesis couplet ("Under X... Under Y...")
    (r"\bUnder (the|a|an|this|that) [^.?!\n]{2,55}[,.][^.?!\n]{0,90}[.?!]\s+Under (the|a|an|this|that)\b",
     'parallel-preposition couplet: "Under X... Under Y..."'),
    # snide either/or aside + cutesy hedge
    (r"\bwhich is either \w+ or \w+\b",
     'snide either/or aside: "which is either X or Y"'),
    (r"\bdepending on your (mood|priors|politics|taste|tolerance)\b",
     'cutesy hedge: "depending on your mood"'),
    # performative humility / invitation to correct
    (r"\b(I'?d|I would|happy to|glad to|I'?m happy to)\s*(happily |gladly )?be (corrected|proven wrong|told otherwise)\b",
     'performative humility: "I\'d happily be corrected"'),
    (r"\bcorrect me if I'?m wrong\b",
     'performative humility: "correct me if I\'m wrong"'),
    # significance tag — telling the reader a fact is important instead of showing it
    (r",\s*(and|which) (that|this|it) (matters|counts|is significant|is the point|should tell you)\b",
     'significance tag: ", and that matters"'),
    (r"\band (that|this|it) matters\.",
     'significance tag: "and that matters."'),
    # --- added Sept 25, 2026 (v5): tells from the Sept 2026 survey ---
    # telegraphed reversals
    (r"\bNot because\b[^.?!\n]{1,80}[.?!]\s+Because\b",
     'telegraphed reversal: "Not because X. Because Y."'),
    (r"\bIt (feels|looks|sounds|reads) like\b[^.?!\n]{1,80}[.?!]\s+It'?s (actually|really)\b",
     'telegraphed reversal: "It feels like X. It\'s actually Y."'),
    (r"\bMost people (think|assume|believe)\b[^.?!\n]{1,80}[.?!]\s+They'?re (wrong|not)\b",
     'contrarian hook template: "Most people think X. They\'re wrong."'),
    # one-word reveal bridges
    (r"(^|[.?!]\s+)(Plot twist|The catch|The kicker|The result|The twist|The problem|The upshot)\s*[:?]",
     'reveal bridge: "Plot twist: / The catch? / The result?"'),
    # fake-casual openers and label prefixes
    (r"(^|[.?!]\s+)(Look|Real talk|Can I be honest|Here'?s the (truth|deal)|The thing is|Honestly\?)\s*[,:.?]",
     'fake-casual opener: "Look, / Real talk / The thing is"'),
    (r"(^|[.?!]\s+)(Unpopular opinion|Fun fact|Pro tip|PSA|Friendly reminder)\s*:",
     'label-prefix opener: "Unpopular opinion: / Pro tip:"'),
    (r"\(yes, really\)|\*checks notes\*",
     'fake-casual prop: "(yes, really)" / "*checks notes*"'),
    # mannered-prose phrases (2026 Claude-era)
    (r"\b(worth naming|worth stating plainly|worth saying out loud|the crux( of it)?|earns its keep|a dial worth turning|carr(y|ies) the argument)\b",
     'mannered prose: "worth naming / the crux / earns its keep"'),
    (r"\bload-?bearing\b",
     'mannered prose: "load-bearing" (2026 AI favorite)'),
    (r"\b(quietly|silently)\s+\w+(ing|ed|s)?\b",
     'insinuation adverb: "quietly/silently [verb]" — say plainly what happened'),
    (r"\b(nobody|no one) (tells you|will tell you)\b|\bhere'?s where it gets interesting\b",
     'insight-tease: "nobody tells you / here\'s where it gets interesting"'),
    (r"\bplays? an? (crucial|critical|vital|pivotal|key|central) role\b",
     'AI stock phrase: "plays a crucial role"'),
    (r"\b(think of it (as|like)|imagine a world where)\b",
     'AI framing: "think of it as / imagine a world where"'),
    (r"\bthis is the whole (game|ballgame|point)\b",
     'significance-flag: "this is the whole game"'),
    # --- added Oct 1, 2026 (v6) ---
    (r"\bNo [^.!?\n]{1,40}\. No [^.!?\n]{1,40}\. (Just|Only|All)\b",
     'tricolon: "No X. No Y. Just Z."'),
    # slogan form only (period-split, short clause). The comma form "stop X,
    # and start Y" is plain advice and hit a shipped post, so it lives in SOFT.
    (r"\bStop \w+ing\b[^.!?\n,]{0,25}\.\s+Start \w+ing\b",
     'slogan: "Stop X-ing. Start Y-ing."'),
    (r"\bI can'?t stop thinking about\b",
     'false intimacy: "I can\'t stop thinking about"'),
    (r"^\s*(In )?(Conclusion|Final thoughts|Key takeaways)\s*:?\s*$",
     'generic AI section header: "Conclusion / Final thoughts / Key takeaways"'),
    # --- added Oct 16, 2026 (v7): post-em-dash tells (Graphite Sept 16 / TechCrunch Oct 1 / Remio Oct 2, 2026) ---
    # Opus 5.5 swapped "it's not X, it's Y" for "is more than an X, it's a Y"
    (r"\b(is|are|was|were) more than (just )?(a|an|the)\b[^.?!\n]{1,60}[,;:]\s*(it'?s|it is|they'?re|they are|that'?s)\b",
     'negation swap: "is more than an X, it\'s a Y" (Opus 5.5 stand-in for "not X, it\'s Y")'),
    # comma-form op-ed antithesis (Semafor Aug 26, 2026: "This wasn't liquidity management, it was price management")
    (r"\b(this|that|it) (wasn'?t|was not|isn'?t|is not)\b[^.?!\n]{1,60},\s*(it|this|that) (was|is)\b",
     'negation: "This wasn\'t X, it was Y" (op-ed antithesis)'),
    # importance flagging ("this matters because", "why this matters") lives in SOFT: hit shipped posts
    # stock transitions
    (r"(^|[.?!]\s+)Looking ahead,",
     'stock transition: "Looking ahead,"'),
    (r"\badds? (another|a new|a further) (layer|dimension|wrinkle)\b",
     'stock transition: "adds another layer"'),
    (r"(^|[.?!]\s+)Together,? (these|those|they)\b",
     'stock transition: "Together, these..."'),
    # GPT-6 corrective hedge frames
    (r"\brather than (simply|merely)\b",
     'corrective hedge: "rather than simply/merely"'),
    (r"\b(is|are|was) not (simply|merely) (a|an|about)\b",
     'corrective hedge: "is not simply a"'),
    # suspense hook (Link & Think catalog, June 2026)
    (r"\b(this|that|it|which) (pattern |move |thing |problem )?has a name\b",
     'suspense hook: "this has a name"'),
    # fake-casual openers, 2026 crop (Olivia Cal; EcomGhosts)
    (r"(^|[.?!]\s+)(Picture this|Imagine this|Quick story|Story time|Confession|Reality check)\s*[,:.]",
     'fake-casual opener: "Picture this: / Quick story:"'),
    (r"\b(only|just) half (of )?the story\b",
     'reveal bridge: "that\'s only half the story"'),
    # --- added Nov 1, 2026 (v8): LinkedIn-slop CTAs/openers (FeedHive ai-slop-detector L-02..L-12, Creative Bloq Oct 2026, LexiConn) ---
    (r"\bI'?ll say it louder\b|\bfor the people in the back\b",
     'LinkedIn slop: "I\'ll say it louder (for the people in the back)"'),
    (r"\bthat'?s it\.\s+that'?s the (post|tweet|take|whole post|whole thing)\b",
     'LinkedIn slop: "That\'s it. That\'s the post."'),
    (r"\brepost\b[^.!?\n]{0,30}\b(if|so|to)\b|♻|\bsave this (post |one )?for later\b|\bfollow (me )?for more\b|\btag (someone|a \w+) who\b",
     'LinkedIn slop CTA: "repost if / save this for later / follow for more / tag someone who"'),
    (r"\bI'?m (no longer|done) gatekeeping\b|\bhere'?s what I learned\b",
     'LinkedIn slop: "I\'m no longer gatekeeping / here\'s what I learned"'),
    (r"\bI don'?t (usually|normally|often) post\b",
     'LinkedIn slop opener: "I don\'t usually post, but"'),
    (r"(^|[.?!]\s+)RIP\b[^.?!\n]{0,40}[.?!]",
     'LinkedIn slop opener: "RIP <industry>."'),
    # thinkfluencer hype lines (Creative Bloq Oct 2026; LexiConn 2026)
    (r"\b(adapt or die|(this|that|it) is a wake-?up call|will never be the same( again)?|you'?re already behind|(this|that|it) changes everything)\b",
     'hype line: "adapt or die / wake-up call / will never be the same / this changes everything"'),
    (r"\breplaced by (someone|a person|people|those) (who|that) (use|uses|know|knows how to use)\b",
     'cliche: "you won\'t be replaced by AI, you\'ll be replaced by someone who uses AI"'),
    (r"\bmore (important|critical|relevant|urgent) than ever\b",
     'hype filler: "more important than ever" (sibling of "now more than ever")'),
    # Wikipedia Signs of AI writing, Oct 2026 revision: outlook/legacy section headers
    (r"^\s*(Closing thoughts|Wrapping up|Future outlook|The road ahead|Looking forward|Final word|Challenges and (legacy|opportunities)|What this means)\s*:?\s*$",
     'generic AI section header: "Closing thoughts / Future outlook / The road ahead"'),
    # --- added Nov 15, 2026 (v9): Gemini 4 Argon idioms (Graphite Oct 21, 2026), Opus 5.5 "not only about" (Graphite),
    #     editor-flagged hedges (Poynter Sept 28, 2026), false-balance + chatbot leaks (Vollmer; dfriends Oct 30, 2026),
    #     didactic asides (Wikipedia Signs of AI writing; magicpost LinkedIn study) ---
    (r"\b(half the battle|crystal clear|bridg(e|es|ed|ing) the gap|fast-?paced world)\b",
     'stock idiom (Gemini 4 Argon favorites): "half the battle / crystal clear / bridges the gap / fast-paced world"'),
    (r"\b(is|are|was|were|it'?s|this is|that'?s) not only about\b",
     'negation sibling: "is not only about X" (Opus 5.5, 13x human rate)'),
    (r"\b(it'?s |it is )?worth (noting|mentioning|pointing out)( that)?\b",
     'didactic aside: "it\'s worth noting that" (Wikipedia; magicpost "dead giveaway")'),
    (r"\b(it (can|could|might) be argued( that)?|one (could|might) argue( that)?|some (would|might) argue( that)?)\b",
     'editor-flagged hedge: "it can be argued that / one could argue" (Poynter, Sept 2026)'),
    (r"\b(truth|answer|reality|real story) (lies|is|sits|falls) somewhere in (between|the middle)\b|\bsomewhere in between\.",
     'false balance: "the truth lies somewhere in between"'),
    (r"\bwhile (critics|skeptics|some|detractors|supporters|proponents) (argue|say|worry|claim|contend|maintain|insist)\b[^.?!\n]{1,90},\s*(supporters|others|proponents|advocates|critics|skeptics|defenders|optimists)\b",
     'false-balance template: "While critics argue X, supporters maintain Y"'),
    (r"\b(you'?re absolutely right|great question|hope (this|that) helps|happy to (elaborate|dig in|expand|clarify)|let me know if you'?d like|I hope this (helps|is helpful|clarifies))\b",
     'chatbot conversational leak: "You\'re absolutely right / Great question / Hope this helps"'),
    (r"\blet'?s (break (it|this|that|these|those) down|unpack (this|that|it|these)|take a closer look)\b",
     'false-casual tour guide: "Let\'s break it down / Let\'s unpack this / Let\'s take a closer look"'),
    # --- added Dec 1, 2026 (v10) ---
    (r"\bin this (article|post|piece|guide|essay|issue|newsletter),? (we|I|let'?s|you)('ll| will|'re going to| are going to)? ?(explore|cover|walk|look|break|dive|examine|discuss|unpack|share|show)\b",
     'roadmap opener: "In this post, we\'ll explore" (tracysheen / Graphite Oct 2026)'),
    (r"\bdeserves (a (minute|moment|second)( of your (attention|time))?|your (attention|time))\b|\bjumped out at me\b",
     'quote-highlight narration: "deserves a minute of your attention / jumped out at me" (your June 2026 ban; Arize "deserves a moment")'),
    (r"\byou'?re not (imagining (it|this|things)|alone( in (this|that|feeling))?)\b",
     'therapist-mode reassurance: "You\'re not imagining it / You\'re not alone" (Forbes Feb 2026; GPT-6.2 moralizing complaints Nov 2026)'),
    (r"\b(are you|you'?re) ready to (go deeper|level up|take the (next|first) step|transform|unlock|dive in)\b",
     'coaching question: "Are you ready to go deeper?" (Forbes Feb 2026)'),
    (r"\b(doesn'?t|does not|don'?t|do not) need (a|an|the|more|another|any more) [^.!?\n]{1,50}\. (It|We|They|You|That|This|He|She) needs?\b",
     'need-reframe couplet: "X doesn\'t need a Y. It needs a Z." (CapX editor guide, Aug 2026; the reframe kicker in a new coat)'),
    (r"\bI am writing to (you )?(because|to|about|regarding|in|on behalf)\b|\bI hope this (email|message|note) finds you\b",
     'email-register leak: "I am writing to / I hope this email finds you" (Gemini 4 Argon, Puter Oct 19 2026)'),
]

# Moralizing / aphoristic closers — only HARD when they appear in the LAST
# paragraph (handled separately so we don't punish them mid-body).
CLOSER_REGEX = [
    (r"\b(in conclusion|in summary|at the end of the day|when all is said and done)\b",
     'moralizing closer phrase'),
    (r"^\s*ultimately[ ,]",
     'closer opener "Ultimately,"'),
    (r"\b(the journey doesn'?t end here|the choice is ours|change is the only constant)\b",
     'poster-quote / universal-truism closer'),
    # --- added Aug 2026 ---
    (r"\b(time will tell|one thing is clear|watch this space|we'?re just getting started)\b",
     'closer cliche: "time will tell / one thing is clear"'),
    (r"\bthe next (\d+|twelve|six|eighteen|twenty-four) months will (tell|decide|determine|be)\b",
     'closer cliche: "the next 12 months will tell"'),
    (r"\bwelcome to the new normal\b",
     'closer cliche: "welcome to the new normal"'),
    (r"\bthat'?s the (world|game) (we'?re|we are) (living in|playing) now\b",
     'closer cliche: "that\'s the world we live in now"'),
    (r"^\s*(and )?that'?s the (whole )?point\.?\s*$",
     'closer cliche: standalone "That\'s the point."'),
    # --- added Sept 25, 2026 (v5) ---
    (r"\bwhat about you\?|\bthe choice is yours\b|\bonly time will tell\b",
     'closer cliche: "What about you? / the choice is yours"'),
    (r"\b(the (real|hard) work (starts|begins) now|and that changes everything)\b",
     'closer cliche: "the real work starts now / that changes everything"'),
    # --- added Oct 1, 2026 (v6) ---
    (r"^\s*p\.\s?s\.",
     'closer: "P.S." sign-off'),
    # --- added Oct 16, 2026 (v7): engagement-bait and neat-lesson closers (EcomGhosts Jul 2026, Mylance Aug 2026, Semafor Aug 2026) ---
    (r"\b(what do you think\?|have you (experienced|seen|noticed|felt) (this|that|it)\?|drop (your thoughts|a comment|a line)|let me know in the comments|curious (to hear|what you think)|agree\?|thoughts\?)",
     'closer: engagement bait ("What do you think? / drop a comment / Agree?")'),
    (r"\b(the lesson|the takeaway|the moral) (here )?(is|\?)",
     'closer: "the lesson here is" (neat-lesson wrap)'),
    (r"\bis (brutally|deceptively|refreshingly|remarkably) simple\s*[:.]",
     'closer: "is brutally simple:" (op-ed aphorism tee-up)'),
    # --- added Nov 1, 2026 (v8): LexiConn "closing line about resilience, leadership, or the future of work"; FeedHive L-11 ---
    (r"\bthe future (of work )?(belongs to|is \w+ for|will be)\b|\bthose who adapt\b|\bstay curious\b|\bkeep (building|learning|shipping|going)\.|^\s*here'?s to\b",
     'closer: uplift wrap ("the future belongs to / stay curious / here\'s to")'),
    (r"\bthanks for reading\b|\bif this (resonated|helped|hit home)\b|\bshare (this|it) with\b",
     'closer: newsletter sign-off / share-ask ("thanks for reading / if this resonated")'),
    # --- added Nov 15, 2026 (v9): Wikipedia "Despite its challenges" outlook wrap; magicpost "the key is" (-6.7% reach) ---
    (r"\bdespite (its|these|those|the|some|all the|all these) (challenges|hurdles|setbacks|headwinds)\b",
     'closer: "Despite its challenges, ..." (rigid outlook wrap)'),
    (r"\bbottom line\b|\bthe key (is|here is|takeaway is)\b",
     'closer: "the bottom line / the key is" (neat-wrap tee-up)'),
    # --- added Dec 1, 2026 (v10): growthx Nov 18 / futurefactors recap closers ---
    (r"\bas we'?(ve| have)? (seen|explored|discussed|covered)\b|\bto (sum up|summari[sz]e|recap)[,:]",
     'closer: recap tee-up ("as we\'ve seen / to sum up")'),
]

# Raw-text HARD checks (run before tag stripping, so hrefs are visible).
# --- added Oct 1, 2026 (v6): Wikipedia Signs of AI writing, Sept 2026 revision ---
RAW_HARD = [
    (r"oaicite|contentReference\[|\bturn\d+(search|news|view)\d+\b|\[cite:\s*\d+\]|\[span_\d+\]\(start_span\)|grok_card|\[(web|attached_file):\d+\]|ppl-ai-file-upload|【\d+†",
     'chatbot citation-markup leak'),
    (r"utm_source=(openai|chatgpt\.com|copilot\.com)|referrer=grok\.com",
     'chatbot tracking parameter in a URL'),
]

# ----------------------------------------------------------------------------
# 2. SOFT flags — fine in ones and twos; a problem when dense. Reported with counts.
# ----------------------------------------------------------------------------
SOFT_VOCAB = [
    "delve", "delves", "delving", "underscore", "underscores", "underscoring",
    "showcase", "showcases", "showcasing", "leverage", "leverages", "harness",
    "streamline", "foster", "navigate", "navigating", "tapestry", "landscape",
    "realm", "ecosystem", "testament", "cornerstone", "beacon", "pivotal",
    "robust", "seamless", "seamlessly", "vibrant", "transformative",
    "comprehensive", "holistic", "nuanced", "multifaceted", "paramount",
    # added Jul 2026
    "supercharge", "supercharged", "supercharges", "skyrocket", "skyrocketed",
    "skyrocketing", "unpack", "unpacking", "paradigm", "juggernaut",
    "meteoric", "behemoth", "trailblazing", "groundbreaking",
    # added Aug 2026
    "unlock", "unlocks", "unlocking", "reimagine", "reimagined", "reimagining",
    "redefine", "redefines", "revolutionize", "revolutionizes", "democratize",
    "democratizes", "democratizing", "frictionless", "turnkey", "bespoke",
    "curated", "elevate", "elevates", "empower", "empowers", "empowering",
    "actionable", "synergy", "synergies", "ideate", "operationalize",
    "learnings", "myriad", "plethora", "veritable", "staggering", "sobering",
    "eye-watering", "jaw-dropping", "game-changer", "game-changing",
    "cutting-edge", "state-of-the-art", "best-in-class", "world-class",
    # added Sept 2026 (v5): statistically strongest 2026 tells per WriteHuman / tropes.fyi
    "crucial", "vital", "essential", "ever-evolving", "underpin", "underpins",
    "bolster", "bolsters", "spearhead", "spearheaded", "intricate", "intricacies",
    "compelling", "profound", "remarkable", "invaluable", "unprecedented",
    "meticulous", "meticulously", "granular", "nimble", "agile", "purpose-built",
    # added Oct 1, 2026 (v6)
    "symphony", "nestled", "renowned", "boasts", "boasting",
    # added Oct 16, 2026 (v7): Opus 5.5 rating words (Graphite/TechCrunch), Olivia Cal blacklist
    "dependable", "thoughtful", "thoughtfully", "meaningful", "meaningfully",
    "deliberate", "deliberately", "future-ready", "demystify", "demystifies",
    "unwavering", "ignite", "ignites",
    # added Nov 15, 2026 (v9): Gemini 4 Argon emphatics (Graphite Oct 21, 2026)
    "fantastic", "unmatched", "incredible",
    # added Dec 1, 2026 (v10): Wikipedia Nov 2026 GPT-6 list + human-syntax contrast (utilized/authored vs used/wrote)
    "universally", "prioritize", "prioritizes", "prioritized", "echoed",
    "utilize", "utilizes", "utilized", "effortless", "effortlessly",
]
SOFT_INTENSIFIERS = ["actually", "genuinely", "truly", "simply", "essentially",
                     "crucially", "notably", "importantly", "fundamentally",
                     # added Sept 2026 (v5)
                     "honestly", "frankly", "significantly", "effectively",
                     "increasingly", "deeply", "profoundly", "incredibly",
                     # added Oct 16, 2026 (v7)
                     "structurally", "enormously", "remarkably", "absolutely",
                     "immensely", "arguably", "undeniably",
                     # added Nov 15, 2026 (v9): Gemini 4 Argon / Gemini-family markers
                     "entirely", "completely", "drastically"]
SOFT_ATTRIBUTION = [r"studies show", r"experts say", r"research suggests",
                    r"it'?s widely (believed|known)", r"many believe",
                    # added Nov 1, 2026 (v8): Wikipedia Oct 2026 vague-sourcing list
                    r"(experts|critics|analysts|observers) (argue|agree|point out|have noted)",
                    r"some (critics|experts|analysts)", r"industry reports", r"research indicates"]
SOFT_REGEX = [
    # bare "X, not Y." reversal — soft, because it's often a legitimate
    # clarification ("the original PDF, not the recap"). Only the templated
    # "it's not X, it's Y" forms above are hard bans.
    (r"\b\w+,\s*not\s+\w[\w\s'-]{0,40}[.?!]",
     'possible "X, not Y" reversal (fine if a real clarification)'),
    (r",\s*\w+ing\b[^.?!\n]{0,45}?\b(importance|need|moment|shift|relevance|power|potential|trend)\b",
     'participial significance-tail ("...underscoring its importance")'),
    (r"\?\s+(The|Its|Their)\s+(answer|result|catch|kicker|reason)\b",
     'rhetorical-question reveal ("...? The answer:")'),
    (r"\bsaid the quiet part out loud\b",
     'recurring crutch phrase: "said the quiet part out loud"'),
    # generic label subheads (post-markdown-strip these are bare lines)
    (r"^\s*(The read|The takeaway|The bottom line|Why it matters|The upshot)\s*$",
     'generic label subhead ("The read" / "Why it matters") — state the actual point'),
    # coined slogan-abstraction shape: "X without Y" as a branded phrase is fine
    # in ones; flag the "truth is," opener which reads as unearned honesty
    (r"^\s*truth is[, ]",
     'unearned-honesty opener: "Truth is,"'),
    # --- added Aug 2026 ---
    (r"\bzoom(ing)? (out|in)\b",
     'structural narration: "zoom out/in" — just make the wider point'),
    (r"\bto be clear,",
     'faux-precision opener: "To be clear,"'),
    (r"\bwhich is to say\b",
     'AI connective: "which is to say"'),
    (r"\bat the risk of (stating the obvious|oversimplifying)\b",
     'hedge tee-up'),
    # --- added Sept 25, 2026 (v5) ---
    (r"\brather than\b",
     'AI connective: "rather than" (top statistical ChatGPT tell; fine once, not thrice)'),
    (r"(^|[.?!]\s+)Turns out,?\s",
     'opener: "Turns out," (review; fine once)'),
    (r"\bthe whole (game|ballgame)\b",
     'significance idiom: "the whole ballgame" (you used it Sept 25; don\'t make it a habit)'),
    (r",\s*(and|which) (this|that|it) (is|was) (the|a) (problem|point|gift|trap|opportunity)\b",
     'significance tag variant: ", and that is the problem"'),
    # --- added Oct 1, 2026 (v6) ---
    (r"\bthe trap (is|here is)\b",
     'framing tee-up: "the trap is"'),
    (r"\b(risk|value|margin|problem|money|leverage|power|answer) lives (in|at|with)\b",
     'abstract locative: "the risk lives in"'),
    (r"\bnot only\b[^.?!\n]{1,80}\bbut also\b",
     'balanced construction: "not only... but also"'),
    (r"\b(serves|stands|functions) as (a|an|the)\b",
     'copula avoidance: "serves as / stands as" (just say "is")'),
    (r"(^|[.?!]\s+)(Moreover|Furthermore|Additionally|Conversely),",
     'essay connective: "Moreover, / Furthermore,"'),
    (r"\b(hit|struck|touched) a (nerve|chord)\b",
     'stock reaction idiom: "hit a nerve / struck a chord"'),
    (r"\bwhat I keep (noticing|running into)\b",
     'labeled musing: "what I keep noticing"'),
    (r"\baims? to\b",
     'hedge: "aims to" (say what it does)'),
    (r"\b(deep dive|in the heart of|diverse array|commitment to)\b",
     'promotional / AI stock phrase (Wikipedia, Sept 2026)'),
    # downgraded from HARD in v6 testing: both hit shipped posts (Aug 2026)
    (r"\bworth sitting with\b",
     'false intimacy: "worth sitting with" (say what the detail is)'),
    (r"\bstop \w+ing\b[^.!?\n]{0,60}[,;]\s+(and\s+)?start \w+ing\b",
     'slogan-ish: "stop X-ing, start Y-ing" (fine as plain advice)'),
    (r"\bI(?: have to|'ll| will| gotta| need to) be honest\b",
     'honesty tee-up: "I have to be honest" (Claude tic, arXiv 2604.19139)'),
    # --- added Oct 16, 2026 (v7) ---
    (r"\b(this|that|it) matters (because|more than|most|here)\b",
     'significance-flag: "this matters because / matters more than" (Opus 5.5 top frame; downgraded: 4 shipped posts use it)'),
    (r"\bwhy (this|that|it) matters\b|\bwhy does (this|that|it) matter\b",
     'significance-flag: "why this matters / why does this matter?" (downgraded: used as a header in 3 shipped posts)'),
    # downgraded from HARD in v7 testing (hit already-shipped posts)
    (r"\bless like (a|an)\b[^.?!\n]{1,50}\band more like\b",
     'negation swap: "less like a X and more like a Y" (downgraded: hit shipped walmart-vibe post)'),
    (r"\b(perhaps|arguably|easily) the most\b|\bthe single most\b",
     'superlative frame: "perhaps/arguably the most" (Claude tic, Graphite Sept 2026)'),
    (r"\bone of the (best|most \w+) (things? |parts? )?about\b",
     'superlative frame: "one of the best things about"'),
    (r"\bjust as important(ly)?\b|\bwhat matters most\b",
     'significance-flag: "just as important / what matters most"'),
    (r"\bwhat comes next\b",
     'stock transition: "what comes next" (Opus 5.5 tic)'),
    (r"\b(not necessarily|need not|does not establish|may well)\b",
     'hedge (GPT-6 Astra tic): "not necessarily / need not / may well"'),
    (r"(^|[.?!]\s+)(Put|Said|Stated) (differently|another way|simply),|\bin other words\b",
     'restatement gloss: "Put differently, / in other words" (say it once)'),
    (r"\bwithout (sacrificing|compromising|losing sight of)\b",
     'no-tradeoff promise: "without sacrificing X"'),
    (r"\b(first and foremost|firstly|it'?s important to (note|remember|understand)|a variety of factors|several (key|important) (reasons|factors))\b",
     'essay scaffold phrase: "first and foremost / it\'s important to note"'),
    (r"\b(can help you|is especially (helpful|useful))\b",
     'helper-talk (Opus 5.5 tic): "can help you"'),
    (r"\b(is|are) not optional\b",
     'litotes verdict: "is not optional"'),
    (r"\bthe (deepest|cleanest|sharpest) (point|version|cut|organizing idea)\b",
     'self-ranking: "the deepest point / cleanest version"'),
    # --- added Nov 1, 2026 (v8) ---
    # Wikipedia Oct 2026: "editorializing about how a particular distinction or nuance is important"
    (r"\b(the|this|that) (distinction|nuance|difference) (matters|is important|is key|is crucial|is worth)\b",
     'significance-flag: "the distinction matters" (Wikipedia Oct 2026)'),
    # Wikipedia Oct 2026: canned emphasis on coverage / legacy phrasing
    (r"\bgarner(ed|s|ing)? (significant |widespread |considerable |much )?(attention|coverage|praise|acclaim|interest)\b|\b(set|sets|setting) the stage for\b|\bindelible mark\b|\bkey turning point\b",
     'canned-coverage phrase: "garnered attention / sets the stage for / indelible mark"'),
    # Wikipedia Oct 2026: vague association
    (r"\bin (connection|association) (with|to)\b",
     'vague association: "in connection with" (say what the link is)'),
    # GPT-6 Astra hedges (Graphite via dev.to/kalkazu Oct 2026)
    (r"\bmay (provide|offer|serve to|help to|prove)\b",
     'hedge (GPT-6 Astra tic): "may provide / may offer"'),
    # restatement glosses, 2026 crop (extends "Put differently")
    (r"(^|[.?!]\s+)(Translation|In plain English|Put plainly|Simply put|Short version|The short answer)\s*[:,]",
     'restatement gloss: "Translation: / In plain English: / Short version:"'),
    # colon-label staccato "Speed: fast. Price: low." (FeedHive F-05)
    (r"\b[A-Z]\w+: [^.!?\n:]{1,25}\. [A-Z]\w+: [^.!?\n:]{1,25}\.",
     'colon-label staccato: "Speed: fast. Price: low." (write the sentence)'),
    # invented-anecdote clock-time opener (Lisa Peyton Fable 5.1 test, Sept 2026: "vivid 7:04 a.m. anecdote")
    (r"(^|[.?!]\s+)(It'?s|It was|At) \d{1,2}:\d{2} ?(a\.?m\.?|p\.?m\.?)\b",
     'scene-setting clock-time opener ("At 7:04 a.m.") — invented-anecdote tell unless it really happened'),
    # recurring costume metaphor (Peyton: "Collaboration wearing a Delegation costume")
    (r"\bwearing an? \w+ (costume|hat|mask|disguise)\b|\bin an? \w+ costume\b",
     'costume metaphor: "X wearing a Y costume"'),
    # --- added Nov 15, 2026 (v9) ---
    # anaphora: three consecutive sentences opening on the same word (FeedHive detector via Hackaday Oct 14, 2026)
    (r"(^|[.?!]\s+)(?!(?:the|it|this|that|he|she|we|they|you|and|but|so|if|in|a|an|i)\b)(?P<w>\w{2,})\b[^.?!\n]{3,80}[.?!]\s+(?P=w)\b[^.?!\n]{3,80}[.?!]\s+(?P=w)\b",
     'anaphora: 3 consecutive sentences open on the same word (vary the openings)'),
    (r"\b(everything|ranging|anything|everyone) from\b[^.?!\n]{1,50}\bto\b",
     'false range: "everything from X to Y" (Wikipedia: usually no real scale behind it)'),
    (r"\b(generally|broadly) speaking\b|\bin most cases\b|\bfor the most part\b|\bto some extent\b",
     'hedge stack: "generally speaking / in most cases / for the most part" (Poynter editors, Sept 2026)'),
    (r"(^|[.?!]\s+)Here'?s (what|how|why) ",
     'opener: "Here\'s what / Here\'s how" (10% of LinkedIn posts, -4.3% reach; fine once)'),
    (r"\bmakes? it easier (to|for)\b|\bhelps? you avoid\b",
     'helper register (new Opus 5.5 tic): "makes it easier to / helps you avoid"'),
    (r"(^|[.?!]\s+)(In practice|Instead),",
     'stock transition (Opus 5.5 7x/8x human): "In practice, / Instead,"'),
    (r"\bworth remembering\b",
     'didactic aside: "worth remembering" (downgraded: hit shipped mcp-final-spec and microsoft-copilot posts)'),
    (r"\bgold standard\b",
     'stock idiom: "gold standard" (Gemini 4 Argon, 58x GPT-6 Astra)'),
    # --- added Dec 1, 2026 (v10) ---
    (r"\bshould (not )?be (read|treated|understood|seen|taken|viewed|interpreted) as\b[^.!?\n]{1,80}\brather than\b|\bshould not be confused with\b",
     'corrective framing (GPT-5.6+ per Wikipedia Nov 2026): "should be read as X rather than Y / should not be confused with"'),
    (r"\bon the one hand\b",
     'balance scaffold: "on the one hand ... on the other" (CapX editor guide)'),
    (r"\bevery single\b",
     'emphatic: "every single" (Opus 5 112x human, Graphite)'),
    (r"\bas (mentioned|noted|discussed|stated) (above|earlier|before|previously)\b",
     'self-reference loop: "as mentioned above" (Forbes Feb 2026)'),
    (r"\bkeep in mind\b",
     'hedge: "keep in mind" (Gemini 4 Argon, Puter Oct 2026)'),
    (r"\bwhether you'?re an? [^.!?\n]{1,30} or an? \w+",
     'false range: "whether you\'re a beginner or an expert" (tracysheen Oct 2026)'),
    (r"\b(is|are) also (important|worth|critical|key|essential)\b",
     'both-sides tag: "Y is also important" (tracysheen false-balance shape)'),
    (r"\bas (clearly|plainly|simply) as (I can|possible)\b",
     'clarity announcement: "state this as clearly as possible" (Forbes Feb 2026)'),
    (r"\bthe real (problem|issue|question) (is|here is|isn'?t|was)\b",
     'tee-up: "the real problem is" (magicpost LinkedIn reach study)'),
    (r"\bplays an? (key|significant|vital|central|major|important|critical|big) role\b",
     'stock phrase: "plays a significant role" (growthx Nov 18 2026; crucial-role variant is HARD)'),
    (r"\bwithout requiring\b|\brather than relying on\b",
     'GPT-6 Astra tic: "without requiring / rather than relying on" (Graphite 70x/187x)'),
]

# ----------------------------------------------------------------------------
# Prose extraction: strip JSX/HTML tags, markdown link syntax, code/imports.
# ----------------------------------------------------------------------------
def to_prose(raw):
    lines = []
    in_code = False
    stop_prose = False
    for ln in raw.splitlines():
        s = ln.rstrip("\n")
        if s.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        # drop obvious code lines
        if re.match(r"\s*(import |export |const |let |function |//|/\*|\*)", s):
            continue
        # .tsx posts: stop at the sources array / end of content so the
        # closer check sees the last real paragraph, not "};"
        if re.match(r"\s*(sources\s*:\s*\[|\{\s*title\s*:|</div>)", s):
            stop_prose = True
        if stop_prose:
            continue
        if re.match(r"\s*[\)\]\},;]+\s*$", s):
            continue
        s = re.sub(r"<[^>]+>", "", s)                 # JSX/HTML tags
        # decode common HTML entities so apostrophe/dash patterns still match
        # JSX prose ("it&rsquo;s not" was invisible to the linter before this)
        for ent, ch in (("&rsquo;", "'"), ("&lsquo;", "'"), ("&ldquo;", '"'),
                        ("&rdquo;", '"'), ("&mdash;", "—"), ("&ndash;", "–"),
                        ("&amp;", "&"), ("&nbsp;", " "), ("&hellip;", "…"),
                        # v10.1 (Dec 2, 2026): 43 posts use &apos;/&quot;; without this the
                        # contraction check and every "it's not X" regex were blind to them.
                        ("&apos;", "'"), ("&#39;", "'"), ("&quot;", '"')):
            s = s.replace(ent, ch)
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s) # md links -> text
        s = re.sub(r"[*_`#>]", "", s)                  # md emphasis/headers
        lines.append(s)
    return lines

def words(text):
    return re.findall(r"[A-Za-z']+", text)

def paragraphs(raw):
    """Real paragraphs: <p>…</p> blocks for JSX posts, blank-line blocks for md."""
    if "<p" in raw:
        blocks = re.findall(r"<p[^>]*>(.*?)</p>", raw, re.S)
    else:
        blocks = re.split(r"\n\s*\n", "\n".join(to_prose(raw)))
    out = []
    for b in blocks:
        b = re.sub(r"\{\s*\" \"\s*\}", " ", b)
        b = "\n".join(to_prose(b))
        b = re.sub(r"\s+", " ", b).strip()
        if b:
            out.append(b)
    return out

def jaccard(a, b):
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)

# ----------------------------------------------------------------------------
# Lint one file's text. Returns (hard_hits, soft_hits) lists of strings.
# ----------------------------------------------------------------------------
def lint(raw, label):
    lines = to_prose(raw)
    full = "\n".join(lines)
    hard, soft = [], []

    for i, line in enumerate(lines, 1):
        low = line.lower()
        for pat, name in HARD_REGEX:
            if re.search(pat, line, re.I):
                hard.append(f"  L{i}  [{name}]\n        {line.strip()[:140]}")

    # Closers: check the last ~2 non-empty paragraphs for closer tells.
    nonempty = [l for l in lines if l.strip()]
    tail = "\n".join(nonempty[-6:]).lower() if nonempty else ""
    for pat, name in CLOSER_REGEX:
        if re.search(pat, tail, re.I | re.M):
            hard.append(f"  CLOSER  [{name}] — appears in your final paragraph; rewrite the ending.")

    # Raw-text checks (v6): chatbot markup / tracking leaks survive in hrefs
    for pat, name in RAW_HARD:
        m = re.search(pat, raw, re.I)
        if m:
            snip = raw[max(0, m.start() - 30):m.end() + 30].replace("\n", " ").strip()
            hard.append(f"  RAW  [{name}]\n        {snip}")

    # Soft: vocabulary + intensifier counts
    wlist = [w.lower() for w in words(full)]
    wc = len(wlist) or 1
    def count_any(terms):
        c = 0; found = {}
        for w in wlist:
            if w in terms:
                c += 1; found[w] = found.get(w, 0) + 1
        return c, found
    vc, vf = count_any(set(SOFT_VOCAB))
    if vc:
        top = ", ".join(f"{k}×{v}" for k, v in sorted(vf.items(), key=lambda x:-x[1]))
        soft.append(f"  AI vocabulary: {vc} hit(s) — {top}")
    ic, if_ = count_any(set(SOFT_INTENSIFIERS))
    if ic:
        top = ", ".join(f"{k}×{v}" for k, v in sorted(if_.items(), key=lambda x:-x[1]))
        soft.append(f"  Empty intensifiers: {ic} hit(s) — {top}")

    for pat in SOFT_ATTRIBUTION:
        if re.search(pat, full, re.I):
            soft.append(f'  Vague attribution: "{pat}" — name the source or cut it.')
    for pat, name in SOFT_REGEX:
        for m in re.finditer(pat, full, re.I):
            soft.append(f"  {name}")
            break

    # Seamslop (v6, Matt Pocock Aug 2026): one figurative noun leaned on 3+ times
    FIG_NOUNS = {"seam": ("seam", "seams"), "lever": ("lever", "levers"),
                 "moat": ("moat", "moats"), "flywheel": ("flywheel", "flywheels"),
                 "playbook": ("playbook", "playbooks"), "wedge": ("wedge", "wedges")}
    for base, forms in FIG_NOUNS.items():
        n = sum(1 for w in wlist if w in forms)
        if n >= 3:
            soft.append(f'  Seamslop: "{base}" used {n}x as a metaphor; vary or say it plainly.')

    # Em-dash density (— ). Flag if more than ~1 per 100 words or >4 total.
    dashes = full.count("—")
    if dashes and (dashes > 4 or dashes / wc * 100 > 1.0):
        soft.append(f"  Em-dashes: {dashes} in ~{wc} words — thin them; keep only sharp interruptions.")

    # Rhythmic triplet of short sentences (three <=5-word sentences in a row).
    sents = re.split(r"(?<=[.?!])\s+", full)
    run = 0
    for s in sents:
        if 0 < len(words(s)) <= 5:
            run += 1
            if run == 3:
                soft.append("  Tricolon: three very short sentences in a row — break the cadence.")
                break
        else:
            run = 0

    # Stacked one-sentence paragraphs (3+ in a row) — the LinkedIn/AI staccato
    # layout. Paragraph = non-empty line (JSX <p> collapses to one line after
    # tag stripping only if written on one line; markdown paragraphs are lines).
    para_run = 0
    for l in paragraphs(raw):
        t = l.strip()
        n_sents = len([x for x in re.split(r"(?<=[.?!])\s+", t) if words(x)])
        if 0 < len(words(t)) <= 25 and n_sents == 1:
            para_run += 1
            if para_run == 3:
                soft.append("  Staccato: three consecutive one-sentence paragraphs — merge or vary.")
                break
        else:
            para_run = 0

    # --- added Oct 16, 2026 (v7): structural tells that survive word swaps ---
    # Flat rhythm: AIs hold 15-22 words per sentence; humans burst
    # (Graphite Sept 2026, PaperBleach Jul 2026). Flag low variation.
    slens = [len(words(s)) for s in sents if words(s)]
    if len(slens) >= 15:
        mean = sum(slens) / len(slens)
        sd = (sum((x - mean) ** 2 for x in slens) / len(slens)) ** 0.5
        if mean and sd / mean < 0.4:
            soft.append(f"  Flat rhythm: {len(slens)} sentences averaging {mean:.0f} words with little variation (cv {sd/mean:.2f}) — put a 4-word sentence next to a 30-word one.")
    # No contractions in a long piece (Gemini drops them; your rule is contractions always)
    if wc > 300 and not re.search(r"\b\w+['\u2019](s|t|re|ll|ve|d|m)\b", full, re.I):
        soft.append(f"  No contractions in ~{wc} words — reads as a press release, not you.")
    # Header inflation: Gemini's "four headers in 400 words"
    n_heads = len(re.findall(r"<h[23]\b", raw)) + len(re.findall(r"^\s*#{2,3}\s", raw, re.M))
    if n_heads >= 3 and wc / n_heads < 120:
        soft.append(f"  Header inflation: {n_heads} section headers in ~{wc} words — merge sections.")
    # Bold-stem bullets ("**Term:** explanation"), the listicle tic
    n_bold_stem = len(re.findall(r"<li[^>]*>\s*<(strong|b)>[^<]{1,40}</(strong|b)>\s*[:\u2014\u2013-]|^\s*[-*]\s+\*\*[^*]{1,40}\*\*\s*[:\u2014\u2013-]", raw, re.M))
    if n_bold_stem >= 2:
        soft.append(f"  Bold-stem bullets: {n_bold_stem} '**Term:** explanation' items — write it as prose.")
    # Emoji in body copy (Mylance Aug 2026: "the dashes and the little emojis")
    n_emoji = len(re.findall("[\U0001F300-\U0001FAFF\u2705\u2728\u26A1\U0001F680]", full))
    if n_emoji >= 2:
        soft.append(f"  Emoji: {n_emoji} in body copy — drop them.")

    # --- added Nov 1, 2026 (v8): structural tells ---
    # Fable 5.1 density (explainx Sept 2026; Peyton Sept 2026): longer sentences, fewer breaks
    paras = [p.strip() for p in paragraphs(raw) if words(p.strip())]
    long_paras = [p for p in paras if len(words(p)) > 140]
    if long_paras:
        soft.append(f"  Wall-of-text: {len(long_paras)} paragraph(s) over 140 words — break them up (Fable 5.1 density tell).")
    if len(slens) >= 10 and sum(slens) / len(slens) > 27:
        soft.append(f"  Long sentences: averaging {sum(slens)/len(slens):.0f} words — your register is shorter.")
    # Fortune Oct 6, 2026 ghostwriter slop: rhetorical-question openers
    if paras and paras[0].rstrip().endswith("?") and len(words(paras[0])) <= 30:
        soft.append("  Question opener: the post opens on a rhetorical question — open on the fact and the date instead.")
    # Creative Bloq Oct 2026: the single-word paragraph ("Wild." / "Brutal.")
    one_word = [p for p in paras if len(words(p)) == 1]
    if one_word:
        soft.append(f"  One-word paragraph(s): {', '.join(repr(p[:20]) for p in one_word[:3])} — verdict fragments read as LinkedIn slop.")
    # --- added Dec 1, 2026 (v10) ---
    # Semicolon density: the one tic that ROSE in Fable 5.1 (3.7 -> 6.1 per 1,000 words,
    # Arena.ai via The Decoder, Sept 2026). Your shipped posts: 0-2 per post, max 6.
    semis = re.sub(r"&#?\w+;", "", full).count(";")
    if semis >= 5 or semis / wc * 1000 > 5.0:
        soft.append(f"  Semicolons: {semis} in ~{wc} words — Fable 5.1 doubled its semicolon rate; you average under one per post. Use a period.")
    # Title Case headers (Wikipedia Signs of AI writing, Style section). Your headers are sentence case.
    heads = re.findall(r"<h[23][^>]*>([^<]{4,})", raw) + re.findall(r"^\s*#{2,3}\s+(.+)$", raw, re.M)
    tc = []
    for h in heads:
        ws = [w for w in re.findall(r"[A-Za-z][A-Za-z'’-]*", h) if len(w) >= 4]
        if len(ws) >= 3 and all(w[0].isupper() for w in ws):
            tc.append(h.strip())
    if tc:
        soft.append(f"  Title Case header(s): {'; '.join(repr(h[:40]) for h in tc[:3])} — use sentence case.")
    # Uniform paragraph length (growthx Nov 18, CapX, futurefactors: paragraphs "the same height").
    # Your 96 longer posts: cv of paragraph length never below 0.14.
    plens = [len(words(p)) for p in paras if len(words(p)) >= 8]
    if len(plens) >= 6:
        pm = sum(plens) / len(plens)
        psd = (sum((x - pm) ** 2 for x in plens) / len(plens)) ** 0.5
        if psd / pm < 0.12:
            soft.append(f"  Uniform paragraphs: {len(plens)} paragraphs all near {pm:.0f} words (cv {psd/pm:.2f}) — make one long and one short.")

    # Self-similarity: compare this post's closer to prior shipped closers.
    closer = nonempty[-1].strip() if nonempty else ""
    if closer:
        cw = [w.lower() for w in words(closer)]
        prior = []
        if os.path.exists(CLOSERS_LOG):
            with open(CLOSERS_LOG, encoding="utf-8") as f:
                prior = [l.strip() for l in f if l.strip()]
        for p in prior:
            pw = [w.lower() for w in words(p)]
            if pw == cw:
                continue   # v10.2: the log holds this post's own closer (--remember); not a repeat
            if jaccard(cw, pw) > 0.4:
                soft.append(f'  Repeated ending: your closer echoes a past post\'s closer:\n        "{p[:120]}"')
                break

    return hard, soft, closer

# ----------------------------------------------------------------------------
def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    quiet = "--quiet" in sys.argv
    remember = "--remember" in sys.argv  # append this post's closer to the log

    inputs = []
    if args:
        for p in args:
            if not os.path.exists(p):
                print(f"voice-lint: file not found: {p}", file=sys.stderr)
                sys.exit(2)
            with open(p, encoding="utf-8", errors="replace") as f:
                inputs.append((p, f.read()))
    else:
        data = sys.stdin.read()
        if not data.strip():
            print("voice-lint: nothing to read (pass a file or pipe text).", file=sys.stderr)
            sys.exit(2)
        inputs.append(("<stdin>", data))

    any_hard = False
    for label, raw in inputs:
        hard, soft, closer = lint(raw, label)
        if quiet and not hard and not soft:
            continue
        print(f"\n=== voice-lint: {label} ===")
        if hard:
            any_hard = True
            print(f"\nHARD bans ({len(hard)}) — fix before publishing:")
            for h in hard:
                print(h)
        if soft:
            print(f"\nSoft flags ({len(soft)}) — review if dense:")
            for s in soft:
                print(s)
        if not hard and not soft:
            print("  Clean. No tells found.")
        if remember and closer:
            with open(CLOSERS_LOG, "a", encoding="utf-8") as f:
                f.write(closer + "\n")
            print(f"\n  (Logged this closer for future self-similarity checks.)")

    print("\n" + ("FAIL — hard bans present." if any_hard else "PASS — no hard bans."))
    sys.exit(1 if any_hard else 0)

if __name__ == "__main__":
    main()
