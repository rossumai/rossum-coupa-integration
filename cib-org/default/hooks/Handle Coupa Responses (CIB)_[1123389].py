"""Reads the Coupa responses stored by the export pipeline and shows what went wrong.

The export pipeline hooks store, for each Coupa call, the HTTP status code in a hidden field and the response body as
a document relation. This hook runs after them on ``annotation_content.export`` and turns every failed call into one
readable message:

- the invoice could not be created (draft creation failed): error, the export fails;
- the invoice was created, but a later step failed (image scan, Rossum link, email or XML attachment, submission for
  approval): warning, the export succeeds.

All findings are combined into a single message, so the full picture is visible wherever only one message is shown.
The hook never raises: an exception here would turn an invoice that already exists into a failed export.
"""

import html
import json
import re

import requests
from rossum_python import RossumPython

REQUEST_TIMEOUT_S = 8
MAX_TEXT_LENGTH = 300  # per Coupa message
MAX_MESSAGES_PER_STEP = 10

# Coupa answers a successful submission with HTTP 400 and "Status The invoice is '<status>' and can not be approved."
# unless the invoice ends approved. These statuses mean the submission worked and the invoice moved on.
SUBMITTED_STATUSES = {
    "approved",
    "pending approval",
    "pending receipt",
    "on hold",
    "processing",
    "awaiting enrichment",
}
NOT_APPROVED_PATTERN = re.compile(r"^(?:Status\s+)?The invoice is '([^']+)' and can not be approved\.?$", re.IGNORECASE)

STATUS_REASONS = {
    400: "the request was rejected",
    401: "authentication failed, check the Coupa API client credentials",
    403: "access denied, the Coupa API client is missing a permission or API scope",
    404: "the record was not found",
    408: "the request timed out",
    409: "the record was changed at the same time, try again",
    413: "the file is too large",
    422: "the invoice did not pass validation",
    429: "too many requests, try again later",
}


def rossum_hook_request_handler(payload):
    x = RossumPython.from_payload(payload)
    findings = []
    try:
        findings = collect_findings(x, payload)
    except Exception as exc:  # noqa: BLE001 - this hook must never fail the export by itself
        print(f"Handle Coupa Responses: unexpected error {exc!r}")
        draft_failed = (parse_status(field_value(x, "api1_status_code")) or 0) >= 400
        if draft_failed:
            findings = [("error", "<b>Coupa draft creation</b>: the invoice could not be created.")]
        else:
            findings = [("warning", "<b>Coupa responses</b>: the responses could not be checked, check the invoice.")]
    show_findings(x, findings)
    return x.hook_response()


def collect_findings(x, payload):
    """Returns a list of (severity, html_text) for every failed Coupa call of this export."""
    fetch = RelationFetcher(payload)
    findings = []

    api1 = field_value(x, "api1_status_code")
    findings += check_step("Coupa draft creation", api1, lambda: fetch("draft_creation_response"), "error")
    if not is_success(api1):
        # Nothing else ran: the following steps need the created invoice.
        return findings

    findings += check_step(
        "Coupa image scan", field_value(x, "api2_status_code"), lambda: fetch("image_scan_response"), "warning"
    )
    api3 = field_value(x, "api3_status_code")
    findings += check_step("Coupa backlink", api3, lambda: fetch("rossum_url_response"), "warning")
    findings += check_step(
        "Coupa email attachment",
        field_value(x, "attachments_status_code"),
        lambda: fetch("email_attachment_response"),
        "warning",
    )
    findings += check_body_only("Coupa XML attachment", lambda: fetch("xml_attachment_response"), "warning")

    if is_success(api3) and field_value(x, "sf_submit_for_approval") == "Yes":
        findings += check_submission(field_value(x, "api4_status_code"), lambda: fetch("submission_response"))
    return findings


