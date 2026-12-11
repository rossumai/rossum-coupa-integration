# How a credit-note line credits its original line, sent as Coupa's adjustment-type: "quantity" (fewer units at the
# original price), "price" (the original units at a lower price), "other" (a line without an original line, or a line
# charged back against the credit). Empty on invoices and on amount lines (Coupa sets theirs).
credit_type = ''
if field.document_type == 'credit_note' and field.item_po_line_type_match != 'OrderAmountLine':
    credit = -1 if field.credit_notes_amounts == 'negative' else 1
    total = default_to(field.item_total_base_calculated, 0)
    debit = total != 0 and (total < 0) != (credit < 0)
    if debit or is_empty(field.item_original_line_match):
        credit_type = 'other'
    elif abs(abs(default_to(field.item_amount_base_calculated, 0)) - abs(float(default_to(field.item_original_line_price_match, 0)))) <= 0.01:
        credit_type = 'quantity'
    else:
        credit_type = 'price'
credit_type