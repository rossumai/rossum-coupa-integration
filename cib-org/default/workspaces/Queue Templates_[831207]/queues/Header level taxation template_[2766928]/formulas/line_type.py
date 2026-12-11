# A credit note linked to an original line takes the original's type; else the PO line's
if field.document_type == 'credit_note' and not is_empty(field.original_line_type_match):
    field.original_line_type_match
elif field.po_line_type_match == 'OrderAmountLine':
    "InvoiceAmountLine"
else:
    "InvoiceQuantityLine"