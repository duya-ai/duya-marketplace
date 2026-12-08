---
name: pptx
description: Create or revise PowerPoint decks and verify their content and rendered slide layout.
---

# Presentation workflows

Decide what the audience should understand or do. Identify required slides,
source material and the intended audience before building. Add references
for specific claims and data rather than treating visual polish as evidence.

- For an existing deck, preserve its slide dimensions, theme and masters
  unless the user asks for redesign. Check notes and slide order when
  splitting, merging or rearranging.
- For a new deck, give each slide a clear takeaway. Keep charts readable
  at normal viewing size and label units, time ranges and missing data.
  Prefer editable slide elements when the deck will be maintained by others.
- Use a tool already available in the workspace, such as a local presentation
  library or LibreOffice. Work on a new file or a copy. Reopen the final
  deck and confirm the slides, notes and links expected in the brief survived.
- When possible, render slides and inspect them with `view_image`. Look for
  overlapping text, unexpected line breaks, clipped legends and low contrast.
  If rendering is unavailable, distinguish structural verification from
  visual review.

## Workbench preview

If the user wants an interactive preview, compute the PPTX SHA-256 before
rendering. In the already authorized workspace, render the deck to a PDF and
then to numbered `page-1.png`, `page-2.png`, etc. (LibreOffice and Poppler are
one option). Use a fresh temporary page directory and a dedicated output folder
for this deck. After rendering:

```sh
python3 /agent/marketplace/duya-official.presentations/skills/duya-pptx/scripts/publish-preview.py \
  file.pptx rendered-pngs preview-output --source-sha256 "$HASH_BEFORE_RENDER"
```

Tell the user to open **Presentation preview** next to Files and Changes and
select the output folder. They grant access to that folder in the picker; do not
request whole-workspace access. If live folder access is unavailable, import a
new snapshot after publishing an update. Never put slide bytes into a model
message or into the attachment cache just to display them.
