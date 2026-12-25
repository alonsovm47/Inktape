# Inktape
> Prove you wrote your manuscript.

A minimalist, free, and open-source word processor to combat the AI slop epidemic and the author crisis.

## The Problem
In this age of generative AI, authors get accused of using LLMs to write their novels, and are treated as guilty until proven innocent. A single unfounded accusation can damage a career, or worse, ruin it altogether. Editors and publishing houses rely on unreliable "AI prose detectors," and hard-won artisanal manuscripts end up falsely flagged as AI-generated, costing authors (especially debut writers) book deals.

To fight back, writers are routinely told to "keep receipts", notebooks, outlines, handwritten pages. In practice, those rarely prove you drafted the manuscript itself.

Many authors have jokingly argued they would need to livestream their writing sessions just to prove they wrote their drafts. That joke is the core insight.

## My Solution
I wanted to do something about it, so I built Inktape. It records your writing sessions in a lightweight text ledger (no MP4 bloat, no wasted disk space) where every keystroke carries a timestamp and is cryptographically chained, so the file can be audited and analyzed statistically. On top of that, copy, cut, and paste are blocked, the only way text enters the `.inkt` file is by typing it manually.

## Features

- **Strict Hemingway Mode (Toggleable):** Blocks `BackSpace`, `Delete`, `Ctrl+H`, arrow/navigation keys, text selection, and mouse repositioning so drafting stays strictly forward-only (clipboard shortcuts are blocked across the editor).
- **Single-File `.inkt` Format:** Human-readable JSONL log starting from a `GENESIS` hash, recording sequence numbers, UNIX millisecond timestamps, inter-keystroke deltas (`dt_ms`), and SHA-256 hashes.
- **Live Integrity Verification:** Every time you open a project, Inktape reconstructs the manuscript from the keystroke ledger and verifies the entire hash chain (`Chain: OK` / `BROKEN`).
- **Lightweight Chapter Sidebar (`~`):** Start any line with `~Chapter Title` to populate the collapsible sidebar with jump-to-chapter navigation, live per-chapter word counts, and hover tooltips for long titles.
- **Dual Progress Tracking:** Built-in progress bars for both your Manuscript Target and your Session Goal.
- **Distraction-Free Comfort:** Light/Dark themes, text alignment cycling (`Center`, `Left`, `Right`, `Justify`), and quick em-dash insertion (`—` via button, `Ctrl+Shift+M`, or `Alt+-`).
- **Clean `.txt` Export:** Exports your draft wrapped to 78 characters per line.

## Download and Install
Grab a standalone 64-bit build from **Releases** (when published), or run directly from source with Python 3.10+ and Tkinter:

```bash
python main.py
```

## Notes
1. it may be somwewhat ironic but I AI coded this tool because I don't know how to code
2. This readme is mostly handwritten with some AI improvements
3. Inktape may be flagged as malware on some devices (false positive), If you don't trust it you can build Inktape into an executable yourself with PyInstaller or equivalents by bundling `main.py` into `Inktape`
