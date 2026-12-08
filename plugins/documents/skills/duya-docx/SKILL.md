---
name: docx
description: Create, inspect, and revise Word documents while preserving content, structure, and page layout.
---

# Word documents

Use this workflow for DOCX deliverables. Start by clarifying whether the
reader needs a clean copy, a redline, or both. Preserve the original and do
the work in an authorized workspace, not in the installed skill directory.

## Inspect and edit

- For a quick inventory, use available local DOCX tools. A DOCX is a ZIP
  package; inspecting its parts can distinguish body text, lists, styles,
  headers, footers and relationships. Duya's text `read` does not decode
  DOCX itself.
- Prefer the input's existing styles, section breaks and table formatting
  when editing a document. Do not rebuild it just to make a small correction.
- For new documents, prefer named paragraph styles and real lists and tables.
  Choose a paper size and margins for the intended reader. Verify inserted
  images and links point to the intended content.
- Use a local tool such as `python-docx` only if available and suitable.
  For tracked changes, comments or rich Word features, verify the chosen
  tool preserves them before touching the only copy.

## Verify

1. Reopen the output. Confirm headings, tables, references, links and required
   content are present; compare against the input where relevant.
2. If a local renderer is available, export a temporary PDF or page images.
   Inspect them with Duya's `view_image` if the model supports vision. Keep
   each PNG or crop within the tool limit and check page breaks, table
   overflow and headings stranded at page bottoms.
3. If visual verification is unavailable, say so. Do not imply that
   structural checks guarantee how the document will look in Word.
