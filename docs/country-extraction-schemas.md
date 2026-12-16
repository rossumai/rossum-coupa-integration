---
title: "AP Base Country Extraction Schemas"
---

## Purpose of the document

The AP Base ships one queue and one extraction schema per supported e-invoicing country, in addition to the two generic schemas of the **Queue Templates** workspace (**Line level taxation template** and **Header level taxation template**). This page explains why, what all the country schemas have in common, and how they differ. The subpages document each country individually.

## Why one queue per country

The original AP Base offered a choice of two schemas — line-level and header-level taxation — chosen according to the customer's market. That model does not extend to e-invoicing. A structured e-invoice carries country-specific data that the generic schema has no place for (split payment flags, national document kinds, Peppol participant identifiers, national verification codes), and each market has its own rules on what may be submitted and when.

One queue per country solves this:

- each market gets exactly the fields it needs, and no fields it does not,
- market-specific rules and extensions are bound to one queue rather than being made conditional inside a shared configuration,
- whether invoices are submitted can be decided per market,
- a customer deploys only the countries they operate in.

Every country queue is a full AP processing queue, and every document in it goes through the complete AP Base business logic — supplier and chart of accounts identification, PO and contract matching, tax coding, payment terms and early payment discount, duplicate handling, tagging, and the export pipeline. Documents that arrive as PDF for a given country can be sent to that country's queue and are processed by the same logic as the e-invoices.

## Relationship to the line-level taxation schema

Every country schema is derived from the schema of the **Line level taxation template**, documented in [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). That page remains the reference for the shared body of the schema — the general information, payment terms, early payment discount, chart of accounts &amp; bill-to, supplier, bank details, credit note, totals &amp; taxes, purchase order, contract, service period and line item fields, together with all matching, calculated and export fields.

Each country subpage documents only what that country adds or omits. If a field is not mentioned on a country page, it behaves exactly as documented on the line-level page.

> **Note:** All country queues are bound to the extraction engine **AP Documents - line level taxation**, which they share with the Line level taxation template and the E-invoicing Inbox, and all of them are training queues of that engine. Fields filled by an e-invoice mapping are configured with a score threshold of `0`, so they never block automation, while remaining trainable for customers who also receive the same data as PDF.

The **AP Documents - US** queue in the **United States** workspace is not a country schema of this family. It is a copy of the **Header level taxation template** (header level taxation, no tax codes, locale en_US, extraction engine **AP Documents - header level taxation**) for US documents received as PDF and other document files. No e-invoice format is set up for it: its schema has none of the e-invoicing fields below except **PO Line Number**, and no **Coupa upload ID**. It is documented on [AP Base Standard Extraction Schema (header level taxation)](standard-extraction-schema-header-level-taxation.md).

## E-invoicing fields common to all country schemas

These fields exist in every country schema; all of them except **Coupa upload ID** also exist in the Line level taxation template. They are filled from the e-invoice XML where the format carries them; where it does not, they are available for manual entry during review or for training on PDF documents.

| Field | Purpose | Coupa mapping |
|---|---|---|
| **Type of Receipt** (`type_of_receipt`) | The national document kind, kept exactly as stated. It is filled by the mapping rather than predicted, so it is a data field. On the Poland schema it is a list of the KSeF document kinds: VAT, KOR, ZAL, ROZ, UPR, KOR_ZAL and KOR_ROZ. | *type-of-receipt* |
| **Date of Supply** (`delivery_date`) | Date of supply, where the format distinguishes it from the issue date. | *delivery-date* (when set) |
| **Delivery Number** (`delivery_number`) | Delivery number: the reference of the despatch advice (delivery note) the document invoices, from the despatch advice reference of UBL and CII e-invoices. | *delivery-number* (when set) |
| **Credit Reason** (`credit_reason`) | Reason for a correction document. | *credit-reason* (when set) |
| **Exchange Rate** (`exchange_rate`) | Exchange rate stated on the document. | *exchange-rate* (when set) |
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | Hidden. Rounding adjustment stated at invoice level. | Not exported |
| **Payment Order Reference** (`payment_order_reference`) | Payment reference to be quoted on the payment. | *payment-order-reference* (when set) |
| **Cash Accounting Scheme** (`cash_accounting_scheme_reference`) | Reference required where a cash accounting scheme applies. | *cash-accounting-scheme-reference* (when set) |
| **Requester Email (XML)** (`requester_email_xml`) | Hidden. Requester address carried in the e-invoice, used to resolve the requester. | *requester-email* (fallback, when no requester is resolved otherwise) |
| **Invoice From Address (XML)** (`invoice_from_address_json`) | Hidden. The supplier's address from the e-invoice, in the form Invoicing expects (street, city, postal code, the state for the United Arab Emirates, country code); for every format except CFDI (KSeF: Polish suppliers only), and only when the address has a street, a city, a postal code and an ISO 3166-1 country code. For Romania, Serbia and the United Arab Emirates Coupa's placeholders stand in for a missing street or postal code. | *invoice-from-address* (when set) |
| **Ship From Address (XML)** (`ship_from_address_json`) | Hidden. The same supplier address (without the state), for the UBL formats and CII France. | *ship-from-address* (when set) |
| **Tax Reference** (`item_tax_description`) | Line-level tax category or description from the e-invoice. | *line-tax-description* (when set, unless it holds only a rate: 23, 8, 5 or 0) |
| **Tax Exempt** (`item_tax_exempt`) | Line-level exemption indicator or reason. | *line-tax-exempt* |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | Line-level reverse charge indicator. | *line-tax-reverse-charge* |
| **Tax Out of Scope** (`item_tax_out_of_scope`) | Line-level out-of-scope indicator. | *line-tax-out-of-scope* (when true) |
| **PO Line Number** (`item_po_line_number`) | Line-level purchase order line reference as stated on the document. Captured for reference; PO line matching does not read it. Also present on the schemas of both Queue Templates and of the AP Documents - US queue. | Not exported (the PO line number sent comes from the matched PO line) |
| **Coupa upload ID** (`upload_id`) | Hidden. Identifier of the Coupa record of the e-invoice the file came from; the key the status synchronisation uses to report the document's status back to Coupa. | Not exported (used by the status synchronisation) |

