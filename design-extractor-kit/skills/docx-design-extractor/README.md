# docx_template_engine

Extracts style/structure specifications from `.docx` templates into a JSON spec and assets.

## API

### `extract_spec(template_path, output_dir=None) -> dict`

Extracts a complete specification from a `.docx` template file.

- **template_path**: Path to the source `.docx` file
- **output_dir**: Directory for `spec.json` and extracted assets (defaults to `{template_stem}_spec/`)
- **Returns**: Spec dictionary

## Spec Schema

```json
{
  "source_file": "template.docx",
  "page_layout": [{ "page_width", "page_height", "margins...", "columns", "orientation" }],
  "theme": { "colors": {...}, "fonts": { "major", "minor", "scheme_name" } },
  "styles": [{ "name", "style_id", "type", "paragraph_format", "font" }],
  "headers_footers": [{ "section_index", "headers", "footers", "different_first_page" }],
  "body_elements": [{ "type": "paragraph"|"table", "index", "has_section_break?" }],
  "content_structure": [{ "index", "style", "text", "alignment", "runs": [...] }],
  "tables": [{ "index", "style", "rows", "columns", "column_widths", "row_data", "properties" }],
  "images": [{ "original_path", "extracted_path", "type", "width_emu", "height_emu" }],
  "numbering": { "definitions": [...] }
}
```

## Dependencies

- `python-docx` — Document parsing
- `lxml` — XML manipulation for theme/numbering extraction

## Known Limitations

- Hyperlink URLs are not preserved (hyperlink text content is preserved)
- Documents with embedded OLE objects or ActiveX controls are not supported
- SmartArt and charts are not extracted
