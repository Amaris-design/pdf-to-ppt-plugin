# PDF to PPT Plugin

A Claude Code plugin that converts PDF files into PowerPoint presentations — one PDF page per slide with full-screen rendered images.

## Features

- One-click conversion: provide a PDF path, get a PPT back
- Preserves original layout via page rendering
- Auto-installs dependencies (pymupdf, python-pptx, pillow)
- Built-in verification: validates page count matches slide count

## Prerequisites

- Python 3.8+
- Claude Code CLI

## Installation

### From local directory

```bash
claude --plugin-dir ./pdf-to-ppt-plugin
```

### From settings (recommended)

Add to your project's `.claude/settings.local.json`:

```json
{
  "plugins": {
    "enabledPlugins": ["pdf-to-ppt-plugin"],
    "paths": {
      "pdf-to-ppt-plugin": "/path/to/pdf-to-ppt-plugin"
    }
  }
}
```

## Usage

Invoke the skill:

```
/pdf-to-ppt /path/to/document.pdf
```

Or simply tell Claude:

```
Convert this PDF to a PPT: /path/to/document.pdf
```

The output file is saved as `{original_name}.pptx` alongside the input.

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
3. The script renders each PDF page at 2x resolution as a PNG image
4. Each image is placed full-screen on a blank PPT slide (16:9)
5. The output PPT is saved and verified

## License

MIT
