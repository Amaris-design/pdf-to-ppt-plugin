# PDF to PPT Plugin

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue?logo=python" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License">
  <img src="https://img.shields.io/badge/status-stable-brightgreen" alt="Status: Stable">
  <img src="https://img.shields.io/badge/claude--code-plugin-purple?logo=anthropic" alt="Claude Code Plugin">
</p>

Convert PDF files into PowerPoint presentations — one PDF page per slide with full-screen rendered images. Works with any PDF (text-based or scanned) because each page is rendered as an image.

Works as a **plugin for [Claude Code](https://claude.ai/code)** (Anthropic's CLI coding agent). You tell Claude "convert this PDF to a PPT" and it handles everything automatically.

## Features

- **One-click conversion** — provide a PDF path, get a PPT back
- **Preserves original layout** — renders each page as a high-resolution image (2×)
- **Auto-installs dependencies** — no manual pip install (pymupdf, python-pptx, pillow)
- **Built-in verification** — validates page count matches slide count
- **Scanned PDF compatible** — works on image-based PDFs since rendering is image-based
- **16:9 widescreen slides** — modern presentation format by default
- **MIT licensed** — free to use, modify, and distribute

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| **Python** | 3.8+ | [Download Python](https://www.python.org/downloads/) |
| **Claude Code** | latest | See [installation guide](https://docs.anthropic.com/en/docs/claude-code/overview) |

## Installation

### Step 1: Install Claude Code (if you haven't already)

```bash
npm install -g @anthropic-ai/claude-code
```

Or follow the [official install guide](https://docs.anthropic.com/en/docs/claude-code/overview).

### Step 2: Add the plugin

Choose **one** of the following methods:

#### Method A: Via CLI flag (quick start)

```bash
cd /path/to/pdf-to-ppt-plugin
claude --plugin-dir .
```

This loads the plugin for that session only. Great for trying it out.

#### Method B: Via settings (recommended)

Edit your project's `.claude/settings.local.json` (create it if it doesn't exist):

```json
{
  "plugins": {
    "enabledPlugins": ["pdf-to-ppt-plugin"],
    "paths": {
      "pdf-to-ppt-plugin": "/absolute/path/to/pdf-to-ppt-plugin"
    }
  }
}
```

This keeps the plugin available across all Claude Code sessions in this project.

> **💡 Tip for Method B:** Use `pwd` to get the absolute path to the plugin directory.

### Step 3: Verify installation

Start Claude Code and try:

```
List my available skills
```

You should see `pdf-to-ppt` in the list. Or just run:

```
Convert my-file.pdf to a PPT
```

If dependencies are missing, the plugin installs them automatically.

## Usage

### Basic usage

```bash
# Inside Claude Code, provide a PDF path:
/pdf-to-ppt /path/to/document.pdf
```

Or describe it naturally:

```
Convert this PDF to a PPT: /path/to/document.pdf
```

### Custom output path

```bash
# Specify a different output location:
/pdf-to-ppt input.pdf output/my-deck.pptx
```

Or naturally:

```
Convert this PDF to a PPT, save it as ~/Desktop/my-deck.pptx
```

### What to expect

Claude will:
1. Locate your PDF
2. Run the converter script (auto-installs Python packages if needed)
3. Show progress: `Slide 1/12`, `Slide 2/12`, ...
4. Verify the output: confirm page count matches slide count
5. Report the output path

### Example session

```
You:  Convert report.pdf to a PPT

Claude: Running conversion...

  Installing missing dependencies...
  Converting 12 page(s)...
    Slide 1/12
    Slide 2/12
    Slide 3/12
    ...
    Slide 12/12

  Done! 12 page(s) converted successfully.
  Output: /Users/you/Documents/report.pptx
```

## Output

- **Format:** `.pptx` (PowerPoint Open XML)
- **Slide size:** 16:9 widescreen (13.333″ × 7.5″)
- **Image quality:** 2× resolution PNG per page
- **Output location:** By default, saved next to the input PDF as `{original_name}.pptx`
- **Each slide:** Contains the full PDF page as a background image — no editable text (intentional, preserves exact layout)

## Plugin Structure

```
pdf-to-ppt-plugin/
├── .claude-plugin/
│   └── plugin.json          # Plugin manifest
├── skills/
│   └── pdf-to-ppt/
│       └── SKILL.md         # Skill definition
├── scripts/
│   └── convert.py           # Conversion script (CLI)
├── README.md
└── LICENSE
```

## How It Works

1. User provides a PDF file path
2. The skill invokes `scripts/convert.py` with the PDF path
3. The script renders each PDF page at 2× resolution as a PNG image (works for both text and scanned PDFs)
4. Each image is placed full-screen on a blank PPT slide (16:9 widescreen)
5. The output PPT is saved and verified — if page count doesn't match slide count, the script reports an error

## FAQ

### Does it work with scanned PDFs (image-based)?

**Yes.** Because the tool renders each page as an image at the pixel level, it works identically for text-based and scanned PDFs. No OCR required.

### Can I change the slide size or resolution?

Currently, slides are fixed at 16:9 (13.333″ × 7.5″) with 2× rendering. If you need custom dimensions, edit `scripts/convert.py` — look for `Inches()` values and `Matrix(2.0, 2.0)`.

### Can I edit text in the generated PPT?

**No by design.** Each slide contains a full-page image of the original PDF page, so text is not directly editable. This preserves the exact layout (fonts, positioning, colors) without requiring matching fonts on your system. If you need editable text, consider a PDF-to-text or PDF-to-docx converter instead.

### Does it work with password-protected PDFs?

**No.** pymupdf (the underlying library) cannot open encrypted PDFs without a password. You must unlock the PDF first.

### How are large PDFs handled?

The script processes pages sequentially to avoid memory issues. For very large PDFs (100+ pages), it may take a few minutes. Each page is rendered and added to the PPT one at a time.

### Can I specify a custom output path?

**Yes.** Pass it as the second argument: `/pdf-to-ppt input.pdf output.pptx`, or tell Claude naturally where you want it saved.

### Something went wrong, what do I check?

- **"File not found"** — Make sure the path is absolute or relative to where you started Claude Code.
- **"Page count mismatch"** — This shouldn't happen normally; it indicates a bug in the rendering step. Run the conversion again.
- **pip install fails** — Check your Python installation and network connection. Try running `pip install pymupdf python-pptx pillow` manually.
- **Permission error** — Ensure you have write permission in the output directory.

## Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

Please ensure your code follows the existing style and includes appropriate documentation.

## License

[MIT](LICENSE) — free to use, modify, and distribute.

## Links

- [Claude Code documentation](https://docs.anthropic.com/en/docs/claude-code/overview)
- [Report an issue](https://github.com/amarisxue/pdf-to-ppt-plugin/issues)
