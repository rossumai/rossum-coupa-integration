def credit(v):
    # credit notes: uniform lines are all credits, on mixed ones the lines with the header's sign are;
    # a credit gets the sign of the setting (credit_notes_amounts), a debit the other one
    s = -1 if field.credit_notes_amounts == 'negative' else 1
    header_negative = not (default_to(field.amount_total_base, 0) > 0 or default_to(field.amount_total, 0) > 0)
    line_negative = (default_to(field.item_total_base, 0) < 0 or default_to(field.item_amount_base, 0) < 0
                     or default_to(field.item_quantity, 0) < 0)
    is_credit = field.credit_note_lines_polarity != 'mixed' or line_negative == header_negative
    return s * abs(v) if is_credit else -s * abs(v)

value = None
if field.document_type == 'credit_note':
    if not is_empty(field.item_total_base):
        value = credit(field.item_total_base)
    elif not is_empty(field.item_amount_base_calculated) and not is_empty(field.item_quantity_calculated):
        value = credit(field.item_amount_base_calculated * field.item_quantity_calculated)
else:
    if not is_empty(field.item_total_base):
        value = field.item_total_base
    elif not is_empty(field.item_amount_base_calculated) and not is_empty(field.item_quantity_calculated):
        # unit price x quantity, negative when the captured price or quantity is (e.g. returned deposits)
        value = abs(field.item_amount_base_calculated * field.item_quantity_calculated)
        if default_to(field.item_amount_base, 0) < 0 or default_to(field.item_quantity, 0) < 0:
            value = -value

value