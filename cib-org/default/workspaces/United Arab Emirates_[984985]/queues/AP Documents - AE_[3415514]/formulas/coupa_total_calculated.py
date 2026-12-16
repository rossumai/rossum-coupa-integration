def r2(v):
    # half-up to 2 decimals, as Coupa rounds each line's net and tax (to the currency's decimals; 2 assumed)
    s = -1 if v < 0 else 1
    return s * int(abs(v) * 100 + 0.5 + 1e-7) / 100

def net_total(price, quantity):
    # a line's amount as Coupa computes it: quantity x price; the price carries the line's sign (a credit note's
    # credit and debit lines)
    if is_empty(price):
        return 0
    v = r2(default_to(quantity, 1) * price)
    return v

if field.line_items_present == 'false':
    total_amount = r2(default_to(field.quantity_export,1) * default_to(field.price_export, 0))
    taxes = r2(default_to(field.amount_total_tax_calculated,0))
else:
    total_amount = sum(net_total(p, q) for p, q in zip(field.item_price_export.all_values, field.item_quantity_export.all_values))
    taxes = sum(default_to(field.item_tax_calculated.all_values,0))

taxes += r2(default_to(field.charges_total_tax_calculated, 0))
charges = r2(default_to(field.charges_net_amount_total_calculated, 0)) 

# every part carries its sign already (on a credit note the setting's, a debit line the other one)
round(total_amount + charges + taxes, 2)