## Differences between the country schemas

| Field | BE | DE | FR | PL | IT | MX | RO | RS | NO | DK | AE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Common e-invoicing fields (table above) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| **Invoice Misc Charge** (`invoice_misc_charge`) | – | – | – | yes | – | – | – | – | – | – | – |
| **Invoice Shipping Charge** (`invoice_shipping_charge`) | – | – | – | yes | – | – | – | – | – | – | – |
| **Payment Order Number** (`payment_order_number`) | – | – | – | yes | – | – | – | – | – | – | – |
| **Split Payment Mechanism** (`split_payment_mechanism`) | – | – | – | yes | yes | – | – | – | – | – | – |
| **Bill-To Electronic Address** (`recipient_electronic_address`) | – | – | yes | – | – | – | – | – | – | – | – |
| **Bill-To Party Identifier** (`recipient_party_identifier`) | – | – | yes | – | – | – | – | – | – | – | – |
| **Supplier Electronic Address** (`sender_electronic_address`) | – | – | yes | – | – | – | – | – | – | – | – |
| **Supplier Party Identifier** (`sender_party_identifier`) | – | – | yes | – | – | – | – | – | – | – | – |
| **KSeF** section (KSeF ID, KSeF Date, KSeF Offline Invoice and the hidden barcode reader) | – | – | – | yes | – | – | – | – | – | – | – |
| **CFDI (Mexico)** section (8 fields) | – | – | – | – | – | yes | – | – | – | – | – |

Belgium, Germany, Romania, Serbia, Norway, Denmark and the United Arab Emirates have identical field sets; they differ only in the e-invoice formats mapped into them — Belgium receives UBL only, Germany both UBL and CII, Romania UBL in the RO-CIUS profile, Serbia UBL in the SRBDT profile, Norway UBL in the EHF 3.0 profile, Denmark UBL in the OIOUBL 2.1, OIOUBL 3 and Peppol BIS formats, the United Arab Emirates UBL in the PINT AE specification. Italy has the same field set plus **Split Payment Mechanism**, and Mexico the same field set plus the **CFDI (Mexico)** section.

> **Note:** **Source Country** (`source_country`) is the routing key of the E-invoicing Inbox: the Coupa E-Invoicing extension sets it from the e-invoice, and the Inbox's routing rules move the document to the queue of that country. The country schemas don't have the field, as it has no purpose once the document has reached its country queue. The Line level taxation template has it, together with the optional fields of the table above from **Invoice Misc Charge** to **Supplier Party Identifier** (but not the KSeF and CFDI (Mexico) sections).

Each country schema also sets `country_code` to its own two-letter code (`BE`, `DE`, `FR`, `PL`, `IT`, `MX`, `RO`, `RS`, `NO`, `DK`, `AE`), which is set on the invoice in Invoicing as the tax country override (*override-tax-country*). The schemas of the Queue Templates and of the AP Documents - US queue leave it empty, so no tax country override is sent from them.

## Submission

Every country queue runs the complete five-stage export pipeline, including the stage that submits the invoice in Invoicing. The AP Base submission logic decides for each document whether the invoice is submitted or left as a draft, as described in *Dynamic submission in Invoicing* in [AP Base Configuration Documentation](configuration-documentation.md).

If invoices for a market must never be submitted automatically, unbind the submission stage from that country's queue.

## Adding a country

To add a country, copy the closest existing country queue and schema, add a format configuration to the Coupa E-Invoicing extension, add a routing rule on the Inbox for the new `source_country` value (as the *Move to AE queue* rule does for `AE`), and bind the country's rules and extensions to the new queue. Set `country_code` and the queue locale for the market. Any field the new market needs beyond the shared set must be created first as an engine field and then as a schema field — this is how the Mexican CFDI fields were added.

The new queue must also be bound to every baseline rule and AP extension (master data matching, duplicate handling, memorization, the export mapping, the five export pipeline stages and the handling of the responses from Invoicing, and the status sync), and added to the training queues of the **AP Documents - line level taxation** engine if it should train the engine. For a market without e-invoices that uses header level taxation, copy the **Header level taxation template** instead, as the AP Documents - US queue does.

[AP Base Belgium (BE) Extraction Schema](belgium-be-extraction-schema.md)

[AP Base Germany (DE) Extraction Schema](germany-de-extraction-schema.md)

[AP Base France (FR) Extraction Schema](france-fr-extraction-schema.md)

[AP Base Poland (PL) Extraction Schema](poland-pl-extraction-schema.md)

[AP Base Italy (IT) Extraction Schema](italy-it-extraction-schema.md)

[AP Base Mexico (MX) Extraction Schema](mexico-mx-extraction-schema.md)

[AP Base Romania (RO) Extraction Schema](romania-ro-extraction-schema.md)

[AP Base Serbia (RS) Extraction Schema](serbia-rs-extraction-schema.md)

[AP Base Norway (NO) Extraction Schema](norway-no-extraction-schema.md)

[AP Base Denmark (DK) Extraction Schema](denmark-dk-extraction-schema.md)

[AP Base United Arab Emirates (AE) Extraction Schema](united-arab-emirates-ae-extraction-schema.md)
