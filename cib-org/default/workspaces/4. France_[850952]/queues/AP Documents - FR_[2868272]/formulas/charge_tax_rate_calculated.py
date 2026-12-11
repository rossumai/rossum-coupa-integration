tax_rate = 0

if is_set(field.charge_tax_rate):
    tax_rate = field.charge_tax_rate
elif is_set(field.charge_tax) and is_set(field.charge_amount) and field.charge_amount != 0:
    tax_rate = (field.charge_tax / field.charge_amount) * 100
elif is_set(field.tax_rate_calculated):
    tax_rate = field.tax_rate_calculated

# the charge amount is net, and a rate is never signed, also on credit notes
abs(tax_rate)