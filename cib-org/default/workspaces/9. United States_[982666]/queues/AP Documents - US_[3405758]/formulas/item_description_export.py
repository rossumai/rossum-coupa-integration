# Coupa's invoice line description holds at most 1550 characters (characters, not bytes); a longer one fails the
# export: cut it and mark the cut instead. A credit-note line linked to an original line takes the original's
# description (Coupa links a credit line by description, PO line and unit of measure).
MAX_LENGTH = 1550
MARKER = " [truncated]"
description = field.item_description
if field.document_type == 'credit_note' and not is_empty(field.item_original_line_description_match):
    description = field.item_original_line_description_match
if is_set(description) and len(str(description)) > MAX_LENGTH:
    str(description)[:MAX_LENGTH - len(MARKER)].rstrip() + MARKER
else:
    description