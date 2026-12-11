if field.line_items_present == "true":
    # with line items, Coupa gets each line's own tax code (the header code is not exported for them)
    "true" if all(field.item_tax_code_match.all_values) else "false"
elif is_set(field.tax_code_match):
    "true"
else:
    "false"