def check_step(step, status_code, fetch_body, severity):
    """Findings for one Coupa call with a stored status code; nothing when it succeeded or did not run."""
    code = parse_status(status_code)
    if code is None or code < 400:
        return []
    body = fetch_body()
    return [(severity, format_finding(step, code, extract_messages(body), body))]


def check_body_only(step, fetch_body, severity):
    """Findings for a Coupa call whose status code is not stored: the body alone tells whether it failed.

    A successful call returns the created object (with an "id"); anything else is a failure.
    """
    body = fetch_body()
    if body is None:
        return []
    messages = extract_messages(body)
    data = parse_json(body)
    if not messages and isinstance(data, dict) and "id" in data:
        return []
    return [(severity, format_finding(step, None, messages, body))]


def check_submission(status_code, fetch_body):
    """Findings for the submission for approval.

    A "can not be approved" answer is not a failure when the invoice moved on (e.g. it is waiting for approval); it is
    reported only when the invoice stayed where it was (e.g. Draft, AP hold, Booking hold, Disputed).
    """
    code = parse_status(status_code)
    if code is None or code < 400:
        return []
    body = fetch_body()
    all_messages = extract_messages(body)
    messages = [(key, text) for key, text in all_messages if not is_submitted_status_message(text)]
    if all_messages and not messages:
        return []
    return [("warning", format_finding("Coupa submission", code, messages, body))]


def is_submitted_status_message(text):
    match = NOT_APPROVED_PATTERN.match(text)
    return bool(match) and normalize_status(match.group(1)) in SUBMITTED_STATUSES


# --- reading Coupa responses -------------------------------------------------------------------------------------


def extract_messages(body):
    """Returns the messages of a Coupa response as a list of (key, text), in order and without duplicates.

    Handles every response shape the Coupa API produces:
    - ``{"errors": {"invoice-header": ["…"], "invoice-header.invoice-lines": ["…"], "warnings": null}}``
    - ``{"errors": {"request": ["…"]}}`` and ``{"errors": {"request": [{"invoice-header": ["…"]}]}}``
    - ``{"error": "invalid_token", "error_description": "…"}`` (OAuth)
    - ``{"error": {"invoice": ["…"]}, "error_details": […]}`` (detailed errors)
    - ``{"errors": ["…"]}`` and ``{"error": "…", "message": "…"}``
    - plain text or HTML (unhandled errors, gateways) and empty bodies (401/403): no messages here, see
      ``format_finding`` for the fallback.
    A successful response (e.g. ``{"id": 123}``) has no messages.
    """
    data = parse_json(body)
    if not isinstance(data, dict):
        return []
    found = []
    if "errors" in data:
        found += collect_messages(data["errors"])
    if "error" in data:
        error = data["error"]
        description = data.get("error_description") or data.get("message")
        if isinstance(error, str) and description:
            found.append((None, f"{description} ({error})"))
        else:
            found += collect_messages(error)
            if description:
                found += collect_messages(description)
    unique = []
    for item in found:
        if item not in unique:
            unique.append(item)
    return unique


def collect_messages(node, key=None):
    """Flattens any nesting of dicts, lists and strings into (key, text).

    The key is the innermost dict key above a message (e.g. "invoice-header"); the generic "request" wrapper and the
    "warnings" key keep the key from above. Empty values (``null``, ``[]``, ``""``) are skipped.
    """
    result = []
    if isinstance(node, dict):
        for child_key, child in node.items():
            inner_key = key if child_key in ("request", "warnings") else str(child_key)
            result += collect_messages(child, inner_key)
    elif isinstance(node, (list, tuple)):
        for child in node:
            result += collect_messages(child, key)
    elif node is not None and not isinstance(node, bool):
        text = " ".join(str(node).split())
        if text:
            result.append((key, text))
    return result


