---
name: pdf-to-ppt
description: Convert PDF files into PowerPoint presentations
user-invocable: true
allowed-tools: Bash, Read, Write
argument-hint: [path-to-pdf]
---

# PDF to PPT

When the user provides a PDF file:

## Objective

Convert the PDF into a PowerPoint presentation automatically.

## Workflow

1. **Locate** the PDF file path provided by the user.

2. **Run the converter** by executing:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/convert.py" "<path-to-pdf>"
   ```

   The script handles everything — dependency auto-install, conversion, and verification.

3. **Verify** the output:
   - Confirm the output PPT exists at `{original_name}.pptx`
   - Confirm PDF page count equals PPT slide count (the script checks this)

## Default Behavior

- One PDF page = one PPT slide
- Preserve original layout
- Execute automatically
- Minimize questions to the user

## Output

Return the path of the generated PPT file.
