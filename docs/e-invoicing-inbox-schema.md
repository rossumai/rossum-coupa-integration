---
title: "AP Base E-invoicing Inbox Schema"
---

This is the schema of the **E-invoicing Inbox** queue — the single queue that receives every structured e-invoice before it is routed to a country queue. See [AP Base E-invoicing](e-invoicing.md) for the flow this schema serves.

The Inbox is a triage schema, not a processing schema. It contains only the fields the format mappings populate, plus the housekeeping fields the routing and status synchronisation need. It deliberately does **not** contain:

- matching fields against the master data,
- calculated and export fields used by the export pipeline,
- validation tags, submission control or export pipeline status fields.

All of that lives in the country schemas, which is why routing re-imports the document rather than simply moving it. A document therefore only ever needs review in the Inbox if a mapping did not produce a usable value.

> **Note:** Key (source of the fields in the schema)
>
> Captured fields - fields populated from the e-invoice XML by the format mapping. They are captured fields so that a reviewer can still correct them against the rendered document, but their AI prediction will never block automation as they are not predicted.
>
> Data fields - fields filled by the mapping or from the upload, not captured from the document.
>
> Manual fields - fields for the reviewer to fill in.
>
> Formula fields - fields calculated from other fields in the schema.

> **Warning:** The Inbox fields are filled by the mapping, not predicted by the extraction engine, and the schema carries no export mapping. Do not add business logic here — add it to the country schema. Changes to the Inbox schema affect the routing contract for every country.

## General Information

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Document Type** | "id": "document_type", "type": "enum", "source": "captured", "required": false | Invoice or credit note. Populated from the format-specific document kind and translated through the mapping code list (for KSeF, `KOR`, `KOR_ROZ` and `KOR_ZAL` become a credit note and `VAT`, `ROZ`, `UPR`, `ZAL` become invoices). A UBL document with a `CreditNote` root is always a credit note; on a UBL `Invoice` root and in CII the type codes `81`, `83`, `381`, `396` and `532` mark a credit note. A CFDI is a credit note when it is an expense receipt (`E`) or relates to earlier CFDIs with relation `01` or `03`. |  |
| **Invoice Number** | "id": "document_id", "type": "string", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Invoice number as issued. |  |
| **Invoice Date** | "id": "date_issue", "type": "date", "source": "captured", "required": false, "edit": "disabled" | Invoice issue date. |  |
| **Description** | "id": "header_description", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Free-text header description carried from the e-invoice. |  |
| **Supplier Part Number** | "id": "code", "type": "string", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Supplier part number at header level. No current configuration fills it. |  |
| **Type of Receipt** | "id": "type_of_receipt", "type": "string", "hidden": false, "source": "data", "required": false | The national document kind, kept verbatim for reference and for export. Populated by the mapping, not predicted, so it is a data field rather than a captured field. |  |
| **Delivery Date** | "id": "delivery_date", "type": "date", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Date of supply where the format distinguishes it from the issue date. |  |
| Delivery Number | "id": "delivery_number", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Despatch advice reference (BT-16), filled by the UBL and CII configurations. In the country queue it is handed over to Invoicing as delivery-number. |  |
| **Notes** | "id": "notes_manual", "type": "string", "source": "manual", "required": false, "score_threshold": 0.0 | Note for the reviewer, editable. The UBL and CII configurations fill it with a short summary from the e-invoice (depending on the configuration, for example the document type, PO number, notes and payment terms, the supplier contact and bank account). The KSeF, FatturaPA and CFDI configurations leave it empty. In the country queue the note is handed over to Invoicing as `supplier-note`. |  |
| **Requester Email (XML)** | "id": "requester_email_xml", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Requester e-mail address carried in the e-invoice, used downstream to resolve the requester. |  |
| Source Country | "id": "source_country", "type": "string", "hidden": false, "source": "captured", "required": true, "edit": "disabled", "score_threshold": 0.0 | The country the mapping identified for this document (PL, RO, RS, NO, DK, AE, FR, BE, DE, IT or MX). This is the field the routing rules test. Set as a literal by the matching configuration, not read from the document. Required. A file that no configuration matches never reaches this point: Document Intelligence fails its import in the E-invoicing Inbox. |  |
| **Coupa upload ID** | "id": "upload_id", "type": "string", "hidden": true, "source": "data", "required": false, "edit": "disabled", "score_threshold": 0.0 | Identifier of the e-invoice’s Enrichable Document in Invoicing, the record the file was uploaded from. Filled from the upload metadata when Invoicing uploads the file, and used as the key for status synchronisation. A document without this value did not arrive through an Invoicing upload. |  |

