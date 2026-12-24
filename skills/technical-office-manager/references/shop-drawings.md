# Shop drawings and consultant comments

## Contents
1. Intake checklist
2. Responding to a consultant rejection or comments
3. Drawing standards (the "craftsman can read it" rule)
4. File formats and checks
5. Finishes and tiling drawings
6. The separate explanation file

## 1. Intake checklist
1. The source drawing (DWG, DXF or PDF), with its current revision and drawing number.
2. The consultant's comment sheet or marked-up PDF, and the review status code (for example A / B / C / D, or Approved / Approved as noted / Revise & resubmit / Rejected; use the project's own codes).
3. What the new revision must be called: the drawing number, the revision, and whether the revision is issued as a new file or in the same file.
4. Everything the comments touch that isn't on the drawing:
   - heights and levels, ceiling levels
   - tile and material sizes, their orientation, joint width, the minimum cut
   - fixture heights
   - slopes
   - the material codes in the finishes schedule
5. The title block data: project, parties, drawn by, checked or approved by, date, sheet size.
6. The output constraints:
   - the CAD version the recipients use (save to an old version, such as AutoCAD 2000 or 2004, if in doubt)
   - colour or monochrome printing
   - the paper size

## 2. Responding to a consultant rejection or comments
1. **Number every comment**, in the consultant's own order. Transcribe each one exactly, from the markup and the comment sheet.
2. For each comment, decide:
   - **done**: what changed, and on which sheet or view
   - **clarified**: no change, with the reason and the evidence
   - **not possible / needs decision**: say why, and what's needed
3. Typical consultant asks, and what satisfies them:
   - "Floor plan missing": a plan view of the floor finish, with the tile layout, setting-out dimensions, cuts and slopes.
   - "Duplicate section names": rename them so each section is unique, and keep the plan's section marks consistent.
   - "Show slope": arrows with % toward the drain, plus spot levels if levels are given.
   - "Clarify materials / IF??": every tag on the drawing exists in the finishes schedule with a full description, and no tag is undefined or duplicated.
   - "Centre the layout on fixtures": tile joints or tile centres aligned on the fixture axis (WC, basin, window, niche), with cuts dimensioned. Keep cuts at or above the agreed minimum (often 1/2 tile or 15 cm). If centring forces a smaller cut, state the conflict and ask.
   - "Show shower details": the mixer and head heights, the type of shower area (open or enclosed), the drain, and the waterproofing turn-up if specified.
4. Don't change anything the consultant didn't comment on, unless it's needed to satisfy a comment or it's an obvious error. In that case list it in the explanation file.

## 3. Drawing standards (the "craftsman can read it" rule)
The drawing is read by a craftsman on site, often printed small and in black-and-white.
- **No overlaps:**
  - no text on text
  - no text on lines or hatch (cut the hatch around the text, or move the text)
  - no dimension text on other dimension text
  Check every view at print scale.
- **Every line means something.** Remove stray lines, leftover construction lines, duplicate joint lines, orphan ticks, and old outlines.
- **Dimensions:**
  - Keep the ones a craftsman needs: setting-out point, cuts, overall size, heights.
  - Collapse repeats into chains such as `cut | n@0.60 | cut`.
  - Delete redundant dimensions.
- **Monochrome:** if the printer is mono, everything must read in black. Distinguish by lineweight and pattern, not by colour. Hide or no-plot helper layers.
- **No explanatory paragraphs inside the drawing.** Explanations go in the separate explanation file.
- Keep the main drawing's character: scale, layout and title block stay as they were, unless asked otherwise.

## 4. File formats and checks
- **DXF:** save in the version the recipients need; AutoCAD 2000 (AC1015) is the safest. Then run `scripts/dxf_check.py <file>`, which must report `PROBLEMS: 0`. Also open or render the file, and check that every sheet or layout shows what's expected.
- **PDF:**
  - One page per sheet, in the correct paper size.
  - Verify it's black-only when mono printing is required: render the pages and count non-grey pixels.
- If you edit with a library such as ezdxf, watch for these:
  - **Dimension styles whose rounding setting is 0.** They may render values as "0" or "1". Override the rounding and precision explicitly, and re-render.
  - **Associative hatches.** When the user wants an area editable by dragging its boundary, create one hatch per area, associated to a boundary polyline. Put the boundary on a no-plot layer.
  - **Stale data.** Remove old xdata, dangling handles and unused blocks before saving.
- Render every modified view as an image and inspect it yourself before delivery. Look for overlaps, leftovers and wrong values.

## 5. Finishes and tiling drawings
Ask for, and dimension:
- the tile size and orientation, for example 60 wide × 30 high
- the joint width
- the start point or centre line
- the minimum cut
- the bottom and top cuts on walls
- the ceiling or soffit level
- the skirting height
- the slope % and the drain position

Tags must match the finishes schedule exactly. Give each wall and floor zone its own hatch, aligned to its setting-out point. Cut the hatch around fixtures, openings, niches, tags and texts.

## 6. The separate explanation file
Write a markdown or PDF file, separate from the drawing, containing:
- The header: project, drawing number, the revision, and the review reference being answered.
- **The comment-response table**: the consultant's comment number, the comment, what was done, and where (sheet and view).
- Other changes made, with the reason for each.
- **Not done or needs a decision**: each item, the reason, and what's required.
- The file checks performed, with their results.
