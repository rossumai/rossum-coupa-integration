# A credit-note line linked to an original line takes the original's type; else the PO line's. The lines of a document
# without a PO are amount lines (Coupa gets the line's net), on invoices and credit notes alike.
if field.document_type == 'credit_note' and not is_empty(field.item_original_line_type_match):
    field.item_original_line_type_match
elif field.item_po_line_type_match == 'OrderAmountLine':
    "InvoiceAmountLine"
elif field.po_backed == 'false':
    "InvoiceAmountLine"
else:
    "InvoiceQuantityLine"