## CFDI (Mexico)

Populated only by the CFDI 4.0 configuration. The fields are hidden in the Inbox and carried into the Mexican queue, where they are visible. See [AP Base Mexico (MX) Extraction Schema](mexico-mx-extraction-schema.md).

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Series** | "id": "series", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | CFDI series (`Serie`). |  |
| **Folio Number** | "id": "folio_number", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | CFDI folio (`Folio`). |  |
| **Use of CFDI** | "id": "use_of_invoice", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | Receiver's declared use of the CFDI (`UsoCFDI`). |  |
| **Form of Payment** | "id": "form_of_payment", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | SAT form of payment code (`FormaPago`). |  |
| **Payment Method** | "id": "payment_method", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | SAT payment method (`MetodoPago`). |  |
| **Issuance Place** | "id": "issuance_place", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | Postal code of the place of issue (`LugarExpedicion`). |  |
| **Confirmation Code** | "id": "confirmation", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | SAT confirmation code (`Confirmacion`). |  |
| **Type of Relationship** | "id": "type_of_relationship", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | Relationship of this CFDI to the related CFDIs (`CfdiRelacionados/TipoRelacion`). |  |

## Payment Terms

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Due Date** | "id": "date_due", "type": "date", "source": "captured", "required": false, "edit": "disabled" | Payment due date. |  |
| **Payment Terms** | "id": "terms", "type": "string", "hidden": false, "source": "captured", "required": false | Payment terms as stated on the document. |  |
| **Payment Order Number** | "id": "payment_order_number", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Payment order number where the national format carries one. |  |
| **Payment Order Reference** | "id": "payment_order_reference", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Payment reference to be quoted on the payment. |  |
| **Split Payment Mechanism** | "id": "split_payment_mechanism", "type": "enum", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Indicates that a split payment (VAT) mechanism applies — the Polish *mechanizm podzielonej płatności* or the Italian *scissione dei pagamenti*. |  |
| **Cash Accounting Scheme Reference** | "id": "cash_accounting_scheme_reference", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Reference required where a cash accounting scheme applies. |  |

## Customer

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Customer Name** | "id": "recipient_name", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Buyer name. |  |
| **Customer Address** | "id": "recipient_address", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Buyer address, combined by the mapping into one value: street, postal code city\[, state\], country code (CFDI: the postal code of the fiscal domicile only). |  |
| **Customer Tax Number** | "id": "recipient_tax_id", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Buyer tax number, prefixed with the country code where the format supplies the two separately. |  |
| **Customer Electronic Address** | "id": "recipient_electronic_address", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Buyer electronic address (Peppol participant identifier). |  |
| **Customer Party Identifier** | "id": "recipient_party_identifier", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Buyer party identifier as carried in the e-invoice. |  |

