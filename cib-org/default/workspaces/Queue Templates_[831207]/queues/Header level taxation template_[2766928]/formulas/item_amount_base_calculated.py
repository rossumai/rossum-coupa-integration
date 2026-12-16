def credit(v):
    # credit notes: uniform lines are all credits, on mixed ones the lines with the header's sign are;
    # a credit gets the sign of the setting (credit_notes_amounts), a debit the other one
    s = -1 if field.credit_notes_amounts == 'negative' else 1
    header_negative = not (default_to(field.amount_total_base, 0) > 0 or default_to(field.amount_total, 0) > 0)
    line_negative = (default_to(field.item_total_base, 0) < 0 or default_to(field.item_amount_base, 0) < 0
                     or default_to(field.item_quantity, 0) < 0)
    is_credit = field.credit_note_lines_polarity != 'mixed' or line_negative == header_negative
    return s * abs(v) if is_credit else -s * abs(v)

v = None
if field.document_type == 'credit_note':
    if is_set(field.item_amount_base):
        v = credit(field.item_amount_base)
    elif not is_empty(field.item_quantity_calculated) and field.item_quantity_calculated != 0 and not is_empty(field.item_total_base):
        v = credit(field.item_total_base / field.item_quantity_calculated)
else:
    if is_set(field.item_amount_base):
        v = field.item_amount_base
    elif not is_empty(field.item_quantity_calculated) and field.item_quantity_calculated != 0 and not is_empty(field.item_total_base):
        v = field.item_total_base / default_to(field.item_quantity_calculated, 1)

v