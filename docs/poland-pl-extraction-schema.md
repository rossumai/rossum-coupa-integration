---
title: "AP Base Poland (PL) Extraction Schema"
---

This is the schema of the **AP Documents - PL** queue. It processes Polish AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue.

**E-invoice format mapped into this schema:** KSeF FA (3) — the Polish National e-Invoice System schema, identified by a `Faktura` root element. See [Poland — KSeF FA (3)](poland-ksef-fa-3.md).

Poland is the most heavily customised of the country schemas, because the national system introduces mechanics no other supported market has.

## Country-specific fields

Poland carries invoice-level charge and payment fields that the KSeF format states at header level rather than as charge lines.

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Invoice Misc Charge** | "id": "invoice_misc_charge", "type": "number", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | Miscellaneous charge stated at invoice level rather than as a charge line. | Not exported |
| **Invoice Shipping Charge** | "id": "invoice_shipping_charge", "type": "number", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | Shipping charge stated at invoice level rather than as a charge line. | Not exported |
| **Payment Order Number** | "id": "payment_order_number", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Payment order number carried by the national format. | *payment-order-number* (when set) |
| **Split Payment Mechanism** | "id": "split_payment_mechanism", "type": "enum", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Indicates that the Polish split payment (*mechanizm podzielonej płatności*) applies to the invoice. Affects how the payment must be settled. | *split-payment-mechanism* |

## KSeF section

The Polish schema has a dedicated **KSeF** section holding the national identifiers and verification data.

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **KSeF ID** | "id": "transaction_id", "type": "string", "hidden": false, "source": "formula", "required": false, "edit": "disabled" | The KSeF reference number. Derived by a formula from the uploaded file name, which the Polish platform names after the KSeF number in the form `NIP-YYYYMMDD-technical-checksum`. Read-only. | *transaction-uuid* (when set) |
| **KSeF Date** | "id": "transaction_date", "type": "date", "hidden": false, "source": "formula", "required": false, "edit": "disabled" | The date embedded in the KSeF reference number, parsed out of `transaction_id` and returned as an ISO date. Read-only. | *transaction-notification-date* (when set) |
| **KSeF Offline Invoice** | "id": "ksef_offline_invoice", "type": "enum", "hidden": false, "source": "formula", "required": false, "edit": "disabled" | Whether the document is an offline KSeF invoice. Evaluated from the decoded QR codes: true when a KSeF offline verification URL (`https://qr.ksef.mf.gov.pl/invoice/...`) is present but no full KSeF reference number is. Read-only. | Not exported |
| **Barcode/QR Code** | "id": "barcode_qrcode_item", "type": "string", "hidden": false, "source": "data", "required": false, "edit": "disabled", "score_threshold": 0.0 | One decoded barcode or QR code found on the document. Populated by the *Get Barcodes - KSeF PL* extension on document initialisation. Read-only. | Not exported |

### How the KSeF identifiers are derived

The Polish platform names the file it delivers after the KSeF reference number, in the form `NIP-YYYYMMDD-technical-checksum` (ten digits, an eight-digit date, twelve alphanumeric characters and a two-character checksum). The **KSeF ID** field extracts that pattern from the original file name, and **KSeF Date** parses the date block out of the extracted number. Both are read-only formula fields, so neither can drift from the delivered file.

### Offline invoices

An invoice issued while the issuer was offline does not yet carry a KSeF number. When the document is initialised, the *Get Barcodes - KSeF PL* extension decodes its barcodes and QR codes, and the **KSeF Offline Invoice** field evaluates them: it is true when a KSeF offline verification URL is present but no full KSeF reference number is.

The **KSeF Offline Invoice (PL)** rule then raises a blocking validation error while that field is true:

> This is an offline KSeF invoice. It cannot be confirmed until the KSeF ID is assigned and the document is updated.

The document therefore cannot be confirmed — and so the invoice cannot be handed over to Invoicing — until the issuer has registered it and an updated document carrying the KSeF number has been delivered.

> **Warning:** Because the KSeF ID is derived from the file name, replacing the document with an updated file is what clears the block. Editing fields by hand will not.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft.

For Poland the submission is additionally gated by the KSeF rules described above: a document flagged as an offline KSeF invoice cannot be confirmed at all, so it never reaches the export pipeline until the KSeF ID has been assigned.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
