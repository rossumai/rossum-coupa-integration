def r2(v):
    # half-up to 2 decimals, as Coupa rounds amounts (to the currency's decimals; 2 assumed)
    s = -1 if v < 0 else 1
    return s * int(abs(v) * 100 + 0.5 + 1e-7) / 100

r2(sum(field.charge_tax_calculated.all_values))