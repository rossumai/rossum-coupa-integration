# A credit note linked to an original line takes the original's type; else the PO line's. A document without a PO is
# an amount line (Coupa gets its net), as its line items would be.
if field.document_type == 'credit_note' and not is_empty(field.original_line_type_match):
    field.original_line_type_match
elif field.po_line_type_match == 'OrderAmountLine':
    "InvoiceAmountLine"
elif field.po_backed == 'false':
    "InvoiceAmountLine"
else:
    "InvoiceQuantityLine"