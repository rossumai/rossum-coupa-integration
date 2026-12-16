---
title: "Norway — EHF 3.0 (UBL 2.1 / Peppol BIS 3.0)"
---

Norwegian e-invoices are EHF 3.0 (*Elektronisk handelsformat*, maintained by DFØ), exchanged over the Peppol network. EHF Billing 3.0 is Peppol BIS Billing 3.0 with Norwegian national rules — the same `CustomizationID` as every other Peppol BIS invoice — in the UBL 2.1 syntax. One UBL configuration of the **Coupa E-Invoicing** extension reads them and fills the Norwegian schema of the **AP Documents - NO** queue.

Three properties of the configuration shape the mapping:

- **Read as Coupa reads it.** The configuration starts from the Belgian Peppol BIS configuration and follows Coupa’s own Norwegian e-invoice mapping wherever that differs from Coupa’s Belgian one: the supplier note, the tax numbers, the date of supply, the credit reason and the tax category texts. The few deliberate differences are listed below.
- **Norwegian tax numbers.** The supplier’s and the buyer’s tax numbers are formed as Coupa forms them: the organisation number followed by `MVA`, without the `NO` prefix (see *Tax numbers* below).
- **Credit notes.** A Norwegian credit note (*kreditnota*) is a UBL `CreditNote` document; its lines are read from `CreditNoteLine`. When it references several invoices, the first one is read.

## Field mapping

**Trigger condition** — `file_type: xml`, a UBL `Invoice` or `CreditNote` root element, and a Norwegian signal. Like every UBL and CII configuration, it checks the routing signals in order and takes the first one that names a supported country (see *Format coverage* in [AP Base E-invoicing](e-invoicing.md)). Norway’s signals are:

| Signal | Norway’s value |
|---|---|
| 1. Profile | none: EHF 3.0 uses the Peppol BIS Billing 3.0 profile, which all Peppol countries share |
| 2. Buyer electronic address scheme | buyer `EndpointID/@schemeID` = `0192` (the Norwegian organisation number, *Enhetsregisteret*) |
| 3. Buyer VAT number prefix | buyer `PartyTaxScheme/CompanyID` (tax scheme `VAT`) starts with `NO` |
| 4. Buyer postal country | buyer `PostalAddress/Country/IdentificationCode` = `NO` |

There is no CII configuration for Norway: a Cross Industry Invoice whose first signal names Norway matches no configuration, and Document Intelligence fails its import in the E-invoicing Inbox (*Unsupported mime-type: text/xml*).

In the paths below, `/Invoice` stands for the root element, `Invoice` or `CreditNote`.

### Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `NO` | the routing key of the E-invoicing Inbox |
| **Invoice Number** (`document_id`) | `/Invoice/ID` |  |
| **Document Type** (`document_type`) | `/Invoice/InvoiceTypeCode` | a `CreditNote` root element counts as `381`; value translated through a code list (see below) |
| **Invoice Date** (`date_issue`) | `/Invoice/IssueDate` |  |
| **Payment Due Date** (`date_due`) | `/Invoice/DueDate` | falls back to `PaymentMeans/PaymentDueDate`, the due date of a UBL credit note (and of an invoice without `DueDate`) |
| **Description** (`header_description`) | `/Invoice/Note` |  |
| **Notes** (`notes_manual`) | document type, `OrderReference/ID`, `Note`, `PaymentTerms/Note`, the supplier’s `Contact`, `PaymentMeans/PayeeFinancialAccount` | one line, as Coupa writes the supplier note (see *Supplier note* below); handed over to Invoicing as *supplier-note* |
| **Supplier Name** (`sender_name`) | `/Invoice/AccountingSupplierParty/Party/PartyName/Name` | falls back to `PartyLegalEntity/RegistrationName` |
| **Supplier Address** (`sender_address`) | `AccountingSupplierParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | joined as `StreetName BuildingNumber, PostalZone CityName, CountrySubentity, country code`, leaving out empty parts and their separators; whitespace normalised. Supplier matching compares it with the street, city, postal code and state of the supplier addresses in Coupa |
| **Invoice From Address (XML)** (`invoice_from_address_json`) | the supplier’s `PostalAddress`: `StreetName` and `BuildingNumber` (the street), `CityName`, `PostalZone`, `Country/IdentificationCode` | a hidden field: the supplier’s address as JSON (street, city, postal code, country code), handed over to Invoicing as *invoice-from-address*; Invoicing uses the supplier address with exactly these parts, or adds one. Written only when it has a street, a city and a postal code and the country code is an ISO 3166-1 alpha-2 code: Invoicing requires them and can’t store an address with another country code; otherwise the field stays empty |
| **Ship From Address (XML)** (`ship_from_address_json`) | the same supplier address | a hidden field: the same JSON, handed over to Invoicing as *ship-from-address*; written under the same conditions |
| **Supplier Tax ID** (`sender_tax_id`) | `AccountingSupplierParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID` | formed as Coupa forms it (see *Tax numbers* below); falls back to `PartyLegalEntity/CompanyID` |
| **Bill-To Name** (`recipient_name`) | `/Invoice/AccountingCustomerParty/Party/PartyName/Name` | falls back to `PartyLegalEntity/RegistrationName` |
| **Bill-To Address** (`recipient_address`) | `AccountingCustomerParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | joined as for the supplier |
| **Buyer Tax ID** (`recipient_tax_id`) | `AccountingCustomerParty/Party/PartyLegalEntity/CompanyID` | the organisation number with `MVA`; falls back to the buyer’s VAT number (see *Tax numbers* below) |
| **IBAN** (`iban`) | `/Invoice/PaymentMeans/PayeeFinancialAccount/ID` | often a Norwegian account number (11 digits) rather than an IBAN |
| **Gross Total** (`amount_total`) | `/Invoice/LegalMonetaryTotal/TaxInclusiveAmount` |  |
| **Net Total** (`amount_total_base`) | `/Invoice/LegalMonetaryTotal/TaxExclusiveAmount` |  |
| **Total Tax** (`amount_total_tax`) | `/Invoice/TaxTotal/TaxAmount` |  |
| **Currency** (`currency`) | `/Invoice/DocumentCurrencyCode` | lower-cased with `translate()` and matched directly against the schema’s currency options; no code list |
| **Original Invoice Number** (`original_document_id`) | `BillingReference/InvoiceDocumentReference/ID` | the first referenced invoice; only populated when the document type code is one of `81`, `83`, `381`, `396`, `532` |
| **Original Invoice Date** (`original_date_issue`) | `BillingReference/InvoiceDocumentReference/IssueDate` | as for the original invoice number |
| **Contract Number** (`contract_number`) | `/Invoice/ContractDocumentReference/ID` |  |
| **PO Number** (`order_id`) | `/Invoice/OrderReference/ID` | no fallback: the payment reference (KID) is never read as PO number |
| **Date of Supply** (`delivery_date`) | `/Invoice/Delivery/ActualDeliveryDate` | Coupa’s Norwegian mapping does not read `TaxPointDate` |
| **Service Period Start** (`sp_date_start`) | `/Invoice/InvoicePeriod/StartDate` | the invoice period; handed over to Invoicing as *period-start-date* |
| **Service Period End** (`sp_date_end`) | `/Invoice/InvoicePeriod/EndDate` | the invoice period; handed over to Invoicing as *period-end-date* |
| **Delivery Number** (`delivery_number`) | `/Invoice/DespatchDocumentReference/ID` | the despatch advice reference; handed over to Invoicing as *delivery-number* |
| **Exchange Rate** (`exchange_rate`) | `/Invoice/TaxExchangeRate/CalculationRate` |  |
| **Credit Reason** (`credit_reason`) | `DiscrepancyResponse/Description` | whitespace normalised |
| **Cash Accounting Scheme** (`cash_accounting_scheme_reference`) | `AccountingSupplierParty/Party/PartyTaxScheme/TaxScheme/ID` |  |
| **Payment Order Reference** (`payment_order_reference`) | `/Invoice/PaymentMeans/PaymentID` | the KID (*kundeidentifikasjonsnummer*), the payment reference |
| **Requester Email (XML)** (`requester_email_xml`) | `/Invoice/BuyerReference` |  |
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `/Invoice/LegalMonetaryTotal/PayableRoundingAmount` |  |

