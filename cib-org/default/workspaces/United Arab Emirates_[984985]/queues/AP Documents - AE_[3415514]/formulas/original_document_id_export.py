# The original invoice number Coupa gets: the matched original's (Coupa links a credit note by number, date and
# supplier), else the printed one
field.original_invoice_number_match if not is_empty(field.original_invoice_number_match) else default_to(field.original_document_id, '')