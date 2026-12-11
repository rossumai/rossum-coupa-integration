---
title: "Belgium — Peppol BIS 3.0"
---

Belgium is served by UBL 2.1 in the Peppol BIS 3.0 profile. The configuration is selected by the buyer's country identification code, so the same UBL syntax can serve several markets from separate configurations.

## Field mapping

**Trigger condition** — `file_type: xml` and:

```
/*[(local-name()='Invoice' or local-name()='CreditNote') and AccountingCustomerParty/Party/PostalAddress/Country/IdentificationCode='BE']
```

### Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `BE` |  |
| **Invoice Number** (`document_id`) | `/Invoice/ID` | falls back to `/CreditNote/ID` |
| **Document Type** (`document_type`) | `/Invoice/InvoiceTypeCode` | falls back to `/CreditNote/CreditNoteTypeCode`; value translated through a 6-entry code list (see below) |
| **Type of Receipt** (`type_of_receipt`) | `/Invoice/InvoiceTypeCode` | falls back to `/CreditNote/CreditNoteTypeCode` |
| **Invoice Date** (`date_issue`) | `/Invoice/IssueDate` | falls back to `/CreditNote/IssueDate` |
| **Due Date** (`date_due`) | `/Invoice/DueDate` | falls back to `/CreditNote/DueDate` |
| **Description** (`header_description`) | `/Invoice/Note` | falls back to `/CreditNote/Note` |
| **Notes** (`notes_manual`) | `/OrderReference/ID`, `/PaymentTerms/Note`, `/AccountingSupplierParty/Party/Contact/Name` (+5 more) | derived by an XPath expression (1962 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Supplier Name** (`sender_name`) | `/Invoice/AccountingSupplierParty/Party/PartyName/Name` | falls back to `/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyName/Name`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName` |
| **Supplier Address** (`sender_address`) | `/Invoice/AccountingSupplierParty/Party/PostalAddress/StreetName`, `/Invoice/AccountingSupplierParty/Party/PostalAddress/CityName` | derived by an XPath expression (191 characters); falls back to `/CreditNote/AccountingSupplierParty/Party/PostalAddress/StreetName`, `/CreditNote/AccountingSupplierParty/Party/PostalAddress/CityName` (derived by an XPath expression (197 characters)) |
| **Supplier Tax Number** (`sender_tax_id`) | `/Invoice/AccountingSupplierParty/Party/PartyTaxScheme/CompanyID` | falls back to `/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyTaxScheme/CompanyID`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID` |
| **Customer Name** (`recipient_name`) | `/Invoice/AccountingCustomerParty/Party/PartyName/Name` | falls back to `/Invoice/AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName`; falls back to `/CreditNote/AccountingCustomerParty/Party/PartyName/Name`; falls back to `/CreditNote/AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName` |
| **Customer Address** (`recipient_address`) | `/Invoice/AccountingCustomerParty/Party/PostalAddress/StreetName`, `/Invoice/AccountingCustomerParty/Party/PostalAddress/CityName` | derived by an XPath expression (191 characters); falls back to `/CreditNote/AccountingCustomerParty/Party/PostalAddress/StreetName`, `/CreditNote/AccountingCustomerParty/Party/PostalAddress/CityName` (derived by an XPath expression (197 characters)) |
| **Customer Tax Number** (`recipient_tax_id`) | `/Invoice/AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID` | falls back to `/CreditNote/AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID` |
| **IBAN** (`iban`) | `/Invoice/PaymentMeans/PayeeFinancialAccount/ID` | falls back to `/CreditNote/PaymentMeans/PayeeFinancialAccount/ID` |
| **Total Amount** (`amount_total`) | `/Invoice/LegalMonetaryTotal/TaxInclusiveAmount` | falls back to `/CreditNote/LegalMonetaryTotal/TaxInclusiveAmount` |
| **Total Without Tax** (`amount_total_base`) | `/Invoice/LegalMonetaryTotal/TaxExclusiveAmount` | falls back to `/CreditNote/LegalMonetaryTotal/TaxExclusiveAmount` |
| **Tax Amount** (`amount_total_tax`) | `/Invoice/TaxTotal/TaxAmount` | falls back to `/CreditNote/TaxTotal/TaxAmount` |
| **Currency** (`currency`) | `/Invoice/DocumentCurrencyCode` | falls back to `/CreditNote/DocumentCurrencyCode`; lower-cased with `translate()` and matched directly against the schema's currency options; no code list |
| **Original Invoice Number** (`original_document_id`) | `/BillingReference/InvoiceDocumentReference/ID` | derived by an XPath expression (464 characters); only populated when the document type code is one of `81`, `83`, `381`, `384`, `396`, `532` |
| **Original Invoice Date** (`original_date_issue`) | `/BillingReference/InvoiceDocumentReference/IssueDate` | derived by an XPath expression (478 characters); only populated when the document type code is one of `81`, `83`, `381`, `384`, `396`, `532` |
| **Contract Number** (`contract_number`) | `/Invoice/ContractDocumentReference/ID` | falls back to `/CreditNote/ContractDocumentReference/ID` |
| **PO Number** (`order_id`) | `/Invoice/OrderReference/ID` | falls back to `/CreditNote/OrderReference/ID` |
| **Delivery Date** (`delivery_date`) | `/Invoice/TaxPointDate` | falls back to `/CreditNote/TaxPointDate`; falls back to `/Invoice/Delivery/ActualDeliveryDate`; falls back to `/CreditNote/Delivery/ActualDeliveryDate` |
| **Exchange Rate** (`exchange_rate`) | `/Invoice/TaxExchangeRate/CalculationRate` | falls back to `/CreditNote/TaxExchangeRate/CalculationRate` |
| **Credit Reason** (`credit_reason`) | `DiscrepancyResponse/Description` | on `/Invoice` or `/CreditNote`; when the description is empty, the whole `DiscrepancyResponse` text is taken instead; whitespace normalised |
| **Cash Accounting Scheme Reference** (`cash_accounting_scheme_reference`) | `/Invoice/AccountingSupplierParty/Party/PartyTaxScheme/TaxScheme/ID` | falls back to `/CreditNote/AccountingSupplierParty/Party/PartyTaxScheme/TaxScheme/ID` |
| **Payment Order Reference** (`payment_order_reference`) | `/Invoice/PaymentMeans/PaymentID` | falls back to `/CreditNote/PaymentMeans/PaymentID` |
| **Requester Email (XML)** (`requester_email_xml`) | `/Invoice/BuyerReference` | falls back to `/CreditNote/BuyerReference` |
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `/Invoice/LegalMonetaryTotal/PayableRoundingAmount` | falls back to `/CreditNote/LegalMonetaryTotal/PayableRoundingAmount` |

### Charge lines

Repeating node set: `/Invoice/AllowanceCharge`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | literal `InvoiceMiscCharge` |  |
| **Charge Amount** (`charge_amount`) | (computed) | derived by an XPath expression (266 characters); decimal separator normalised |
| **Charge Tax Rate** (`charge_tax_rate`) | `translate(TaxCategory/Percent,',','.')` |  |

### Line items

Repeating node set: `/Invoice/InvoiceLine`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `normalize-space(concat(Item/Name, ' ', Item/Description))` |  |
| **Quantity** (`item_quantity`) | `InvoicedQuantity` | falls back to `CreditedQuantity` |
| **Unit Price Net** (`item_amount_base`) | (computed) | derived by an XPath expression (399 characters); aggregated with `sum()` |
| **Line Total Net** (`item_total_base`) | `LineExtensionAmount` |  |
| **Line Tax Amount** (`item_tax`) | `Item/ClassifiedTaxCategory/TaxAmount` |  |
| **Line Tax Rate** (`item_rate`) | `Item/ClassifiedTaxCategory/Percent` |  |
| **Supplier Part Number** (`item_code`) | `Item/SellersItemIdentification/ID` |  |
| **PO Line Number** (`item_po_line_number`) | `OrderLineReference/LineID` | captured for reference; not used by PO line matching |
| **Tax Exempt** (`item_tax_exempt`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 4-entry code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 2-entry code list (see below) |
| **Tax Description** (`item_tax_description`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 7-entry code list (see below) |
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
