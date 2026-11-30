# Coupa's invoice line description holds at most 1550 characters (characters, not bytes); a longer one fails the
# export. Cut it and mark the cut instead (CD-628429).
MAX_LENGTH = 1550
MARKER = " [truncated]"
description = field.item_description
if is_set(description) and len(str(description)) > MAX_LENGTH:
    str(description)[:MAX_LENGTH - len(MARKER)].rstrip() + MARKER
else:
    description