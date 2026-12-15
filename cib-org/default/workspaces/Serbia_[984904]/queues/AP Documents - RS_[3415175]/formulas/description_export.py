# Coupa's invoice line description holds at most 1550 characters (characters, not bytes); a longer one fails the
# export: cut it and mark the cut instead. A credit note linked to an original line takes the original's description
# (Coupa links a credit line by description, PO line and unit of measure).
MAX_LENGTH = 1550
MARKER = " [truncated]"
description = None
if field.document_type == 'credit_note' and not is_empty(field.original_line_description_match):
    description = field.original_line_description_match
elif not is_empty(field.po_line_description_match):
    description = field.po_line_description_match
elif not is_empty(field.header_description):
    description = field.header_description
if description is not None and len(str(description)) > MAX_LENGTH:
    str(description)[:MAX_LENGTH - len(MARKER)].rstrip() + MARKER
else:
    description