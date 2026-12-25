# Inktape
> Prove you wrote your manuscript.

A minimalist free and open-source word processor to combat the AI slop epidemic and the author crisis.

## The problem
In this age of generative AI, authors get accused of using LLMs to write their novel, and they are treated as guilty untill proven innocent. One simple unfounded accusation is enough to damage a career, or worse, ruin it altogether. Editors and Editing houses use phony tools like Pangram to "detect AI prose" and because of this, hard worked artisanal manuscripts end up incorrectly flaged as AI generated, making authors (especially debut authors) lose book deals. 
To combat this authors are commonly advised to keep receipts of their work, (i.e handwritten manuscripts, notebooks, etc). But in practice these proofs don't help proving you wrote your novel.

Many authors have jokingly argued that "they would need to livestream their writing sessions to prove they wrote their drafts" This idea is key.

## My Solution
I wanted to do something about it, so I designed this program. Inktape records your writing sessions in a lightweight text file (no MP4 bloat, it respects your disk space), every keystoke has a timestamp and it is hashed, the file can be audited and analyzed statistically to prove you wrote your manuscript. On top of that, Inktape does not allow you to copy, cut, or paste text. The only way to get text into the `.inkt` file is to write it manually.

## Features

* **Strict Hemingway Mode (Toggleable):** Blocks `BackSpace`, `Delete`, `Ctrl+H`, arrow/navigation keys, text selection, mouse repositioning, and clipboard shortcuts (`Ctrl+C/V/X`, right-click menus) so your draft only moves forward.
* **Single-File `.inkt` Format:** Human-readable JSONL log starting from a `GENESIS` hash, recording sequence numbers, UNIX millisecond timestamps, inter-keystroke deltas (`dt_ms`), and SHA-256 hashes.
* **Live Integrity Verification:** Every time you open a project, Inktape reconstructs the manuscript from the keystroke ledger and verifies the entire hash chain (`Chain: OK` / `BROKEN`).
* **Lightweight Chapter Sidebar (`~`):** Start any line with `~Chapter Title` to automatically populate the collapsible sidebar with jump-to-chapter navigation, live **per-chapter word counts**, and hover tooltips for long titles.
* **Dual Progress Tracking:** Built-in progress bars for both your **Manuscript Target** and your **Session Goal**.
* **Distraction-Free Comfort:** Light/Dark themes, text alignment cycling (`Center`, `Left`, `Right`, `Justify`), and quick em-dash insertion (`—` via button, `Ctrl+Shift+M`, or `Alt+-`).
* **Clean `.txt` Export:** Exports your finished draft wrapped cleanly to 78 characters per line.


## Download and Install


### Notes
1. Inktape is meant to write drafts you can prove your typed. It is not designed to thorougly edit your manuscript. For that you export as text file to edit in your wordprocessor of your preference.

2. It may be ironic, but I did use AI to code Inktape because I am not a programmer, but this README is mostly handwritten.
