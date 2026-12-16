---
title: "AP Base France (FR) Extraction Schema"
---

This is the schema of the **AP Documents - FR** queue. It processes French AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue.

**E-invoice formats mapped into this schema:**

- UBL 2.1 / Peppol BIS 3.0, identified by a French buyer electronic address scheme (`0009`, `0002`, `0225`, `9957`), a buyer VAT number starting with `FR` or a buyer postal country of `FR`.
- UN/CEFACT Cross Industry Invoice — Factur-X, identified by the same signals (buyer electronic address scheme, buyer VAT number, buyer postal country).

See [France — Peppol BIS 3.0 and CII](france-peppol-bis-3-0-and-cii.md).

## Country-specific fields

The French schema keeps the electronic addresses and party identifiers of both trading parties. Peppol uses the electronic address to route the invoice, and French compliance requires the identifiers to be retained with the document.

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Supplier Electronic Address** | "id": "sender_electronic_address", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Supplier electronic address — the Peppol participant identifier the invoice was sent from. | *supplier-electronic-address* (when set) |
| **Supplier Party Identifier** | "id": "sender_party_identifier", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Supplier party identifier as carried in the e-invoice. | *supplier-party-identifier* (when set) |
| **Customer Electronic Address** | "id": "recipient_electronic_address", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Buyer electronic address — the Peppol participant identifier used to route the invoice to the buyer. Retained for compliance and reconciliation. | *buyer-electronic-address* (when set) |
| **Customer Party Identifier** | "id": "recipient_party_identifier", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Buyer party identifier as carried in the e-invoice. | *buyer-party-identifier* (when set) |

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
