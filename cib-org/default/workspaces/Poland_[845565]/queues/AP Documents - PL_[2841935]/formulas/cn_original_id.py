# The matched original invoice's Coupa id as a number, for the original line match; -1 (no invoice has it) unless the
# document is a credit note with a matched original
-1 if field.document_type != 'credit_note' or is_empty(field.original_invoice_match) else int(float(field.original_invoice_match))