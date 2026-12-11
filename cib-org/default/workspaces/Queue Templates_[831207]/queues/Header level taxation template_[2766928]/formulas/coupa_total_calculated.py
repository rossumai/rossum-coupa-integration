def r2(v):
    # half-up to 2 decimals, as Coupa rounds each line's net and tax (to the currency's decimals; 2 assumed)
    s = -1 if v < 0 else 1
    return s * int(abs(v) * 100 + 0.5 + 1e-7) / 100

def net_total(price, quantity, po_line_type):
    # a line's amount as Coupa computes it: the price of an amount line, else quantity x price; the price carries
    # the line's sign (a credit note's credit and debit lines)
    if is_empty(price):
        return 0
    v = r2(price if po_line_type == 'OrderAmountLine' else default_to(quantity, 1) * price)
    return v

if len(field.line_items) == 0:
    total_calc = r2(abs(default_to(field.quantity_export,1)) * abs(default_to(field.price_export, 0)))
else:
    total_calc = sum(net_total(p, q, t) for p, q, t in zip(field.item_price_export.all_values, field.item_quantity_export.all_values, field.item_po_line_type_match.all_values))

total_calc += default_to(field.charges_calculated, 0)


sign = field.credit_notes_amounts

if field.document_type == 'credit_note':
    if sign == 'negative':
        -abs(round(abs(total_calc) + abs(default_to(field.amount_total_tax_calculated,0)),2))
    else:
        abs(round(total_calc + default_to(field.amount_total_tax_calculated,0),2))
else:
    round(total_calc + default_to(field.amount_total_tax_calculated,0),2)