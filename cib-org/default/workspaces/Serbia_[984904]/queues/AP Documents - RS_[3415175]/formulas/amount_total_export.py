# The gross total Coupa gets (supplier-total, gross-total, total-with-taxes): on a credit note with the sign of the
# credit notes amounts setting, as its lines; else as captured
if is_empty(field.amount_total):
    0
elif field.document_type == 'credit_note':
    -abs(field.amount_total) if field.credit_notes_amounts == 'negative' else abs(field.amount_total)
else:
    field.amount_total