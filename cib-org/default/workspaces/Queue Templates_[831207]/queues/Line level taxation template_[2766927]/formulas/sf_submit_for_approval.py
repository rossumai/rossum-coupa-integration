# "Yes": the last export step submits the document for approval in Coupa; "No": it stays a draft. An invoice is
# submitted when PO- or contract-backed and fully tax coded. A credit note likewise, and only when its original
# invoice is matched and, if the original is PO-backed, every line has its original line (the credit note's one line
# when it has no line items): Coupa releases the goods receipt only for linked lines.
credit_note_linked = True
if field.document_type == 'credit_note':
    lines_linked = (all(not is_empty(o) for o in field.item_original_line_match.all_values)
                    if field.line_items_present == 'true' else not is_empty(field.original_line_match))
    credit_note_linked = (not is_empty(field.original_invoice_match)
                          and (is_empty(field.original_invoice_po_numbers) or lines_linked))

if (
    field.enforce_draft == 'No'
    and credit_note_linked
    and (
        (field.po_backed == "true" or field.backing_document == "contract")
        and field.fully_tax_coded == "true")
):
    "Yes"
else:
    "No"