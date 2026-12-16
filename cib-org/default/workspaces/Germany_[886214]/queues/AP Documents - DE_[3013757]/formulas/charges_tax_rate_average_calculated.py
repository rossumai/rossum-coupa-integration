# The rate of the one aggregated charge sent to Coupa: amount-weighted (tax / net), never signed;
# without charge amounts, the plain average of the rates
net = sum(default_to(field.charge_amount.all_values, 0))
tax = sum(default_to(field.charge_tax_calculated.all_values, 0))
rates = field.charge_tax_rate_calculated.all_values
if net != 0:
    round(abs(tax / net * 100), 6)
elif len(rates) > 0:
    round(abs(sum(default_to(rates, 0)) / len(rates)), 6)
else:
    0