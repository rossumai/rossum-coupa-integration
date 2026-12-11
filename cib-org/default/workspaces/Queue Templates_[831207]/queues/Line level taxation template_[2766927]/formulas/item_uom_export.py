# A credit-note line linked to an original line takes the original's unit of measure (Coupa links by description,
# PO line and unit of measure); else the PO line's, else EA
if field.document_type == 'credit_note' and not is_empty(field.item_original_line_uom_match):
    field.item_original_line_uom_match
elif field.item_po_line_uom_match:
    field.item_po_line_uom_match
else:
    "EA"