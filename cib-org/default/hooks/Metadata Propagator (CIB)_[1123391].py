"""
Fills the technical fields sent to Coupa with every document: the Rossum
annotation link (opens the document in Rossum from Coupa) and the original
file name.
"""

from txscript import TxScript, default_to, substitute

def rossum_hook_request_handler(payload: dict) -> dict:
    t = TxScript.from_payload(payload)

    annotation_path = "/document/"
    
    # Updates Coupa Technical fields:
    # Rossum annotation link: URL that opens the annotation from Coupa
    # Original_file_name: uploaded file name
    
    t.field.rossum_annotation_link = payload.get("base_url") + annotation_path + str(t.annotation.id)
    t.field.original_file_name = payload.get("document").get("original_file_name")

    return t.hook_response()