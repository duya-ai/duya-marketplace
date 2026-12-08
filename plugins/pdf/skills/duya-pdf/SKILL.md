---
name: pdf
description: Read, generate, review and validate PDF files, including forms and image-based pages.
---

# PDF workflows

Choose the path based on what the user needs: reliable text extraction,
layout review, new output, or an edited form. Work on a copy for existing
PDFs. Do not remove encryption or alter signed files without explicit user
direction and the required access.

- Extract a sample page first. When text is blank, garbled or visibly
  reordered, render the page rather than trusting extraction; distinguish
  text-layer PDFs from scanned pages. Use an already available OCR tool when
  needed and verify ambiguous names, numbers and units against the image.
- With local Poppler available, use `pdfinfo` for basic metadata and
  `pdftoppm` for page images. Render into the authorized workspace, then use
  `view_image` with a vision-capable Duya model. Crop or downscale large
  screenshots before asking for inspection.
- For forms, compare actual field values after saving and visually review
  the edited fields. Preserve interactivity unless the user asks to flatten.
  Check document page count, size, orientation, and required annotations.
- For generated PDFs, check both the text and the rendered pages. Look
  especially at clipped tables, missing fonts, small legends and awkward
  page breaks. If tooling prevents a check, name the check that remains
  unverified rather than reporting a pass.
