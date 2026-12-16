---
title: "Serbia — SEF e-Faktura (UBL 2.1 / SRBDT)"
---

Serbian e-invoices are exchanged through SEF (*Sistem elektronskih faktura*), the national e-invoicing system of the Ministry of Finance, in the SRBDT profile — the Serbian specification of EN 16931 in the UBL 2.1 syntax. One UBL configuration of the **Coupa E-Invoicing** extension reads them and fills the Serbian schema of the **AP Documents - RS** queue.

Three properties of the configuration shape the mapping:

- **Read as Coupa reads it.** The configuration follows Coupa’s own Serbian e-invoice mapping: the same values are read from the same elements, and the texts written in Serbian — the document type in the supplier note and the tax category descriptions — are the same.
- **The PO number can come from the payment reference.** When the invoice has no order reference, the PO number is taken from `PaymentMeans/PaymentID` (see *PO number* below).
- **Credit notes.** A Serbian credit note (*knjižno odobrenje*) is a UBL `CreditNote` document; its lines are read from `CreditNoteLine`. When it references several invoices, the first one is read.

## Field mapping

**Trigger condition** — `file_type: xml`, a UBL `Invoice` or `CreditNote` root element, and a Serbian signal. Like every UBL and CII configuration, it checks the routing signals in order and takes the first one that names a supported country (see *Format coverage* in [AP Base E-invoicing](e-invoicing.md)). Serbia’s signals are:

| Signal | Serbia’s value |
|---|---|
| 1. Profile | `CustomizationID` contains `mfin.gov.rs`, as the SRBDT profile identifiers do (for example `urn:cen.eu:en16931:2017#compliant#urn:mfin.gov.rs:srbdt:2022`) |
| 2. Buyer electronic address scheme | buyer `EndpointID/@schemeID` = `9948` (Serbian VAT number) |
| 3. Buyer VAT number prefix | buyer `PartyTaxScheme/CompanyID` (tax scheme `VAT`) starts with `RS` |
| 4. Buyer postal country | buyer `PostalAddress/Country/IdentificationCode` = `RS` |

There is no CII configuration for Serbia: a Cross Industry Invoice whose first signal names Serbia matches no configuration, and Document Intelligence fails its import in the E-invoicing Inbox (*Unsupported mime-type: text/xml*).

In the paths below, `/Invoice` stands for the root element, `Invoice` or `CreditNote`.

### Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `RS` | the routing key of the E-invoicing Inbox |
| **Invoice Number** (`document_id`) | `/Invoice/ID` |  |
| **Document Type** (`document_type`) | `/Invoice/InvoiceTypeCode` | a `CreditNote` root element counts as `381`; value translated through a code list (see below) |
| **Invoice Date** (`date_issue`) | `/Invoice/IssueDate` |  |
| **Payment Due Date** (`date_due`) | `/Invoice/DueDate` | falls back to `PaymentMeans/PaymentDueDate`, the due date of a UBL credit note (and of an invoice without `DueDate`) |
| **Description** (`header_description`) | `/Invoice/Note` |  |
| **Notes** (`notes_manual`) | document type, `OrderReference/ID`, `OriginatorDocumentReference/ID`, `Note`, `PaymentTerms/Note`, the supplier’s `Contact`, `PaymentMeans/PayeeFinancialAccount` | one line, the parts separated by spaces, as Coupa writes the supplier note (see *Supplier note* below); handed over to Invoicing as *supplier-note* |
| **Supplier Name** (`sender_name`) | `/Invoice/AccountingSupplierParty/Party/PartyName/Name` | falls back to `PartyLegalEntity/RegistrationName` |
| **Supplier Address** (`sender_address`) | `AccountingSupplierParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | joined as `StreetName BuildingNumber, PostalZone CityName, CountrySubentity, country code`, leaving out empty parts and their separators; whitespace normalised. Supplier matching compares it with the street, city, postal code and state of the supplier addresses in Coupa |
| **Invoice From Address (XML)** (`invoice_from_address_json`) | the supplier’s `PostalAddress`: `StreetName`, `CityName`, `PostalZone`, `Country/IdentificationCode` | a hidden field: the supplier’s address as JSON (street, city, postal code, country code), handed over to Invoicing as *invoice-from-address*; Invoicing uses the supplier address with exactly these parts, or adds one. Written only when it has a street, a city and a postal code and the country code is an ISO 3166-1 alpha-2 code: Invoicing requires them and can’t store an address with another country code. When the city is there, AP Base fills a missing street with `unknown` and a missing postal code with `00000`, as Coupa’s own mapping for the format does; **Supplier Address** keeps the address as the e-invoice gives it |
| **Ship From Address (XML)** (`ship_from_address_json`) | the same supplier address | a hidden field: the same JSON, handed over to Invoicing as *ship-from-address*; written under the same conditions |
| **Supplier Tax ID** (`sender_tax_id`) | `AccountingSupplierParty/Party/PartyTaxScheme/CompanyID` | spaces removed; falls back to `PartyLegalEntity/CompanyID` |
| **Bill-To Name** (`recipient_name`) | `/Invoice/AccountingCustomerParty/Party/PartyName/Name` | falls back to `PartyLegalEntity/RegistrationName` |
| **Bill-To Address** (`recipient_address`) | `AccountingCustomerParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | joined as for the supplier |
| **Buyer Tax ID** (`recipient_tax_id`) | `AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID` | spaces removed |
| **IBAN** (`iban`) | `/Invoice/PaymentMeans/PayeeFinancialAccount/ID` |  |
| **Gross Total** (`amount_total`) | `/Invoice/LegalMonetaryTotal/TaxInclusiveAmount` |  |
| **Net Total** (`amount_total_base`) | `/Invoice/LegalMonetaryTotal/TaxExclusiveAmount` |  |
| **Total Tax** (`amount_total_tax`) | `/Invoice/TaxTotal/TaxAmount` |  |
| **Currency** (`currency`) | `/Invoice/DocumentCurrencyCode` | lower-cased with `translate()` and matched directly against the schema’s currency options; no code list |
| **Original Invoice Number** (`original_document_id`) | `BillingReference/InvoiceDocumentReference/ID` | the first referenced invoice; only populated when the document type code is one of `81`, `83`, `381`, `396`, `532` |
| **Original Invoice Date** (`original_date_issue`) | `BillingReference/InvoiceDocumentReference/IssueDate` | as for the original invoice number |
| **Contract Number** (`contract_number`) | `/Invoice/ContractDocumentReference/ID` |  |
| **PO Number** (`order_id`) | `/Invoice/OrderReference/ID` | falls back to `/Invoice/PaymentMeans/PaymentID` when the order reference is missing or empty (see *PO number* below) |
| **Date of Supply** (`delivery_date`) | `/Invoice/TaxPointDate` | falls back to `/Invoice/Delivery/ActualDeliveryDate` |
| **Service Period Start** (`sp_date_start`) | `/Invoice/InvoicePeriod/StartDate` | the invoice period; handed over to Invoicing as *period-start-date* |
| **Service Period End** (`sp_date_end`) | `/Invoice/InvoicePeriod/EndDate` | the invoice period; handed over to Invoicing as *period-end-date* |
| **Delivery Number** (`delivery_number`) | `/Invoice/DespatchDocumentReference/ID` | the despatch advice reference; handed over to Invoicing as *delivery-number* |
| **Exchange Rate** (`exchange_rate`) | `/Invoice/TaxExchangeRate/CalculationRate` |  |
| **Credit Reason** (`credit_reason`) | `DiscrepancyResponse/Description` | when the description is empty, the whole `DiscrepancyResponse` text is taken instead; whitespace normalised |
| **Cash Accounting Scheme** (`cash_accounting_scheme_reference`) | `AccountingSupplierParty/Party/PartyTaxScheme/TaxScheme/ID` |  |
| **Payment Order Reference** (`payment_order_reference`) | `/Invoice/PaymentMeans/PaymentID` | the payment reference (*poziv na broj*) |
| **Requester Email (XML)** (`requester_email_xml`) | `/Invoice/BuyerReference` |  |
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `/Invoice/LegalMonetaryTotal/PayableRoundingAmount` | only populated when the element is present and not zero |

### Charge lines

Repeating node set: `/Invoice/AllowanceCharge`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | literal `InvoiceMiscCharge` |  |
| **Charge Amount** (`charge_amount`) | `Amount` | negated when `ChargeIndicator` is `false` (an allowance); decimal separator normalised |
| **Charge Tax Rate** (`charge_tax_rate`) | `TaxCategory/Percent` | decimal separator normalised |

### Line items

