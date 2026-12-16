---
title: "Belgium — Peppol BIS 3.0"
---

Belgium is served by UBL 2.1 in the Peppol BIS 3.0 profile. One UBL configuration of the **Coupa E-Invoicing** extension reads it and fills the Belgian schema of the **AP Documents - BE** queue.

## Field mapping

**Trigger condition** — `file_type: xml`, a UBL `Invoice` or `CreditNote` root element, and a Belgian signal. Like every UBL and CII configuration, it checks the routing signals in order and takes the first one that names a supported country (see *Format coverage* in [AP Base E-invoicing](e-invoicing.md)). The signals are:

| Signal | Value |
|---|---|
| 1. Profile | none of Belgium’s own; a document whose profile (`CustomizationID`) names another country — `xrechnung` (Germany), `CIUS-RO` (Romania), `mfin.gov.rs` (Serbia), `OIOUBL-2` or `oioubl.dk` (Denmark), `@ae-` (United Arab Emirates) — goes to that country |
| 2. Buyer electronic address scheme | buyer `AccountingCustomerParty/Party/EndpointID/@schemeID` = `0208` or `9925` |
| 3. Buyer VAT number prefix | buyer `PartyTaxScheme/CompanyID` (tax scheme `VAT`) starts with `BE` |
| 4. Buyer postal country | buyer `PostalAddress/Country/IdentificationCode` = `BE` |

There is no CII configuration for Belgium: a Cross Industry Invoice whose first signal names Belgium matches no configuration, and Document Intelligence fails its import.

### Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `BE` |  |
| **Invoice Number** (`document_id`) | `/Invoice/ID` | falls back to `/CreditNote/ID` |
| **Document Type** (`document_type`) | `/Invoice/InvoiceTypeCode` | a `CreditNote` root element counts as `381` (a credit note), whatever its `CreditNoteTypeCode`; value translated through a 6-entry code list (see below) |
| **Type of Receipt** (`type_of_receipt`) | `/Invoice/InvoiceTypeCode` | falls back to `/CreditNote/CreditNoteTypeCode` |
| **Invoice Date** (`date_issue`) | `/Invoice/IssueDate` | falls back to `/CreditNote/IssueDate` |
| **Payment Due Date** (`date_due`) | `/Invoice/DueDate` | falls back to `/CreditNote/DueDate`, then to `PaymentMeans/PaymentDueDate` on `/Invoice` or `/CreditNote` (where a credit note carries its due date) |
| **Description** (`header_description`) | `/Invoice/Note` | falls back to `/CreditNote/Note` |
| **Notes** (`notes_manual`) | document type, `OrderReference/ID`, `Note`, `PaymentTerms/Note`, the supplier’s `Contact`, `PaymentMeans/PayeeFinancialAccount` | the document type’s label in Dutch, French and German (e.g. `Factuur / Facture / Rechnung` for `380`), then `PO Number:` and `OrderReference/ID`, the `Note`, `PaymentTerms/Note`, `Contact (if present on invoice):` with the supplier contact’s `Name`, `Telephone` and `ElectronicMail`, `Payment (if present on invoice):` with `PaymentMeans/PayeeFinancialAccount/ID` and `Name` and `FinancialInstitutionBranch/ID`, separated by spaces, on one line; handed over to Invoicing as *supplier-note* |
| **Supplier Name** (`sender_name`) | `/Invoice/AccountingSupplierParty/Party/PartyName/Name` | falls back to `/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyName/Name`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName` |
| **Supplier Address** (`sender_address`) | `AccountingSupplierParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | on `/Invoice` or `/CreditNote`; joined as *street building, postal code city, state, country code*; empty parts and their separators are left out; whitespace normalised. Supplier matching searches this text too |
| **Invoice From Address (XML)** (`invoice_from_address_json`) | `AccountingSupplierParty/Party/PostalAddress`: `StreetName`, `CityName`, `PostalZone`, `Country/IdentificationCode` | on `/Invoice` or `/CreditNote`; hidden; the address as JSON (`street1`, `city`, `postal-code`, `country` code), handed over to Invoicing as *invoice-from-address*. Filled only when all four parts are present and the country code is an ISO 3166-1 code (Invoicing requires them), otherwise left empty; Invoicing uses the supplier address with exactly these parts, or adds one |
| **Ship From Address (XML)** (`ship_from_address_json`) | the same address as **Invoice From Address (XML)** | hidden; handed over to Invoicing as *ship-from-address*, under the same conditions |
| **Supplier Tax ID** (`sender_tax_id`) | `/Invoice/AccountingSupplierParty/Party/PartyTaxScheme/CompanyID` | falls back to `/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyTaxScheme/CompanyID`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID` |
| **Bill-To Name** (`recipient_name`) | `/Invoice/AccountingCustomerParty/Party/PartyName/Name` | falls back to `/Invoice/AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName`; falls back to `/CreditNote/AccountingCustomerParty/Party/PartyName/Name`; falls back to `/CreditNote/AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName` |
| **Bill-To Address** (`recipient_address`) | `AccountingCustomerParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | on `/Invoice` or `/CreditNote`; joined as for the supplier |
| **Buyer Tax ID** (`recipient_tax_id`) | `/Invoice/AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID` | falls back to `/CreditNote/AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID` |
| **IBAN** (`iban`) | `/Invoice/PaymentMeans/PayeeFinancialAccount/ID` | falls back to `/CreditNote/PaymentMeans/PayeeFinancialAccount/ID` |
| **Gross Total** (`amount_total`) | `/Invoice/LegalMonetaryTotal/TaxInclusiveAmount` | falls back to `/CreditNote/LegalMonetaryTotal/TaxInclusiveAmount` |
| **Net Total** (`amount_total_base`) | `/Invoice/LegalMonetaryTotal/TaxExclusiveAmount` | falls back to `/CreditNote/LegalMonetaryTotal/TaxExclusiveAmount` |
| **Total Tax** (`amount_total_tax`) | `/Invoice/TaxTotal/TaxAmount` | falls back to `/CreditNote/TaxTotal/TaxAmount` |
| **Currency** (`currency`) | `/Invoice/DocumentCurrencyCode` | falls back to `/CreditNote/DocumentCurrencyCode`; lower-cased with `translate()` and matched directly against the schema's currency options; no code list |
| **Original Invoice Number** (`original_document_id`) | `BillingReference/InvoiceDocumentReference/ID` | on `/Invoice` or `/CreditNote`; only populated when the document type code (`InvoiceTypeCode` or `CreditNoteTypeCode`) is one of `81`, `83`, `381`, `384`, `396`, `532` |
| **Original Invoice Date** (`original_date_issue`) | `BillingReference/InvoiceDocumentReference/IssueDate` | on `/Invoice` or `/CreditNote`; only populated when the document type code (`InvoiceTypeCode` or `CreditNoteTypeCode`) is one of `81`, `83`, `381`, `384`, `396`, `532` |
| **Contract Number** (`contract_number`) | `/Invoice/ContractDocumentReference/ID` | falls back to `/CreditNote/ContractDocumentReference/ID` |
| **PO Number** (`order_id`) | `/Invoice/OrderReference/ID` | falls back to `/CreditNote/OrderReference/ID` |
| **Date of Supply** (`delivery_date`) | `/Invoice/TaxPointDate` | falls back to `/CreditNote/TaxPointDate`; falls back to `/Invoice/Delivery/ActualDeliveryDate`; falls back to `/CreditNote/Delivery/ActualDeliveryDate` |
| **Service Period Start** (`sp_date_start`) | `InvoicePeriod/StartDate` | on `/Invoice` or `/CreditNote`; the start of the header service period, handed over to Invoicing as *period-start-date* |
| **Service Period End** (`sp_date_end`) | `InvoicePeriod/EndDate` | on `/Invoice` or `/CreditNote`; the end of the header service period, handed over to Invoicing as *period-end-date* |
| **Delivery Number** (`delivery_number`) | `DespatchDocumentReference/ID` | on `/Invoice` or `/CreditNote`; the despatch advice reference (BT-16), handed over to Invoicing as *delivery-number* |
| **Exchange Rate** (`exchange_rate`) | `/Invoice/TaxExchangeRate/CalculationRate` | falls back to `/CreditNote/TaxExchangeRate/CalculationRate` |
| **Credit Reason** (`credit_reason`) | `DiscrepancyResponse/Description` | on `/Invoice` or `/CreditNote`; when the description is empty, the whole `DiscrepancyResponse` text is taken instead; whitespace normalised |
| **Cash Accounting Scheme** (`cash_accounting_scheme_reference`) | `/Invoice/AccountingSupplierParty/Party/PartyTaxScheme/TaxScheme/ID` | falls back to `/CreditNote/AccountingSupplierParty/Party/PartyTaxScheme/TaxScheme/ID` |
| **Payment Order Reference** (`payment_order_reference`) | `/Invoice/PaymentMeans/PaymentID` | falls back to `/CreditNote/PaymentMeans/PaymentID` |
| **Requester Email (XML)** (`requester_email_xml`) | `/Invoice/BuyerReference` | falls back to `/CreditNote/BuyerReference` |
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `/Invoice/LegalMonetaryTotal/PayableRoundingAmount` | falls back to `/CreditNote/LegalMonetaryTotal/PayableRoundingAmount` |

