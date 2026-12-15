# Quantity lines only. The line's sign goes on the quantity: on an invoice a negative line (e.g. returned deposits)
# gets a negative quantity at its unsigned unit price; on a credit note a quantity credit and an unlinked ("other")
# line do, so the price stays the original's; a price credit keeps the quantity positive.
quantity = round(field.item_quantity_calculated, 6) if not is_empty(field.item_quantity_calculated) else ""
if field.item_line_type != 'InvoiceQuantityLine':
    ""
elif quantity != "" and (field.document_type != 'credit_note' or field.item_credit_type in ('quantity', 'other')):
    -abs(quantity) if default_to(field.item_total_base_calculated, 0) < 0 else abs(quantity)
else:
    quantity