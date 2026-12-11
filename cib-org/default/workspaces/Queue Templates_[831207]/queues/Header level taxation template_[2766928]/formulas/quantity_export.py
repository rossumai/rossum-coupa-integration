# A document without line items is one line of quantity 1. A credit note's: a full credit of its original line has
# the original's quantity with the credit's sign, a price credit the original's quantity, an unlinked one 1 with the
# credit's sign.
sign = -1 if default_to(field.amount_total_base_calculated, 0) < 0 else 1
quantity = abs(float(default_to(field.original_line_quantity_match, 1)))
if field.credit_type == 'quantity':
    sign * quantity
elif field.credit_type == 'price':
    quantity
elif field.credit_type == 'other':
    sign
else:
    1