def format_finding(step, code, messages, body):
    """One line of the combined message: the step, then its Coupa messages or a fallback from the status code."""
    if messages:
        parts = [escape(shorten(text)) if not key else f"({escape(key)}) {escape(shorten(text))}"
                 for key, text in messages[:MAX_MESSAGES_PER_STEP]]
        if len(messages) > MAX_MESSAGES_PER_STEP:
            parts.append(f"and {len(messages) - MAX_MESSAGES_PER_STEP} more")
        return f"<b>{step}</b>: " + "; ".join(parts)
    reason = STATUS_REASONS.get(code) if code else None
    if reason is None and code and code >= 500:
        reason = "Coupa had a temporary problem"
    reason = reason or "unexpected response"
    detail = plain_text(body)
    suffix = f" (HTTP {code})" if code else ""
    line = f"<b>{step}</b>: {reason}{suffix}"
    if detail:
        line += f": {escape(detail)}"
    return line


def plain_text(body):
    """The first line of a non-JSON body, without HTML tags and shortened; "" for JSON or empty bodies."""
    if not body or parse_json(body) is not None:
        return ""
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", str(body))
    text = re.sub(r"(?s)<[^>]+>", "\n", text)
    lines = [" ".join(line.split()) for line in html.unescape(text).splitlines()]
    return shorten(next((line for line in lines if line), ""))


def parse_json(body):
    if body is None:
        return None
    if isinstance(body, (dict, list)):
        return body
    try:
        return json.loads(body)
    except (TypeError, ValueError):
        return None


def parse_status(status_code):
    """The status code as int; None when empty or not a number (the call did not run or was not recorded)."""
    try:
        return int(str(status_code).strip())
    except (TypeError, ValueError):
        return None


def is_success(status_code):
    code = parse_status(status_code)
    return code is not None and 200 <= code < 300


def normalize_status(status):
    return " ".join(status.replace("_", " ").lower().split())


# --- Rossum side -------------------------------------------------------------------------------------------------


def field_value(x, schema_id):
    """The field value as a stripped string; "" when the field is missing or empty."""
    try:
        value = getattr(x.field, schema_id)
    except Exception:  # noqa: BLE001 - a missing field is the same as an empty one
        return ""
    return "" if value is None else str(value).strip()


class RelationFetcher:
    """Reads the Coupa response stored as a document relation; None when it is missing or cannot be read."""

    def __init__(self, payload):
        annotation = payload["annotation"]
        self.base_url = annotation["url"].rsplit("/annotations/", 1)[0]
        self.annotation_id = annotation["id"]
        self.headers = {"Authorization": f"Bearer {payload.get('rossum_authorization_token')}"}

    def __call__(self, key):
        try:
            return self._fetch(key)
        except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
            print(f"Coupa response '{key}' could not be read: {exc!r}")
            return None

    def _fetch(self, key):
        relations = self._get(
            f"{self.base_url}/document_relations",
            params={"annotation": self.annotation_id, "key": key, "page_size": 1},
        ).json()
        results = relations.get("results") or []
        if not results or not results[0].get("documents"):
            return None
        content_url = self._get(results[0]["documents"][0]).json().get("content")
        if not content_url:
            return None
        return self._get(content_url).text

    def _get(self, url, params=None):
        response = requests.get(url, params=params, headers=self.headers, timeout=REQUEST_TIMEOUT_S)
        response.raise_for_status()
        return response


def show_findings(x, findings):
    """Shows all findings as one message: an error if any finding is an error, otherwise a warning."""
    if not findings:
        return
    lines = []
    for _, text in findings:
        if text not in lines:
            lines.append(text)
    for line in lines:
        print(line)
    message = "<br>".join(lines)
    if any(severity == "error" for severity, _ in findings):
        x.show_error(message)
    else:
        x.show_warning(message)


def shorten(text):
    return text if len(text) <= MAX_TEXT_LENGTH else text[: MAX_TEXT_LENGTH - 1] + "…"


def escape(text):
    """Escapes <, > and & so Coupa texts can't break the message markup; quotes stay readable."""
    return html.escape(text, quote=False)