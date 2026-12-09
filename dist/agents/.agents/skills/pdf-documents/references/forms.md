# Filling a PDF form

Four steps, in this order. Skipping the last one is how a filled form ships with values in the wrong boxes.

1. **List the fields.** `python3 scripts/pdf_tool.py info form.pdf --fields` prints field names, types and current values. Field names are what you fill by, never positions.
2. **Fill by name.** Build a JSON map of field name to value and pass it with `--fill map.json`. Values are strings; a checkbox takes `true` or `false`; a choice field takes one of the options printed in step 1.
3. **Render and look.** Convert the filled page to an image and inspect it. Values in the wrong field, clipped text, or a checkbox that did not flip are all visible and none of them raise an error.
4. **Report what changed.** Name the fields filled, the fields left empty, and the page count.

If the form has no fillable fields, it is a flat scan. Say so and offer OCR plus an annotation overlay instead of pretending a fill worked.
