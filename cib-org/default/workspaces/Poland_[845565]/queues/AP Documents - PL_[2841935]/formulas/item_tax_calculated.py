def r2(v):
    # half-up to 2 decimals, as Coupa rounds each line's net and tax (to the currency's decimals; 2 assumed)
    s = -1 if v < 0 else 1
    return s * int(abs(v) * 100 + 0.5 + 1e-7) / 100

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
if is_set(field.item_tax):
    value = field.item_tax
elif is_set(field.item_total_base_calculated) and is_set(field.item_rate_calculated):
    value = field.item_total_base_calculated * (field.item_rate_calculated / 100)
else:
    value = 0


if field.document_type == 'credit_note':
    value = credit(value)

r2(value)