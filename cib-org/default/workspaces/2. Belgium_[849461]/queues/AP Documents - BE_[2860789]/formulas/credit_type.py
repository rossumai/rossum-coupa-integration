# A credit note without line items is exported as one line: "quantity" when it credits its original line in full
# (the original's quantity and price), "price" for part of a linked quantity line, "other" without an original line.
# Empty on invoices and when the original line is an amount line (Coupa sets theirs).
credit_type = ''
if field.document_type == 'credit_note' and field.line_type != 'InvoiceAmountLine':
    if is_empty(field.original_line_match):
        credit_type = 'other'
    else:
        full = abs(float(default_to(field.original_line_quantity_match, 0)) * float(default_to(field.original_line_price_match, 0)))
        credit_type = 'quantity' if abs(abs(default_to(field.amount_total_base_calculated, 0)) - full) <= 0.01 else 'price'
credit_type