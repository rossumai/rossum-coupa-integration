---
title: "France — Peppol BIS 3.0 and CII"
---

France is served by two configurations, because both syntaxes are in use: UBL 2.1 in the Peppol BIS 3.0 profile, and UN/CEFACT Cross Industry Invoice as used by Factur-X.

The UBL configuration is selected by a buyer country identification code of `FR`. The CII configuration is selected the same way, on a buyer `CountryID` of `FR`.

Both configurations populate the same French schema, which additionally retains the electronic addresses and party identifiers of both trading parties.

## UBL configuration

**Trigger condition** — `file_type: xml` and:

```
/*[(local-name()='Invoice' or local-name()='CreditNote') and AccountingCustomerParty/Party/PostalAddress/Country/IdentificationCode='FR']
```

### UBL — Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `FR` |  |
| **Invoice Number** (`document_id`) | `/Invoice/ID` | falls back to `/CreditNote/ID` |
| **Document Type** (`document_type`) | `/Invoice/InvoiceTypeCode` | falls back to `/CreditNote/CreditNoteTypeCode`; value translated through a 6-entry code list (see below) |
| **Type of Receipt** (`type_of_receipt`) | `/Invoice/InvoiceTypeCode` | falls back to `/CreditNote/CreditNoteTypeCode` |
| **Invoice Date** (`date_issue`) | `/Invoice/IssueDate` | falls back to `/CreditNote/IssueDate` |
| **Due Date** (`date_due`) | `/Invoice/DueDate` | falls back to `/CreditNote/DueDate` |
| **Description** (`header_description`) | `/Invoice/Note` | falls back to `/CreditNote/Note` |
| **Notes** (`notes_manual`) | `/OrderReference/ID`, `/PaymentTerms/Note`, `/AccountingSupplierParty/Party/Contact/Name` (+5 more) | derived by an XPath expression (2166 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Supplier Name** (`sender_name`) | `/Invoice/AccountingSupplierParty/Party/PartyName/Name` | falls back to `/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyName/Name`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName` |
| **Supplier Address** (`sender_address`) | `/Invoice/AccountingSupplierParty/Party/PostalAddress/StreetName`, `/Invoice/AccountingSupplierParty/Party/PostalAddress/CityName` | derived by an XPath expression (191 characters); falls back to `/CreditNote/AccountingSupplierParty/Party/PostalAddress/StreetName`, `/CreditNote/AccountingSupplierParty/Party/PostalAddress/CityName` (derived by an XPath expression (197 characters)) |
| **Supplier Tax Number** (`sender_tax_id`) | `translate(/Invoice/AccountingSupplierParty/Party/PartyTaxScheme/CompanyID,' ','')` | falls back to `translate(/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID,' ','')`; falls back to `translate(/CreditNote/AccountingSupplierParty/Party/PartyTaxScheme/CompanyID,' ','')`; falls back to `translate(/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID,' ','')` |
| **Customer Name** (`recipient_name`) | `/Invoice/AccountingCustomerParty/Party/PartyName/Name` | falls back to `/Invoice/AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName`; falls back to `/CreditNote/AccountingCustomerParty/Party/PartyName/Name`; falls back to `/CreditNote/AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName` |
| **Customer Address** (`recipient_address`) | `/Invoice/AccountingCustomerParty/Party/PostalAddress/StreetName`, `/Invoice/AccountingCustomerParty/Party/PostalAddress/CityName` | derived by an XPath expression (191 characters); falls back to `/CreditNote/AccountingCustomerParty/Party/PostalAddress/StreetName`, `/CreditNote/AccountingCustomerParty/Party/PostalAddress/CityName` (derived by an XPath expression (197 characters)) |
| **Customer Tax Number** (`recipient_tax_id`) | `translate(/Invoice/AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID,' ','')` | falls back to `translate(/CreditNote/AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID,' ','')` |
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
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `/LegalMonetaryTotal/PayableRoundingAmount` | derived by an XPath expression (502 characters) |
| **Supplier Party Identifier** (`sender_party_identifier`) | `translate(/Invoice/AccountingSupplierParty/Party/PartyIdentification/ID[@schemeID='0009'],' ','')` | falls back to `translate(/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID[@schemeID='0002'],' ','')`; falls back to `translate(/CreditNote/AccountingSupplierParty/Party/PartyIdentification/ID[@schemeID='0009'],' ','')`; falls back to `translate(/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID[@schemeID='0002'],' ','')` |
| **Supplier Electronic Address** (`sender_electronic_address`) | `translate(/Invoice/AccountingSupplierParty/Party/EndpointID[@schemeID='0225'],' ','')` | falls back to `translate(/CreditNote/AccountingSupplierParty/Party/EndpointID[@schemeID='0225'],' ','')` |
| **Customer Party Identifier** (`recipient_party_identifier`) | `translate(/Invoice/AccountingCustomerParty/Party/PartyIdentification/ID[@schemeID='0009'],' ','')` | falls back to `translate(/Invoice/AccountingCustomerParty/Party/PartyLegalEntity/CompanyID[@schemeID='0002'],' ','')`; falls back to `translate(/CreditNote/AccountingCustomerParty/Party/PartyIdentification/ID[@schemeID='0009'],' ','')`; falls back to `translate(/CreditNote/AccountingCustomerParty/Party/PartyLegalEntity/CompanyID[@schemeID='0002'],' ','')` |
| **Customer Electronic Address** (`recipient_electronic_address`) | `translate(/Invoice/AccountingCustomerParty/Party/EndpointID[@schemeID='0225'],' ','')` | falls back to `translate(/CreditNote/AccountingCustomerParty/Party/EndpointID[@schemeID='0225'],' ','')` |

### UBL — Charge lines

Repeating node set: `/Invoice/AllowanceCharge`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | literal `InvoiceMiscCharge` |  |
| **Charge Amount** (`charge_amount`) | (computed) | derived by an XPath expression (266 characters); decimal separator normalised |
| **Charge Tax Rate** (`charge_tax_rate`) | `translate(TaxCategory/Percent,',','.')` |  |

### UBL — Line items

Repeating node set: `/Invoice/InvoiceLine`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `Item/Name`, `Item/Description`, `Price/PriceAmount` (+1 more) | derived by an XPath expression (1694 characters); aggregated with `sum()`; decimal separator normalised |
| **Quantity** (`item_quantity`) | `translate(InvoicedQuantity \| CreditedQuantity,',','.')` | whichever of the two the line carries; decimal comma normalised |
| **Unit Price Net** (`item_amount_base`) | `Price/PriceAmount`, `Price/BaseQuantity` | derived by an XPath expression (2287 characters); aggregated with `sum()`; decimal separator normalised |
| **Line Total Net** (`item_total_base`) | `LineExtensionAmount` |  |
| **Line Tax Amount** (`item_tax`) | `translate(Item/ClassifiedTaxCategory/TaxAmount,',','.')` |  |
| **Line Tax Rate** (`item_rate`) | `translate(Item/ClassifiedTaxCategory/Percent,',','.')` |  |
| **Supplier Part Number** (`item_code`) | `Item/SellersItemIdentification/ID` |  |
| **PO Line Number** (`item_po_line_number`) | `OrderLineReference/LineID` | captured for reference; not used by PO line matching |
| **Tax Exempt** (`item_tax_exempt`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 6-entry code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 2-entry code list (see below) |
| **Tax Description** (`item_tax_description`) | `/ClassifiedTaxCategory/TaxExemptionReason`, `/ClassifiedTaxCategory/ID` | derived by an XPath expression (1222 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Tax Out of Scope** (`item_tax_out_of_scope`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 2-entry code list (see below) |
| **Service Period Item Start** (`service_period_item_start`) | `InvoicePeriod/StartDate` |  |
| **Service Period Item End** (`service_period_item_end`) | `InvoicePeriod/EndDate` |  |

### UBL — Code lists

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
| `L` | `t` |
| `M` | `t` |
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

## CII configuration

**Trigger condition** — `file_type: xml` and:

```
/*[local-name()='CrossIndustryInvoice' and SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/PostalTradeAddress/CountryID='FR']
```

### CII — Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `FR` |  |
| **Invoice Number** (`document_id`) | `/CrossIndustryInvoice/ExchangedDocument/ID` |  |
| **Document Type** (`document_type`) | `/CrossIndustryInvoice/ExchangedDocument/TypeCode` | value translated through a 6-entry code list (see below) |
| **Type of Receipt** (`type_of_receipt`) | `/CrossIndustryInvoice/ExchangedDocument/TypeCode` |  |
| **Invoice Date** (`date_issue`) | `/CrossIndustryInvoice/ExchangedDocument/IssueDateTime/DateTimeString` | derived by an XPath expression (1932 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Due Date** (`date_due`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradePaymentTerms/DueDateDateTime/DateTimeString` | derived by an XPath expression (3139 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Description** (`header_description`) | `/CrossIndustryInvoice/ExchangedDocument/IncludedNote/Content` |  |
| **Notes** (`notes_manual`) | `/CrossIndustryInvoice/ExchangedDocument/TypeCode`, `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerOrderReferencedDocument/IssuerAssignedID`, `/CrossIndustryInvoice/ExchangedDocument/IncludedNote/Content` (+7 more) | derived by an XPath expression (2496 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Supplier Name** (`sender_name`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/Name` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/SpecifiedLegalOrganization/TradingBusinessName` |
| **Supplier Address** (`sender_address`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/PostalTradeAddress/LineOne`, `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/PostalTradeAddress/CityName` | derived by an XPath expression (316 characters) |
| **Supplier Tax Number** (`sender_tax_id`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/ID` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/SpecifiedTaxRegistration/ID[@schemeID='VA']`; falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/URIUniversalCommunication/URIID` |
| **Customer Name** (`recipient_name`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/Name` |  |
| **Customer Address** (`recipient_address`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/PostalTradeAddress/LineOne`, `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/PostalTradeAddress/CityName` | derived by an XPath expression (314 characters) |
| **Customer Tax Number** (`recipient_tax_id`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/ID` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/SpecifiedTaxRegistration/ID[@schemeID='VA']`; falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/URIUniversalCommunication/URIID` |
| **IBAN** (`iban`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementPaymentMeans/PayeePartyCreditorFinancialAccount/IBANID` |  |
| **Total Amount** (`amount_total`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementHeaderMonetarySummation/GrandTotalAmount` |  |
| **Total Without Tax** (`amount_total_base`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementHeaderMonetarySummation/TaxBasisTotalAmount` |  |
| **Tax Amount** (`amount_total_tax`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementHeaderMonetarySummation/TaxTotalAmount` |  |
| **Currency** (`currency`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/InvoiceCurrencyCode` | lower-cased with `translate()` and matched directly against the schema's currency options; no code list |
| **Original Invoice Number** (`original_document_id`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/InvoiceReferencedDocument/IssuerAssignedID`, `/CrossIndustryInvoice/ExchangedDocument/TypeCode` | derived by an XPath expression (406 characters); only populated when the document type code is one of `81`, `83`, `381`, `384`, `396`, `532` |
| **Original Invoice Date** (`original_date_issue`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/InvoiceReferencedDocument/FormattedIssueDateTime/DateTimeString`, `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/InvoiceReferencedDocument/IssueDateDateTime/DateTimeString`, `/CrossIndustryInvoice/ExchangedDocument/TypeCode` | derived by an XPath expression (11570 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS`; only populated when the document type code is one of `81`, `83`, `381`, `384`, `396`, `532` |
| **Contract Number** (`contract_number`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/ContractReferencedDocument/IssuerAssignedID` |  |
| **PO Number** (`order_id`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerOrderReferencedDocument/IssuerAssignedID` |  |
| **Delivery Date** (`delivery_date`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeDelivery/ActualDeliverySupplyChainEvent/OccurrenceDateTime/DateTimeString` | derived by an XPath expression (3224 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Exchange Rate** (`exchange_rate`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/TaxApplicableTradeCurrencyExchange/ConversionRate` |  |
| **Credit Reason** (`credit_reason`) | `normalize-space(/CrossIndustryInvoice/ExchangedDocument/IncludedNote[1]/Content)` | only the first element is read |
| **Cash Accounting Scheme Reference** (`cash_accounting_scheme_reference`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/ApplicableTradeTax/TypeCode` |  |
| **Requester Email (XML)** (`requester_email_xml`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/URIUniversalCommunication[URIID/@schemeID='EM']/URIID` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/DefinedTradeContact/EmailURIUniversalCommunication/URIID` |
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementHeaderMonetarySummation/RoundingAmount` |  |
| **Supplier Party Identifier** (`sender_party_identifier`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/GlobalID[@schemeID='0009']` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/SpecifiedLegalOrganization/ID[@schemeID='0002']` |
| **Supplier Electronic Address** (`sender_electronic_address`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/URIUniversalCommunication/URIID[@schemeID='0225']` |  |
| **Customer Party Identifier** (`recipient_party_identifier`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/GlobalID[@schemeID='0009']` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/SpecifiedLegalOrganization/ID[@schemeID='0002']` |
| **Customer Electronic Address** (`recipient_electronic_address`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/URIUniversalCommunication/URIID[@schemeID='0225']` |  |

### CII — Charge lines

Repeating node set: `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeAllowanceCharge`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | literal `InvoiceMiscCharge` |  |
| **Charge Amount** (`charge_amount`) | `ChargeIndicator/Indicator` | derived by an XPath expression (444 characters); decimal separator normalised |
| **Charge Tax Rate** (`charge_tax_rate`) | `translate(CategoryTradeTax/RateApplicablePercent,',','.')` |  |

### CII — Line items

Repeating node set: `/CrossIndustryInvoice/SupplyChainTradeTransaction/IncludedSupplyChainTradeLineItem`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `normalize-space(concat(SpecifiedTradeProduct/Name,' ',SpecifiedTradeProduct/Description))` |  |
| **Quantity** (`item_quantity`) | `SpecifiedLineTradeDelivery/BilledQuantity` |  |
| **Unit Price Net** (`item_amount_base`) | `SpecifiedLineTradeAgreement/NetPriceProductTradePrice/ChargeAmount` |  |
| **Line Total Net** (`item_total_base`) | `SpecifiedLineTradeSettlement/SpecifiedTradeSettlementLineMonetarySummation/LineTotalAmount` |  |
| **Line Tax Rate** (`item_rate`) | `SpecifiedLineTradeSettlement/ApplicableTradeTax/RateApplicablePercent` |  |
| **Supplier Part Number** (`item_code`) | `SpecifiedTradeProduct/SellerAssignedID` |  |
| **PO Line Number** (`item_po_line_number`) | `SpecifiedLineTradeAgreement/BuyerOrderReferencedDocument/LineID` | captured for reference; not used by PO line matching |
| **Tax Exempt** (`item_tax_exempt`) | `SpecifiedLineTradeSettlement/ApplicableTradeTax/CategoryCode` | value translated through a 8-entry code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `SpecifiedLineTradeSettlement/ApplicableTradeTax/CategoryCode` | value translated through a 2-entry code list (see below) |
| **Tax Description** (`item_tax_description`) | `/ApplicableTradeTax/ExemptionReason`, `/ApplicableTradeTax/CategoryCode` | derived by an XPath expression (1135 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Service Period Item Start** (`service_period_item_start`) | `/BillingSpecifiedPeriod/StartDateTime/DateTimeString` | derived by an XPath expression (2136 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Service Period Item End** (`service_period_item_end`) | `/BillingSpecifiedPeriod/EndDateTime/DateTimeString` | derived by an XPath expression (2102 characters); date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |

### CII — Code lists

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
| `L` | `t` |
| `M` | `t` |
| `O` | `t` |
| `Z` | `t` |
| `__default__` | `f` |

`item_tax_reverse_charge`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `AE` | `t` |
| `__default__` | `f` |

## Reading this specification

Selectors are written against local element names, so they match regardless of the namespace prefixes a sender uses. Where several selectors are listed for one field the first that returns a value wins. Fields whose target does not exist in the destination queue's schema are skipped rather than failing the import.

Some values are not read from a single element but computed — dates are normalised to ISO form, totals are aggregated, decimal separators are normalised, and some fields are gated on the document type code. Where that is the case the table names the source element or elements and the note describes what the expression does. The authoritative expression is the one in the extension configuration.

The destination schema for this market is documented in [AP Base France (FR) Extraction Schema](france-fr-extraction-schema.md).