Type of Receipt (`type_of_receipt`) is not mapped: Coupa’s Norwegian mapping does not send it.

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
| **Quantity** (`item_quantity`) | `InvoicedQuantity` | or `CreditedQuantity` on a credit note line |
| **Price** (`item_amount_base`) | (computed) | `LineExtensionAmount` ÷ quantity; with a quantity of zero, the line amount itself |
| **Total** (`item_total_base`) | `LineExtensionAmount` |  |
| **Tax Amount** (`item_tax`) | `Item/ClassifiedTaxCategory/TaxAmount` |  |
| **Tax Rate** (`item_rate`) | `Item/ClassifiedTaxCategory/Percent` |  |
| **PO Line Number** (`item_po_line_number`) | `OrderLineReference/LineID` | captured for reference; not used by PO line matching |
| **Supplier Part Number** (`item_code`) | `Item/SellersItemIdentification/ID` |  |
| **Tax Exempt** (`item_tax_exempt`) | `Item/ClassifiedTaxCategory/ID` | value translated through a code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `Item/ClassifiedTaxCategory/ID` | value translated through a code list (see below) |
| **Tax Reference** (`item_tax_description`) | `Item/ClassifiedTaxCategory/TaxExemptionReason`, `Item/ClassifiedTaxCategory/ID` | the exemption reason followed by the text of the tax category (see below) |
| **Tax Out of Scope** (`item_tax_out_of_scope`) | `Item/ClassifiedTaxCategory/ID` | value translated through a code list (see below) |
| **Service Period Item Start** (`service_period_item_start`) | `InvoicePeriod/StartDate` | the line’s own invoice period; handed over to Invoicing on the invoice line as *period-start-date* |
| **Service Period Item End** (`service_period_item_end`) | `InvoicePeriod/EndDate` | the line’s own invoice period; handed over to Invoicing on the invoice line as *period-end-date* |

### Supplier note

**Notes** (`notes_manual`) is built as Coupa writes the supplier note of a Norwegian e-invoice, as one line with the parts separated by spaces; the labels are written even when the value after them is empty:

1. the document type in English (see the code list below);
2. `PO Number:` followed by `OrderReference/ID`;
3. the invoice `Note` and the `PaymentTerms/Note`;
4. `Contact (if present on invoice):` followed by the supplier contact’s name, telephone and e-mail;
5. `Payment (if present on invoice):` followed by the payee account (`PayeeFinancialAccount/ID`) and its name.

### Tax numbers

Coupa’s Norwegian mapping forms the tax numbers in the Norwegian way, as the organisation number followed by `MVA`; AP Base reads them the same way:

- **Supplier Tax ID** — the supplier’s VAT number (tax scheme `VAT`) with spaces removed. A Norwegian VAT number loses its `NO` prefix and gets `MVA` at the end if it does not already have it (`NO123456785MVA` and `NO 123 456 785` both become `123456785MVA`); a VAT number of another country is kept as it is. Without a VAT number, the supplier’s `PartyLegalEntity/CompanyID` is taken, with `MVA` appended.
- **Buyer Tax ID** — the buyer’s `PartyLegalEntity/CompanyID` with `MVA` appended (`987654325` → `987654325MVA`). When the buyer has no legal entity `CompanyID` (it is optional in EHF), AP Base takes the buyer’s VAT number, formed as for the supplier; Coupa’s mapping leaves the buyer tax number empty then.

