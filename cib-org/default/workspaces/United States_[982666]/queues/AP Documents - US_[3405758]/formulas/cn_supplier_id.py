# The supplier's Coupa id as a number, for the original invoice match; -1 (no supplier has it) unless the document is a
# credit note with a supplier
-1 if field.document_type != 'credit_note' or is_empty(field.sender_match) else int(float(field.sender_match))