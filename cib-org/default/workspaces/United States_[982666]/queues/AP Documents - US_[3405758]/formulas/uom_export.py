# A credit note linked to an original line takes the original's unit of measure (Coupa links by description, PO line
# and unit of measure); else the PO line's, else EA
if field.document_type == 'credit_note' and not is_empty(field.original_line_uom_match):
    field.original_line_uom_match
elif field.po_line_uom_match:
    field.po_line_uom_match
else:
    "EA"