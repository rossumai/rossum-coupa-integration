# The credit note's PO number, for the original invoice match: the header PO, else the first line's PO. "-" (a
# number no invoice has) unless the document is a credit note, so the match finds nothing on invoices.
po = ''
if field.document_type == 'credit_note':
    po = default_to(field.order_id_calculated, '')
    if is_empty(po):
        po = next((p for p in field.item_order_id_calculated.all_values if not is_empty(p)), '')
po if not is_empty(po) else '-'