The tax numbers are used for matching the supplier and the legal entity. The matching queries accept a letter prefix in front of the number in Coupa, so `123456785MVA` finds a supplier stored as `123456785MVA` or as `NO123456785MVA`.

The supplier’s `PartyTaxScheme` usually appears twice in EHF: the VAT number (tax scheme `VAT`) and the statement of a registered enterprise (`Foretaksregisteret`, tax scheme `TAX`). Only the VAT one is read.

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

A `CreditNote` root element is read as `381`, so a Norwegian credit note is always a credit note.

Document type in the supplier note

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `380` | Invoice |
| `381` | Credit Note |
| `393` | Factored invoice |
| `82` | Metered services invoice |
| `80` | Debit note related to goods or services |
| `84` | Debit note related to financial adjustments |
| `395` | Consignment invoice |
| `575` | Insurers invoice |
| `623` | Forwarder’s invoice |
| `780` | Freight invoice |
| `383` | Debit note |
| `386` | Prepayment invoice |
| `396` | Factored credit note |
| `81` | Credit note related to goods or service |
| `83` | Credit note related to financial adjustments |
| `532` | Forwarders Credit |
| any other code | Unknown Invoice Type |

`item_tax_exempt`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `E` | `t` |
| `Z` | `t` |
| `G` | `t` |
| `K` | `t` |
| `L` | `t` |
| `M` | `t` |
| `__default__` | `f` |

Zero-rated lines (`Z`) are tax exempt, as in Coupa’s Norwegian mapping (the Belgian one does not set it).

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

The description is the line’s `TaxExemptionReason`, when present, followed by the text of its tax category. A line whose category is not in the list gets its tax scheme id (`VAT`) instead, as in Coupa.

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `S` | *(no text: only the exemption reason, if any)* |
| `AE` | Category: Reverse Charge |
| `E` | Category: Exempt |
| `Z` | Category: Zero Rated |
| `G` | Category: Free export item, tax not charged |
| `O` | Category: Out of Scope |
| `K` | Category: VAT exempt for EEA intra-community supply of goods and services |
| `L` | Category: Canary Islands general indirect tax |
| `M` | Category: Tax for production, services and importation in Ceuta and Melilla |

## Differences from Coupa’s mapping

The configuration was checked by running Coupa’s Norwegian mapping and the AP Base configuration on the same EHF samples: every value both produce is the same, except where AP Base deliberately differs:

- **Supplier without any tax number** — Coupa’s mapping writes `MVA` alone; AP Base leaves **Supplier Tax ID** empty.
- **Document-level allowances** — Coupa’s Norwegian mapping sends an allowance with a positive amount (its Belgian mapping negates it); AP Base keeps allowances negative, as every UBL configuration does.
- **Buyer tax number** — AP Base falls back to the buyer’s VAT number when the legal entity has no `CompanyID` (see *Tax numbers*).

## Reading this specification

Selectors are written against local element names, so they match regardless of the namespace prefixes a sender uses. Where several selectors are listed for one field they are tried in order: a path that matches nothing passes on to the next one, but a computed expression (`translate()`, `substring()`, `concat()`, `normalize-space()`) is the field’s value even when it is empty. Fields whose target does not exist in the destination queue’s schema are skipped rather than failing the import.

Some values are not read from a single element but computed — the tax numbers are formed from the VAT or organisation number, the addresses are joined from their parts or written as JSON, the unit price is calculated from the line amount and quantity, allowances are negated, and the original invoice is gated on the document type code. Where that is the case the table names the source element or elements and the note describes what the expression does. The authoritative expression is the one in the extension configuration.

The Belgian configuration this one was derived from is specified in [Belgium — Peppol BIS 3.0](belgium-peppol-bis-3-0.md). The destination schema for this market is documented in [AP Base Norway (NO) Extraction Schema](norway-no-extraction-schema.md).
