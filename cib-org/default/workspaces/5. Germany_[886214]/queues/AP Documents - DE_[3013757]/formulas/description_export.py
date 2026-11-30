# Coupa's invoice line description holds at most 1550 characters (characters, not bytes); a longer one fails the
# export. Cut it and mark the cut instead (CD-628429).
MAX_LENGTH = 1550
MARKER = " [truncated]"
description = None
if not is_empty(field.po_line_description_match):
    description = field.po_line_description_match
elif not is_empty(field.header_description):
    description = field.header_description
if description is not None and len(str(description)) > MAX_LENGTH:
    str(description)[:MAX_LENGTH - len(MARKER)].rstrip() + MARKER
else:
    description