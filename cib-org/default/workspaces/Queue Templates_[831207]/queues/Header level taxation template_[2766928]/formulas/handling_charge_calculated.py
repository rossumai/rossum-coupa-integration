def r2(v):
    # half-up to 2 decimals, as Coupa rounds amounts (to the currency's decimals; 2 assumed)
    s = -1 if v < 0 else 1
    return s * int(abs(v) * 100 + 0.5 + 1e-7) / 100

sign = field.credit_notes_amounts
if field.document_type == 'credit_note':
    if sign == 'negative':  
        -abs(r2(sum(default_to(field.handling_charge.all_values,0))))
    else:
        abs(r2(sum(default_to(field.handling_charge.all_values,0))))
else:
    r2(sum(default_to(field.handling_charge.all_values,0)))