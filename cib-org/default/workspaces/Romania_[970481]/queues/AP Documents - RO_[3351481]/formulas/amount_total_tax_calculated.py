def r2(v):
    # half-up to 2 decimals, as Coupa rounds amounts (to the currency's decimals; 2 assumed)
    s = -1 if v < 0 else 1
    return s * int(abs(v) * 100 + 0.5 + 1e-7) / 100

tax_amount = None
sign = field.credit_notes_amounts

if is_set(field.amount_total_tax): 
    tax_amount = field.amount_total_tax
elif is_set(field.amount_total) and is_set(field.amount_total_base):
    tax_amount = field.amount_total - field.amount_total_base
elif is_set(field.amount_total) and is_set(field.tax_rate_calculated):
    tax_amount = field.amount_total - (field.amount_total / (1 + (field.tax_rate_calculated / 100)))
elif is_set(field.amount_total_base) and is_set(field.tax_rate_calculated):
    tax_amount = field.amount_total_base * (field.tax_rate_calculated / 100)
elif is_set(field.amount_total):
    tax_amount = 0
    
if tax_amount is not None:
    if field.document_type == 'credit_note':
        if sign == 'negative':
            -abs(r2(tax_amount))
        else:
            abs(r2(tax_amount))
    else:
        r2(tax_amount)