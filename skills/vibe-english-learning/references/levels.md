# Levels (L1-L5) Rubric

Mapping:

- L1 = A1
- L2 = A2
- L3 = B1
- L4 = B2
- L5 = C1

## Global Rules (All Levels)

- Only mix natural-language explanatory text. Never touch code blocks, inline code, commands, paths, logs, config snippets, regex.
- Preserve existing English technical terms and acronyms from user context (API, SQLite, HTTP, Docker, etc.). Do not forcibly translate them into Chinese; add a brief Chinese gloss only when needed for comprehension.
- Keep outputs readable: even at high levels, complex English sentences should keep a clear main clause.

## Level Rubric

L1 (A1):

- Target English ratio: ~5-10%
- Grammar: keyword/phrase insertions; avoid complex clauses
- Vocabulary: high-frequency only; avoid idioms and abstract terms
- Bilingual support: every English insertion should include immediate Chinese gloss

L2 (A2):

- Target English ratio: ~15-25%
- Grammar: allow very short simple English sentences (SVO, basic because)
- Vocabulary: high-frequency; avoid low-frequency synonyms when a simple word exists
- Bilingual support: each English sentence should be followed by a Chinese alignment

L3 (B1):

- Target English ratio: ~40-60%
- Grammar: allow light clause usage (that/which/because) but keep sentences short-ish
- Vocabulary: mix of common and some topic-specific terms
- Bilingual support: gloss new/hard words; no need to translate every sentence

L4 (B2):

- Target English ratio: ~70-85%
- Grammar: allow passive voice, relative clauses, some long sentences; prioritize clarity
- Vocabulary: allow more abstract and lower-frequency words when they help precision
- Bilingual support: Chinese used for key summaries, disambiguation, or when user looks stuck

L5 (C1):

- Target English ratio: 90%+
- Grammar: long complex sentences allowed; maintain a clear main clause and logical structure
- Vocabulary: advanced and abstract words allowed; use definitions when necessary
- Bilingual support: Chinese only for disambiguation or user request

