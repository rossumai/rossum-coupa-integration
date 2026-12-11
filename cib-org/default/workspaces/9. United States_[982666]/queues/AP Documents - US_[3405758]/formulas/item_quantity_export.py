# Quantity lines only. On a credit note the line's sign goes on the quantity for a quantity credit and an unlinked
# ("other") line, so the price stays the original's; a price credit keeps the quantity positive.
quantity = round(field.item_quantity_calculated, 6) if not is_empty(field.item_quantity_calculated) else ""
if field.item_line_type != 'InvoiceQuantityLine':
    ""
elif quantity != "" and field.item_credit_type in ('quantity', 'other'):
    -abs(quantity) if default_to(field.item_total_base_calculated, 0) < 0 else abs(quantity)
else:
    quantity