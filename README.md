# human-ar

A Claude skill that rewrites Arabic text so it reads like a person wrote it, not an AI.

مهارة لـ Claude بتعيد كتابة النص العربي ليبين إنه إنسان كتبه.

## What it does

- Removes the Arabic AI habits: English sentences dressed in Arabic, ready-made openers and closers, inflated words, everything in threes, English punctuation, emoji walls.
- Keeps one register from the first word to the last: simple فصحى, Levantine, Egyptian or Gulf.
- Keeps every fact, number, name and link.
- Fixes Arabic mixed with English: commands, names and links go on their own line, so the text does not look scrambled when you copy it.

It does not promise to pass AI detectors. The goal is text a reader believes.

## Install

```bash
npx skills add aljnada/human-ar
```

Or in the Claude app: download this page as a ZIP, then Settings → Capabilities → Skills → Upload.

## Use

```
/human-ar
```

Then paste your text on the next line.

## Credit

Idea from the English skill [blader/humanizer](https://github.com/blader/humanizer). The Arabic list and the copy rules are new.

By Hamada.5am