### Charge lines

Repeating node set: `/Invoice/AllowanceCharge`, or `/CreditNote/AllowanceCharge` on a credit note

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | literal `InvoiceMiscCharge` |  |
| **Charge Amount** (`charge_amount`) | `Amount` | negated when `ChargeIndicator` is `false` (an allowance); decimal separator normalised; empty without an amount |
| **Charge Tax Rate** (`charge_tax_rate`) | `translate(TaxCategory/Percent,',','.')` |  |

### Line items

Repeating node set: `/Invoice/InvoiceLine`, or `/CreditNote/CreditNoteLine` on a credit note

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `normalize-space(concat(Item/Name, ' ', Item/Description))` |  |
| **Quantity** (`item_quantity`) | `InvoicedQuantity` | falls back to `CreditedQuantity` |
| **Price** (`item_amount_base`) | `LineExtensionAmount`, `InvoicedQuantity` or `CreditedQuantity` | the line amount divided by the quantity; with a quantity of zero or none, the line amount itself |
| **Total** (`item_total_base`) | `LineExtensionAmount` |  |
| **Tax Amount** (`item_tax`) | `Item/ClassifiedTaxCategory/TaxAmount` |  |
| **Tax Rate** (`item_rate`) | `Item/ClassifiedTaxCategory/Percent` |  |
| **Supplier Part Number** (`item_code`) | `Item/SellersItemIdentification/ID` |  |
| **PO Line Number** (`item_po_line_number`) | `OrderLineReference/LineID` | captured for reference; not used by PO line matching |
| **Tax Exempt** (`item_tax_exempt`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 4-entry code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 2-entry code list (see below) |
| **Tax Reference** (`item_tax_description`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 7-entry code list (see below) |
| **Tax Out of Scope** (`item_tax_out_of_scope`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 2-entry code list (see below) |
| **Service Period Item Start** (`service_period_item_start`) | `InvoicePeriod/StartDate` |  |
| **Service Period Item End** (`service_period_item_end`) | `InvoicePeriod/EndDate` |  |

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

`item_tax_description`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `AE` | `Category: Reverse Charge` |
| `E` | `Category: Exempt` |
| `G` | `Category: Free export item, tax not charged` |
| `K` | `Category: VAT exempt for EEA intra-community supply` |
| `O` | `Category: Services outside scope of tax` |
| `Z` | `Category: Zero Rated` |
| `__default__` | *(empty)* |

`item_tax_out_of_scope`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `O` | `t` |
| `__default__` | `f` |

## Reading this specification

Selectors are written against local element names, so they match regardless of the namespace prefixes a sender uses. Where several selectors are listed for one field the first that returns a value wins. Fields whose target does not exist in the destination queue's schema are skipped rather than failing the import.

Some values are not read from a single element but computed — dates are normalised to ISO form, totals are aggregated, decimal separators are normalised, and some fields are gated on the document type code. Where that is the case the table names the source element or elements and the note describes what the expression does. The authoritative expression is the one in the extension configuration.

The destination schema for this market is documented in [AP Base Belgium (BE) Extraction Schema](belgium-be-extraction-schema.md).
