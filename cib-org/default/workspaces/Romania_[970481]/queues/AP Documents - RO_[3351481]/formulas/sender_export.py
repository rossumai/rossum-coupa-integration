def get_nonempty(list_of_strings):
    for s in list_of_strings:
        if s:
            return s


def coupa_id(value):
    # Coupa's supplier id as the integer it is: a match can come as a number (169.0), which would export as
    # "169.0". An empty value (no supplier matched yet) stays empty.
    return value if is_empty(value) else int(float(value))


if field.backing_document == "contract" and not is_empty(field.contract_supplier_match):
    coupa_id(field.contract_supplier_match)
elif any(field.item_po_line_supplier_match.all_values):
    coupa_id(get_nonempty(field.item_po_line_supplier_match.all_values))
elif not is_empty(field.po_line_supplier_match):
    coupa_id(field.po_line_supplier_match)
else:
    coupa_id(field.sender_match)