## Supplier

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Supplier Name** | "id": "sender_name", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Supplier name. |  |
| **Supplier Address** | "id": "sender_address", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Supplier address, combined as the buyer address (CFDI: the postal code of the place of issue and MX), the form supplier matching searches in the country queue. |  |
| Invoice From Address (XML) | "id": "invoice_from_address_json", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | The supplier’s address as the JSON address object Invoicing reads, filled by every configuration except CFDI (KSeF: Polish suppliers only), only when it has a street, city, postal code and an ISO 3166-1 country code. In the country queue it is handed over to Invoicing as invoice-from-address. See *Address objects* in [AP Base E-invoicing Mapping Specifications](e-invoicing-mapping-specifications.md). |  |
| Ship From Address (XML) | "id": "ship_from_address_json", "type": "string", "hidden": true, "source": "captured", "required": false, "score_threshold": 0.0 | The supplier’s address as the JSON address object Invoicing reads, filled by the UBL configurations and CII France, only when it has a street, city, postal code and an ISO 3166-1 country code. In the country queue it is handed over to Invoicing as ship-from-address. |  |
| **Supplier Tax Number** | "id": "sender_tax_id", "type": "string", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Supplier tax number, prefixed with the country code where applicable. |  |
| **Supplier Electronic Address** | "id": "sender_electronic_address", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Supplier electronic address (Peppol participant identifier). |  |
| **Supplier Party Identifier** | "id": "sender_party_identifier", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Supplier party identifier as carried in the e-invoice. |  |

## Bank Details

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **IBAN** | "id": "iban", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Supplier bank account in IBAN form. |  |
| **BIC/SWIFT** | "id": "bic", "type": "string", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Supplier bank BIC/SWIFT code. |  |
| **Account Number** | "id": "account_num", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Supplier account number in domestic form. No current configuration fills it. |  |
| **Bank Code** | "id": "bank_num", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Supplier bank code in domestic form. No current configuration fills it. |  |

## Credit Note

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Original Invoice Number** | "id": "original_document_id", "type": "string", "source": "captured", "required": false, "edit": "disabled" | For a credit note, the number of the invoice being corrected. |  |
| **Original Invoice Date** | "id": "original_date_issue", "type": "date", "source": "captured", "required": false, "edit": "disabled" | For a credit note, the issue date of the invoice being corrected. |  |
| **Credit Reason** | "id": "credit_reason", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Reason for the correction, where the format carries one. |  |

## Taxes &amp; Amounts

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Total Amount** | "id": "amount_total", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Total payable including tax. |  |
| **Total Without Tax** | "id": "amount_total_base", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Total excluding tax. Where the format spreads the net total across several elements, the mapping aggregates them. |  |
| **Tax Amount** | "id": "amount_total_tax", "type": "number", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Total tax amount, aggregated the same way where required. |  |
| **Tax Rate** | "id": "tax_rate", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Header tax rate where the document carries a single rate. No current configuration fills it. |  |
| **Currency** | "id": "currency", "type": "enum", "source": "captured", "required": false | Document currency. The mapping lower-cases the ISO code from the e-invoice, which is the form of the schema's currency options. |  |
| **Exchange Rate** | "id": "exchange_rate", "type": "number", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Exchange rate stated on the document. |  |
| **Invoice Rounding Amount** | "id": "invoice_rounding_amount", "type": "number", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Rounding adjustment stated at invoice level. |  |
| **Invoice Misc Charge** | "id": "invoice_misc_charge", "type": "number", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Miscellaneous charge stated at invoice level. |  |
| **Invoice Shipping Charge** | "id": "invoice_shipping_charge", "type": "number", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Shipping charge stated at invoice level. |  |

## Charges

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Charge Type** | "id": "charge_type", "type": "enum", "hidden": true, "source": "data", "required": false, "edit": "disabled", "score_threshold": 0.0 | Type of the charge line. Derived, not extracted. |  |
| **Charge Amount** | "id": "charge_amount", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Charge amount. |  |
| **Charge Tax Amount** | "id": "charge_tax", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Tax on the charge. |  |
| **Charge Tax Amount (calculated)** | "id": "charge_tax_calculated", "type": "number", "hidden": true, "source": "formula", "required": false, "edit": "disabled", "score_threshold": 0.0 | Charge tax recalculated from the amount and rate when the document does not state it. |  |
| **Charge Tax Rate** | "id": "charge_tax_rate", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Tax rate applied to the charge. |  |
| **Charge Tax Rate (calculated)** | "id": "charge_tax_rate_calculated", "type": "number", "hidden": true, "source": "formula", "required": false, "edit": "disabled", "score_threshold": 0.0 | Charge tax rate recalculated from the amount and tax when the document does not state it. |  |