Repeating node set: `/Invoice/InvoiceLine`, or `/CreditNote/CreditNoteLine` on a credit note

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `normalize-space(concat(Item/Name, ' ', Item/Description))` | the item name followed by its description |
| **Quantity** (`item_quantity`) | `InvoicedQuantity` | or `CreditedQuantity` on a credit note line; decimal separator normalised |
| **Price** (`item_amount_base`) | (computed) | `LineExtensionAmount` ÷ quantity; with a quantity of zero, the line amount itself |
| **Total** (`item_total_base`) | `LineExtensionAmount` |  |
| **Tax Amount** (`item_tax`) | `Item/ClassifiedTaxCategory/TaxAmount` | decimal separator normalised |
| **Tax Rate** (`item_rate`) | `Item/ClassifiedTaxCategory/Percent` | decimal separator normalised |
| **PO Line Number** (`item_po_line_number`) | `OrderLineReference/LineID` | captured for reference; not used by PO line matching |
| **Supplier Part Number** (`item_code`) | `Item/SellersItemIdentification/ID` |  |
| **Tax Exempt** (`item_tax_exempt`) | `Item/ClassifiedTaxCategory/ID` | value translated through a code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `Item/ClassifiedTaxCategory/ID` | value translated through a code list (see below) |
| **Tax Reference** (`item_tax_description`) | `Item/ClassifiedTaxCategory/TaxExemptionReason`, `Item/ClassifiedTaxCategory/ID` | the exemption reason followed by the Serbian text of the tax category (see below) |
| **Tax Out of Scope** (`item_tax_out_of_scope`) | `Item/ClassifiedTaxCategory/ID` | value translated through a code list (see below) |
| **Service Period Item Start** (`service_period_item_start`) | `InvoicePeriod/StartDate` | the line’s own invoice period, as in Coupa’s Serbian mapping; handed over to Invoicing on the invoice line as *period-start-date* |
| **Service Period Item End** (`service_period_item_end`) | `InvoicePeriod/EndDate` | the line’s own invoice period, as in Coupa’s Serbian mapping; handed over to Invoicing on the invoice line as *period-end-date* |

### Supplier note

**Notes** (`notes_manual`) is built as Coupa writes the supplier note of a Serbian e-invoice, as one line with the parts separated by spaces; the PO number, contact and payment labels are written even when the value after them is empty:

1. the document type in Serbian (see the code list below);
2. `PO Number:` followed by the PO number, read as for **PO Number**;
3. `Broj tendera:` followed by `OriginatorDocumentReference/ID` (the tender reference), only when the invoice has one;
4. the invoice `Note` and the `PaymentTerms/Note`;
5. `Contact (if present on invoice):` followed by the supplier contact’s name, telephone and e-mail;
6. `Payment (if present on invoice):` followed by the payee account (`PayeeFinancialAccount/ID`) and its name.

### Code lists

`document_type`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `381` | `credit_note` |
| `396` | `credit_note` |
| `532` | `credit_note` |
| `81` | `credit_note` |
| `83` | `credit_note` |
| `__default__` | `tax_invoice` |

A `CreditNote` root element is read as `381`, so a Serbian credit note is always a credit note.

Document type in the supplier note

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `380` | komercijalna faktura |
| `381` | knjižno odobrenje |
| `383` | knjižno zaduženje |
| `384` | korigovana faktura |
| `386` | avansna faktura |
| any other code | unknown |

`item_tax_exempt`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `E` | `t` |
| `G` | `t` |
| `K` | `t` |
| `__default__` | `f` |

`item_tax_reverse_charge`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `AE` | `t` |
| `__default__` | `f` |

`item_tax_out_of_scope`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `O` | `t` |
| `__default__` | `f` |

`item_tax_description`

The description is the line’s `TaxExemptionReason`, when present, followed by the Serbian text of its tax category. A line whose category is not in the list gets no description.

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `S` | *(no text: only the exemption reason, if any)* |
| `AE` | obrnuta naplata PDV-a, poreski dužnik je kupac |
| `E` | izuzeto od PDV-a |
| `Z` | nulta stopa |
| `G` | oslobođen izvoz |
| `O` | usluga van okvira primene PDV-a |
| `K` | VAT Exempt from EEA intra-community supply of goods and services |

Tax categories outside these lists — SEF also defines national ones such as `N`, `OE`, `R` and `SS` — set none of the three indicators and get no description.

## PO number

The PO number is read as Coupa reads it: from `OrderReference/ID` and, when that is missing or empty, from `PaymentMeans/PaymentID`. The *PO Number:* line of the supplier note shows the same value, and `PaymentID` is also kept as **Payment Order Reference**.

> **Note:** In SEF, `PaymentID` usually carries the payment reference (*poziv na broj*), not an order number. An invoice without an order reference then gets its payment reference as PO number. No PO with that number exists in Coupa, so the rule *PO Not Found in Coupa (CIB)* shows a warning on the PO number and keeps the document from being confirmed automatically; the reviewer corrects or removes the PO number.

## Reading this specification

Selectors are written against local element names, so they match regardless of the namespace prefixes a sender uses. Where several selectors are listed for one field they are tried in order: a path that matches nothing passes on to the next one, but a computed expression (`translate()`, `substring()`, `concat()`, `normalize-space()`) is the field’s value even when it is empty. Fields whose target does not exist in the destination queue’s schema are skipped rather than failing the import.

Some values are not read from a single element but computed — the PO number and the date of supply fall back to a second element, the addresses are joined from their parts or written as JSON, the unit price is calculated from the line amount and quantity, allowances are negated, and the original invoice is gated on the document type code. Where that is the case the table names the source element or elements and the note describes what the expression does. The authoritative expression is the one in the extension configuration.

The destination schema for this market is documented in [AP Base Serbia (RS) Extraction Schema](serbia-rs-extraction-schema.md).
