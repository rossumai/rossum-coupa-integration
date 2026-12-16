# The unit price Coupa gets (the line total of an amount line). On an invoice it is unsigned (the quantity carries the
# sign). On a credit note: a quantity credit gets the original line's price, an unlinked ("other") line its own, both
# unsigned (the quantity carries the sign); a price credit keeps the line's sign on the price.
if field.item_line_type == 'InvoiceAmountLine':
    price = field.item_total_base_calculated
elif field.item_credit_type == 'quantity':
    price = abs(float(field.item_original_line_price_match))
elif field.item_credit_type == 'other':
    price = abs(field.item_amount_base_calculated) if not is_empty(field.item_amount_base_calculated) else None
elif field.document_type != 'credit_note':
    price = abs(field.item_amount_base_calculated) if not is_empty(field.item_amount_base_calculated) else None
else:
    price = field.item_amount_base_calculated
round(price, 6) if not is_empty(price) else None