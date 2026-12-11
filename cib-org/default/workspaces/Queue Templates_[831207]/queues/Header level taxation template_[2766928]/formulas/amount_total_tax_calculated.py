def r2(v):
    # half-up to 2 decimals, as Coupa rounds amounts (to the currency's decimals; 2 assumed)
    s = -1 if v < 0 else 1
    return s * int(abs(v) * 100 + 0.5 + 1e-7) / 100

tax_amount = None
sign = field.credit_notes_amounts

tax_amount = sum(default_to(field.amount_total_tax.all_values,0))
    
if tax_amount is not None:
    if field.document_type == 'credit_note':
        if sign == 'negative':
            -abs(r2(tax_amount))
        else:
            abs(r2(tax_amount))
    else:
        r2(tax_amount)