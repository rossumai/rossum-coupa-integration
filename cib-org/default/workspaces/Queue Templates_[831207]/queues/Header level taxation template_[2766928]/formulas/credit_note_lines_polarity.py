# The printed polarity of the lines, worked out once for the credit-note sign rule: every line positive,
# every line negative, or mixed. A line is negative if its total, unit price or quantity is.
signs = [default_to(t, 0) < 0 or default_to(p, 0) < 0 or default_to(q, 0) < 0
         for t, p, q in zip(field.item_total_base.all_values, field.item_amount_base.all_values, field.item_quantity.all_values)]
if not signs:
    ''
elif all(signs):
    'negative'
elif not any(signs):
    'positive'
else:
    'mixed'