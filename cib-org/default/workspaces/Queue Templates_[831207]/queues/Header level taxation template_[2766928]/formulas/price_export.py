# The price of a document without line items: its net. A credit note's: a full credit of its original line has the
# original's price, a price credit the credited net per original unit with the credit's sign, an unlinked one its net
# unsigned (the quantity carries the sign).
net = field.amount_total_base_calculated
if is_empty(net):
    price = None
elif field.credit_type == 'quantity':
    price = abs(float(field.original_line_price_match))
elif field.credit_type == 'price':
    price = net / abs(float(default_to(field.original_line_quantity_match, 1)))
elif field.credit_type == 'other':
    price = abs(net)
else:
    price = net
round(price, 6) if not is_empty(price) else None