## Purchase Order

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **PO Number** | "id": "order_id", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Purchase order number. Where the format allows several, the first is taken. |  |
| **Requestor Email** | "id": "requestor_email", "type": "enum", "hidden": true, "source": "data", "required": false, "score_threshold": 0.0 | Requester resolved for the document. Derived, not extracted. |  |

## Contract

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Contract Number** | "id": "contract_number", "type": "string", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Contract number referenced by the document. |  |

## Service Period

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Service Period Start** | "id": "sp_date_start", "type": "date", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Service period start at header level: the start of the invoice period (UBL `InvoicePeriod`, CII `BillingSpecifiedPeriod`, KSeF `OkresFa`). In the country queue it is handed over to Invoicing as period-start-date. |  |
| **Service Period End** | "id": "sp_date_end", "type": "date", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Service period end at header level, from the same invoice period. In the country queue it is handed over to Invoicing as period-end-date. |  |

## Line Items

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Description** | "id": "item_description", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Line description. |  |
| **Quantity** | "id": "item_quantity", "type": "number", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Invoiced quantity. |  |
| **Unit Price Net** | "id": "item_amount_base", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Unit price excluding tax. |  |
| **Line Total Net** | "id": "item_total_base", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Line total excluding tax. |  |
| **Line Tax Rate** | "id": "item_rate", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Tax rate applied to the line. |  |
| **Line Tax Amount** | "id": "item_tax", "type": "number", "source": "captured", "required": false, "edit": "disabled" | Tax amount on the line. |  |
| **PO Number** | "id": "item_order_id", "type": "string", "source": "captured", "required": false, "edit": "disabled" | Purchase order number referenced by the line. |  |
| **PO Line Number** | "id": "item_po_line_number", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Purchase order line number referenced by the line, where the format carries one. |  |
| **Supplier Part Number** | "id": "item_code", "type": "string", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Supplier part number for the line. |  |
| **Tax Exempt** | "id": "item_tax_exempt", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Line-level tax exemption indicator or reason. |  |
| **Tax Reverse Charge** | "id": "item_tax_reverse_charge", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Line-level reverse charge indicator. |  |
| **Tax Description** | "id": "item_tax_description", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Line-level tax description or category as carried in the e-invoice. |  |
| **Tax Out of Scope** | "id": "item_tax_out_of_scope", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Line-level out-of-scope indicator. |  |
| **Service Period Item** | "id": "service_period_item", "type": "string", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Service period for the line as text. No current configuration fills it. The line dates are mapped into **Service Period Item Start** and **Service Period Item End**. |  |
| **Service Period Item Start** | "id": "service_period_item_start", "type": "date", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Service period start for the line. |  |
| **Service Period Item End** | "id": "service_period_item_end", "type": "date", "hidden": false, "source": "captured", "required": false, "edit": "disabled" | Service period end for the line. |  |

## Export Pipeline

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **OAuth Client ID** | "id": "oauth_client_id", "type": "string", "hidden": true, "source": "formula", "required": false, "edit": "disabled", "score_threshold": 0.0 | Coupa OAuth client id, a constant set per environment. Read by the *Coupa E-Invoicing Status Sync - Inbox* extension, so the client id lives in the queue rather than in the extension settings. The Inbox does not export. |  |

## Routing contract

Three fields in this schema are not invoice data and must be preserved by any customisation:

- **Source Country** (`source_country`) is set as a literal by whichever format configuration matched the file. The routing rules on this queue test it on the `annotation_confirmed` event and move the document to the matching country queue with re-import enabled. A document whose country is not covered by a rule stays in the Inbox.
- **Coupa upload ID** (`upload_id`) ties the document to the e-invoice’s Enrichable Document in Invoicing. It is filled from the upload metadata when Invoicing uploads the file and is the key used when the document status is reported back to Coupa. Documents without it are skipped by the status synchronisation.
- **OAuth Client ID** (`oauth_client_id`) gives the Inbox status synchronisation its Coupa client id; the Inbox instance of the extension has no client id in its own settings.
