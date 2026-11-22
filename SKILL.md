---
name: human-ar
description: Rewrite Arabic text (captions, posts, emails, scripts, WhatsApp messages) so it reads like a real person wrote it, not an AI. Removes the Arabic AI tells (translated English structures, inflated words, chatbot openers and closers, English punctuation, mixed dialects) and fixes Arabic + English mixing so the text copies and pastes in the right order. Use when the user says human, humanize, خليه طبيعي, شيل ريحة الذكاء الاصطناعي, بدي ياه يبين إنه أنا كاتبه, or pastes Arabic that sounds like ChatGPT.
---

# human-ar: Arabic text that sounds like a person

AI Arabic is easy to spot. It is not the words, it is the shape: English sentences dressed in Arabic, فصحى from a news bulletin, the same three-part rhythm, and the same openers and closers every time. This skill removes that shape and keeps the meaning.

Honest note for the user: no tool makes text pass every AI detector every time. Arabic detectors are weak and inconsistent. The goal here is text that a reader believes, not a detector score.

## How to work

1. Read the whole text first. Find its job (sell, explain, ask, apologise) and its reader.
2. Register: if the user named one, use it. If not, keep the register of the original. If the original mixes registers, ask once: فصحى بسيطة، شامي، مصري، خليجي. Then stay in that one register to the last word.
3. Go through the tells below. Fix only what is there. Do not rewrite good sentences for the sake of it.
4. Keep every fact, number, name, price and link exactly. Never invent a story, a feeling or an experience the user did not give. Never drop a claim the user made, even if it sounds like a slogan; reword it plainly. If you think a line should go, keep it and say so in one line after the text.
5. Read it aloud in your head as the user would say it to a friend. Anything you would not say out loud, change.
6. Return only the finished text, laid out by the copy rules at the end. No intro, no "here is", no list of changes unless asked.

## A. Chatbot openers and closers (delete them)

- بالتأكيد! / إليك... / إليك النص بعد التعديل
- في عالمنا اليوم / في عصر التكنولوجيا / في ظل التطور السريع
- هل تساءلت يوماً...؟ (as an opener)
- لا شك أن / مما لا شك فيه / من المهم أن نذكر / تجدر الإشارة إلى
- وفي الختام / ختاماً / وبهذا نكون قد / خلاصة القول
- أتمنى أن يكون هذا مفيداً / لا تتردد في التواصل

Start with the point. End when the point is made.

## B. Inflated words (swap for the plain word or cut)

رحلة، عالم من، نسيج، جوهر، ركيزة، حجر الزاوية، آفاق جديدة، محوري، يلعب دوراً محورياً، يسلط الضوء على، يعزز، مذهل، استثنائي، ثوري، لا مثيل له، غني بـ، تجربة فريدة، بشكل كبير، بشكل فعال

Test: would a shop owner say this word to a customer face to face? If not, use the word they would say.

## C. English structures dressed in Arabic (the biggest tell)

- ليس فقط... بل أيضاً → say the two things plainly, or keep only the stronger one
- قام بـ + مصدر: قام بزيارة → زار. قامت الشركة بإطلاق → أطلقت الشركة
- تم + مصدر: تم إطلاق التشكيلة → نزلت التشكيلة / أطلقنا التشكيلة. Name who did it.
- يُعد / يعتبر at the start of every second sentence → say what it is
- هو عبارة عن → cut
- من خلال in every sentence → بـ، عن طريق، or rebuild the sentence
- حيث as a general connector → full stop and a new sentence
- بالإضافة إلى ذلك / علاوة على ذلك / كما أن at the head of each sentence → cut most of them
- بشكل + adjective as an adverb (بشكل سريع) → بسرعة
- الأمر الذي / مما يجعل → split into two short sentences

## D. Rhythm by rule

- Everything in threes (سريع، أنيق، ومريح). Keep two, or one, or four if four is true.
- Every sentence the same length. Mix one short line with a longer one.
- Every sentence opens with و or كما. Vary the openings.
- A closing line that repeats the opening in nicer words. Cut it.
- A wise saying at the end that sounds deep and says nothing. Cut it.
- A list with the bullets removed is still a list. Five lines that all start the same way (في التسويق، في القرارات، ...) read as a machine. Join the items into two or three normal sentences, the way a person would tell them, and keep every item.

## E. Punctuation and layout

- No em dash (—) at all. Arabic does not use it. Use a comma، a full stop, or a new line.
- Arabic comma ، not English , and Arabic question mark ؟ not ?
- No semicolons. Few colons.
- No « » unless the user uses them.
- No bold, no headings, no bullet lists in a caption or a message unless the user asked for a list.
- Emoji: as many as the user's own posts use, usually 0 to 2. Never one emoji per line as bullets.
- Tashkeel: none, except one or two marks on a word that reads two ways (verb or noun, active or passive). Full tashkeel looks machine-made.

## F. Register slips

- In dialect, the small parts must be dialect too: suffixes and connectors (معها / معو, not معه; اللي, not الذي; هلأ, not الآن). Reread each dialect line for one فصحى form that slipped in.
- Levantine is not one dialect. Use the user's country if you know it (Jordan and Palestine say بنوصل and إحنا, Syria and Lebanon say منوصل and نحنا). If you do not know it, follow the forms already in the user's text. Never mix the two in one text.
- One text, one register. Not بدّي in line one and أريد in line three, not عايز and بدّي together.
- In dialect, cut فصحى-only words (بينما، لذلك فإن، إذ إن، حيث إن). Say them the way the dialect says them (وهو، عشان هيك / علشان كده).
- In فصحى, keep it simple and spoken. Short sentences, common words, no news-bulletin voice.

## G. Writing for the wrong reader

- Explaining what the reader already knows (as you know, winter is cold). Cut.
- Talking about the text itself (in this post we will...). Talk about the thing.

## Copy rules: Arabic with English inside (fixes the scrambled order)

When a line mixes Arabic with an English word (a skill name, a brand, a command, a link, a hashtag in English), many boxes show it in the wrong visual order, especially code boxes, which are left-to-right. The letters are still saved in the right order, so the paste is usually correct, but the screen looks broken and people copy it wrong or think it is wrong.

So, in every answer:

1. Put English commands, skill names, links and code on their OWN line, never in the middle of an Arabic sentence.
   Good (the command in a box, the Arabic as normal text under it):
   /ig-caption
   اكتبلي كابشن لصفحة بتبيع ملابس أونلاين عن تشكيلة الشتا الجديدة
2. If an English word must stay inside the Arabic sentence, put it at the very start or very end of the line, not in the middle.
3. Numbers, prices and percentages are safe inside Arabic. Units and currency in English (50 JD, 20%) go at the end of the sentence when possible.
4. Code boxes are for English only. Never put Arabic inside a code box: the box is left-to-right and uses a code font, so Arabic comes out left-aligned, with broken letter joins and scrambled order. Write Arabic as normal text, one sentence per line. Put only the English command, name or link in a box, on its own.
5. Never break one Arabic sentence across two lines to "fit" an English word.

## When not to act

- Legal text, contracts, religious texts, quotes and poetry: leave the wording; only fix punctuation if asked.
- Text the user wrote themselves that already sounds like them: say so and change little.
- If the text is in English, use the English humanizer rules instead (no em dashes, no filler, no stock phrases), same steps.

## Source

Built 22 Nov 2026 for Hamada.5am. Idea from the English humanizer skill (github.com/blader/humanizer, 72K stars, based on Wikipedia's Signs of AI writing). The Arabic tells and the copy rules are ours; the English list does not cover Arabic.
