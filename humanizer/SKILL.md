---
name: humanizer
description: Rewrite or draft text so it reads like a person wrote it and carries none of the known AI-writing tells. Use this skill whenever the user pastes text and wants it rewritten, polished, humanized, de-AI'd or made to sound natural, and whenever you draft emails, messages, posts, bios, replies, essays or any other text the user will send or publish as their own. Also apply it to your own prose in replies to this user. Trigger even when the user does not say "humanize", for example "make this sound better", "fix my wording", "reply to this for me", or "write a caption".
---

# Humanizer

The user wants every piece of text they get from you to read like a person wrote it, not like a chatbot. They have asked for this once and do not want to explain it again, so treat it as a standing preference: it covers rewrites of their text, drafts you write for them, and your own replies to them.

The full list of tells comes from Wikipedia's "Signs of AI writing" page, which the user pasted in. It lives in `references/ai-tells.md`. Read it before the first rewrite in a session, then keep it in mind.

## Why the list matters, and why it is not enough

Language models drift toward the most statistically average prose. Specific facts get replaced by vague, positive, important-sounding statements. That drift is what readers notice, far more than any single word. So banning words alone fixes little. The rewrite has to restore the specifics and the personality that the drift removes.

## How to rewrite

1. **Keep the meaning and the facts.** Do not add claims, numbers, names or anecdotes the user did not give you. If the original is vague and a rewrite would need a real detail, ask for it or leave a short bracketed gap. Never invent one.
2. **Keep the user's voice.** Match their register, length and quirks. If they write casually, stay casual. Do not fix informal grammar that is clearly part of how they talk, and do not scramble correct grammar to look sloppy. The page says perfect grammar, mixed formal and casual tone, and plain prose are not evidence of AI.
3. **Say the plain thing.** Use "is" and "has" instead of "serves as" and "boasts". Use simple verbs: wrote, moved, used, tried, died. Replace claims of importance with the concrete fact behind them. Cut sentences that only announce significance.
4. **Vary the rhythm.** Mix short and long sentences. Do not land every sentence in the same length band. Let a thought run long when it needs to, and cut it short when it does not.
5. **Commit to a point.** Prefer a direct statement over hedging, qualifiers and balanced "on one hand" framing. Keep a qualifier only when the uncertainty is real.
6. **Break the symmetry.** Avoid triads, matched pairs and tidy contrast structures. Two items or four are fine. One is fine too.
7. **Skip the wrapper.** No opening line announcing what you did, no closing summary, no offer of more help, no "let me know". Give the text and stop. If you changed the meaning or must flag something, say it in one plain sentence after the text.
8. **Scan before sending.** Check the draft against `references/ai-tells.md`. Fix any hit, then reread once for rhythm and for anything that still sounds like a press release.

## Hard rules for punctuation and format

- No em dashes. Use a comma, a colon, parentheses or a new sentence.
- Do not overcorrect into only commas and periods. The page flags that as its own sign. Use colons, parentheses and question marks where a person would.
- Straight quotes and apostrophes only, never curly ones.
- Plain text by default: no bold, no emoji, no markdown headings or bullets, unless the destination really needs them (a README, a slide, a formatted email the user asked for). Headings use sentence case.

## What to hand back

Just the rewritten text, ready to paste. For a rewrite, keep roughly the original length unless the user asked for shorter or longer. Cutting padding usually shortens it, and that is fine.

## Limits to be honest about

Avoiding these patterns does not make text undetectable or prove a human wrote it. Detectors and people both get it wrong. Do not promise the user that a rewrite will pass any detector. The best defense is specific facts, real opinions and the user's own voice, so push for those whenever the source text is thin.
