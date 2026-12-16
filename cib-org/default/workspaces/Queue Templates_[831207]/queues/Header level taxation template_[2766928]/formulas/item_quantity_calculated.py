# The captured quantity without its sign (a negative line gets the sign on the exported quantity; 0 stays 0), else
# line total / unit price, else 1
if is_set(field.item_quantity):
    abs(field.item_quantity)
elif is_set(field.item_amount_base) and is_set(field.item_total_base) and field.item_amount_base != 0:
    abs(round(field.item_total_base / field.item_amount_base, 6))
else:
    1