---
title: "France — Peppol BIS 3.0 and CII"
---

France is served by two configurations, because both syntaxes are in use: UBL 2.1 in the Peppol BIS 3.0 profile, and UN/CEFACT Cross Industry Invoice as used by Factur-X.

Each configuration is selected by the routing signals of its syntax (see its trigger condition below).

Both configurations populate the same French schema, which additionally retains the electronic addresses and party identifiers of both trading parties.

## UBL configuration

**Trigger condition** — `file_type: xml`, a UBL `Invoice` or `CreditNote` root element, and a French signal. Like every UBL and CII configuration, it checks the routing signals in order and takes the first one that names a supported country (see *Format coverage* in [AP Base E-invoicing](e-invoicing.md)). The signals are:

| Signal | Value |
|---|---|
| 1. Profile | none of France’s own; a document whose profile (`CustomizationID`) names another country — `xrechnung` (Germany), `CIUS-RO` (Romania), `mfin.gov.rs` (Serbia), `OIOUBL-2` or `oioubl.dk` (Denmark), `@ae-` (United Arab Emirates) — goes to that country |
| 2. Buyer electronic address scheme | buyer `AccountingCustomerParty/Party/EndpointID/@schemeID` = `0009`, `0002`, `0225` or `9957` |
| 3. Buyer VAT number prefix | buyer `PartyTaxScheme/CompanyID` (tax scheme `VAT`) starts with `FR` |
| 4. Buyer postal country | buyer `PostalAddress/Country/IdentificationCode` = `FR` |

### UBL — Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `FR` |  |
| **Invoice Number** (`document_id`) | `/Invoice/ID` | falls back to `/CreditNote/ID` |
| **Document Type** (`document_type`) | `/Invoice/InvoiceTypeCode` | a `CreditNote` root element counts as `381` (a credit note), whatever its `CreditNoteTypeCode`; value translated through a 6-entry code list (see below) |
| **Type of Receipt** (`type_of_receipt`) | `/Invoice/InvoiceTypeCode` | falls back to `/CreditNote/CreditNoteTypeCode` |
| **Invoice Date** (`date_issue`) | `/Invoice/IssueDate` | falls back to `/CreditNote/IssueDate` |
| **Payment Due Date** (`date_due`) | `/Invoice/DueDate` | falls back to `/CreditNote/DueDate`, then to `PaymentMeans/PaymentDueDate` on `/Invoice` or `/CreditNote` (where a credit note carries its due date) |
| **Description** (`header_description`) | `/Invoice/Note` | falls back to `/CreditNote/Note` |
| **Notes** (`notes_manual`) | document type, `OrderReference/ID`, `Note`, `PaymentTerms/Note`, the supplier’s `Contact`, `PaymentMeans/PayeeFinancialAccount`, `LegalMonetaryTotal/PrepaidAmount` | the document type’s label in French (e.g. `Facture` for `380`, `Avoir` for `381`), then `PO Number:` and `OrderReference/ID`, the `Note`, `PaymentTerms/Note`, `Contact (if present on invoice):` with the supplier contact’s `Name`, `Telephone` and `ElectronicMail`, `Payment (if present on invoice):` with `PaymentMeans/PayeeFinancialAccount/ID` and `Name`, and `Prepaid Amount:` with the prepaid amount when there is one, separated by spaces, on one line; handed over to Invoicing as *supplier-note* |
| **Supplier Name** (`sender_name`) | `/Invoice/AccountingSupplierParty/Party/PartyName/Name` | falls back to `/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyName/Name`; falls back to `/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName` |
| **Supplier Address** (`sender_address`) | `AccountingSupplierParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | on `/Invoice` or `/CreditNote`; joined as *street building, postal code city, state, country code*; empty parts and their separators are left out; whitespace normalised. Supplier matching searches this text too |
| **Invoice From Address (XML)** (`invoice_from_address_json`) | `AccountingSupplierParty/Party/PostalAddress`: `StreetName`, `CityName`, `PostalZone`, `Country/IdentificationCode` | on `/Invoice` or `/CreditNote`; hidden; the address as JSON (`street1`, `city`, `postal-code`, `country` code), handed over to Invoicing as *invoice-from-address*. Filled only when all four parts are present and the country code is an ISO 3166-1 code (Invoicing requires them), otherwise left empty; Invoicing uses the supplier address with exactly these parts, or adds one |
| **Ship From Address (XML)** (`ship_from_address_json`) | the same address as **Invoice From Address (XML)** | hidden; handed over to Invoicing as *ship-from-address*, under the same conditions |
| **Supplier Tax ID** (`sender_tax_id`) | `translate(/Invoice/AccountingSupplierParty/Party/PartyTaxScheme/CompanyID,' ','')` | falls back to `translate(/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID,' ','')`; falls back to `translate(/CreditNote/AccountingSupplierParty/Party/PartyTaxScheme/CompanyID,' ','')`; falls back to `translate(/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID,' ','')` |
| **Bill-To Name** (`recipient_name`) | `/Invoice/AccountingCustomerParty/Party/PartyName/Name` | falls back to `/Invoice/AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName`; falls back to `/CreditNote/AccountingCustomerParty/Party/PartyName/Name`; falls back to `/CreditNote/AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName` |
| **Bill-To Address** (`recipient_address`) | `AccountingCustomerParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | on `/Invoice` or `/CreditNote`; joined as for the supplier |
| **Buyer Tax ID** (`recipient_tax_id`) | `translate(/Invoice/AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID,' ','')` | falls back to `translate(/CreditNote/AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID,' ','')` |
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
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `/Invoice/LegalMonetaryTotal/PayableRoundingAmount` | on `/Invoice` or `/CreditNote`; only populated when the element is present and not zero |
| **Supplier Party Identifier** (`sender_party_identifier`) | `translate(/Invoice/AccountingSupplierParty/Party/PartyIdentification/ID[@schemeID='0009'],' ','')` | falls back to `translate(/Invoice/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID[@schemeID='0002'],' ','')`; falls back to `translate(/CreditNote/AccountingSupplierParty/Party/PartyIdentification/ID[@schemeID='0009'],' ','')`; falls back to `translate(/CreditNote/AccountingSupplierParty/Party/PartyLegalEntity/CompanyID[@schemeID='0002'],' ','')` |
| **Supplier Electronic Address** (`sender_electronic_address`) | `translate(/Invoice/AccountingSupplierParty/Party/EndpointID[@schemeID='0225'],' ','')` | falls back to `translate(/CreditNote/AccountingSupplierParty/Party/EndpointID[@schemeID='0225'],' ','')` |
| **Bill-To Party Identifier** (`recipient_party_identifier`) | `translate(/Invoice/AccountingCustomerParty/Party/PartyIdentification/ID[@schemeID='0009'],' ','')` | falls back to `translate(/Invoice/AccountingCustomerParty/Party/PartyLegalEntity/CompanyID[@schemeID='0002'],' ','')`; falls back to `translate(/CreditNote/AccountingCustomerParty/Party/PartyIdentification/ID[@schemeID='0009'],' ','')`; falls back to `translate(/CreditNote/AccountingCustomerParty/Party/PartyLegalEntity/CompanyID[@schemeID='0002'],' ','')` |
| **Bill-To Electronic Address** (`recipient_electronic_address`) | `translate(/Invoice/AccountingCustomerParty/Party/EndpointID[@schemeID='0225'],' ','')` | falls back to `translate(/CreditNote/AccountingCustomerParty/Party/EndpointID[@schemeID='0225'],' ','')` |

### UBL — Charge lines

Repeating node set: `/Invoice/AllowanceCharge`, or `/CreditNote/AllowanceCharge` on a credit note

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | literal `InvoiceMiscCharge` |  |
| **Charge Amount** (`charge_amount`) | `Amount` | negated when `ChargeIndicator` is `false` (an allowance); decimal separator normalised; empty without an amount |
| **Charge Tax Rate** (`charge_tax_rate`) | `translate(TaxCategory/Percent,',','.')` |  |

### UBL — Line items

Repeating node set: `/Invoice/InvoiceLine`, or `/CreditNote/CreditNoteLine` on a credit note

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `Item/Name`, `Item/Description` | the item name followed by its description; when the line has allowances or charges, ` - Net Amount: ` and the unit price before them (`Price/PriceAmount` ÷ `Price/BaseQuantity`) are added |
| **Quantity** (`item_quantity`) | `translate(InvoicedQuantity \| CreditedQuantity,',','.')` | whichever of the two the line carries; decimal comma normalised |
| **Price** (`item_amount_base`) | `Price/PriceAmount`, `Price/BaseQuantity`, the line’s `AllowanceCharge` | the unit price (`PriceAmount` ÷ `BaseQuantity`, which defaults to 1) plus the line’s charges less its allowances divided by the quantity; decimal separator normalised; empty without a `PriceAmount` |
| **Total** (`item_total_base`) | `LineExtensionAmount` |  |
| **Tax Amount** (`item_tax`) | `translate(Item/ClassifiedTaxCategory/TaxAmount,',','.')` |  |
| **Tax Rate** (`item_rate`) | `translate(Item/ClassifiedTaxCategory/Percent,',','.')` |  |
| **Supplier Part Number** (`item_code`) | `Item/SellersItemIdentification/ID` |  |
| **PO Line Number** (`item_po_line_number`) | `OrderLineReference/LineID` | captured for reference; not used by PO line matching |
| **Tax Exempt** (`item_tax_exempt`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 6-entry code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `Item/ClassifiedTaxCategory/ID` | value translated through a 2-entry code list (see below) |
| **Tax Reference** (`item_tax_description`) | `Item/ClassifiedTaxCategory/TaxExemptionReason`, `Item/ClassifiedTaxCategory/ID` | the exemption reason followed by the text of the tax category (in English, e.g. `Category: Reverse Charge` for `AE`; `S` adds none); empty for a category other than `S`, `AE`, `E`, `Z`, `G`, `O`, `K`, `L`, `M` |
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

**Trigger condition** — `file_type: xml`, a `CrossIndustryInvoice` root element, and a French signal. Like every UBL and CII configuration, it checks the routing signals in order and takes the first one that names a supported country (see *Format coverage* in [AP Base E-invoicing](e-invoicing.md)). The signals are:

| Signal | Value |
|---|---|
| 1. Profile | none of France’s own; a document whose guideline ID (`ExchangedDocumentContext/GuidelineSpecifiedDocumentContextParameter/ID`) names another country — `xrechnung` (Germany), `CIUS-RO` (Romania), `mfin.gov.rs` (Serbia), `OIOUBL-2` or `oioubl.dk` (Denmark), `@ae-` (United Arab Emirates) — goes to that country |
| 2. Buyer electronic address scheme | `ApplicableHeaderTradeAgreement/BuyerTradeParty/URIUniversalCommunication/URIID/@schemeID` = `0009`, `0002`, `0225` or `9957` |
| 3. Buyer VAT number prefix | buyer `SpecifiedTaxRegistration/ID` (scheme `VA`) starts with `FR` |
| 4. Buyer postal country | buyer `PostalTradeAddress/CountryID` = `FR` |

### CII — Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `FR` |  |
| **Invoice Number** (`document_id`) | `/CrossIndustryInvoice/ExchangedDocument/ID` |  |
| **Document Type** (`document_type`) | `/CrossIndustryInvoice/ExchangedDocument/TypeCode` | value translated through a 6-entry code list (see below) |
| **Type of Receipt** (`type_of_receipt`) | `/CrossIndustryInvoice/ExchangedDocument/TypeCode` |  |
| **Invoice Date** (`date_issue`) | `/CrossIndustryInvoice/ExchangedDocument/IssueDateTime/DateTimeString` | date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Payment Due Date** (`date_due`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradePaymentTerms/DueDateDateTime/DateTimeString` | date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Description** (`header_description`) | `/CrossIndustryInvoice/ExchangedDocument/IncludedNote/Content` |  |
| **Notes** (`notes_manual`) | document type, `BuyerOrderReferencedDocument/IssuerAssignedID`, `IncludedNote/Content`, `SpecifiedTradePaymentTerms/Description`, the seller’s `DefinedTradeContact`, `PayeePartyCreditorFinancialAccount`, `TotalPrepaidAmount` | the document type’s label in French (e.g. `Facture` for `380`, `Avoir` for `381`), then `PO Number:` and the order reference, the note, the payment terms, `Contact (if present on invoice):` with the seller contact’s name, telephone and email, `Payment (if present on invoice):` with the IBAN and account name, and `Prepaid Amount:` with the prepaid amount when there is one, separated by spaces, on one line; handed over to Invoicing as *supplier-note* |
| **Supplier Name** (`sender_name`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/Name` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/SpecifiedLegalOrganization/TradingBusinessName` |
| **Supplier Address** (`sender_address`) | `ApplicableHeaderTradeAgreement/SellerTradeParty/PostalTradeAddress`: `LineOne`, `PostcodeCode`, `CityName`, `CountryID` | joined as *street, postal code city, country code*; empty parts and their separators are left out; whitespace normalised. Supplier matching searches this text too |
| **Invoice From Address (XML)** (`invoice_from_address_json`) | `ApplicableHeaderTradeAgreement/SellerTradeParty/PostalTradeAddress`: `LineOne`, `CityName`, `PostcodeCode`, `CountryID` | hidden; the address as JSON (`street1`, `city`, `postal-code`, `country` code), handed over to Invoicing as *invoice-from-address*. Filled only when all four parts are present and the country code is an ISO 3166-1 code (Invoicing requires them), otherwise left empty; Invoicing uses the supplier address with exactly these parts, or adds one |
| **Ship From Address (XML)** (`ship_from_address_json`) | the same address as **Invoice From Address (XML)** | hidden; handed over to Invoicing as *ship-from-address*, under the same conditions |
| **Supplier Tax ID** (`sender_tax_id`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/ID` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/SpecifiedTaxRegistration/ID[@schemeID='VA']`; falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/URIUniversalCommunication/URIID` |
| **Bill-To Name** (`recipient_name`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/Name` |  |
| **Bill-To Address** (`recipient_address`) | `ApplicableHeaderTradeAgreement/BuyerTradeParty/PostalTradeAddress`: `LineOne`, `PostcodeCode`, `CityName`, `CountryID` | joined as for the supplier |
| **Buyer Tax ID** (`recipient_tax_id`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/ID` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/SpecifiedTaxRegistration/ID[@schemeID='VA']`; falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/URIUniversalCommunication/URIID` |
| **IBAN** (`iban`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementPaymentMeans/PayeePartyCreditorFinancialAccount/IBANID` |  |
| **Gross Total** (`amount_total`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementHeaderMonetarySummation/GrandTotalAmount` |  |
| **Net Total** (`amount_total_base`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementHeaderMonetarySummation/TaxBasisTotalAmount` |  |
| **Total Tax** (`amount_total_tax`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementHeaderMonetarySummation/TaxTotalAmount` |  |
| **Currency** (`currency`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/InvoiceCurrencyCode` | lower-cased with `translate()` and matched directly against the schema's currency options; no code list |
| **Original Invoice Number** (`original_document_id`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/InvoiceReferencedDocument/IssuerAssignedID` | only populated when the document type code (`ExchangedDocument/TypeCode`) is one of `81`, `83`, `381`, `384`, `396`, `532` |
| **Original Invoice Date** (`original_date_issue`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/InvoiceReferencedDocument/FormattedIssueDateTime/DateTimeString`, or `IssueDateDateTime/DateTimeString` | date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS`; only populated when the document type code is one of `81`, `83`, `381`, `384`, `396`, `532` |
| **Contract Number** (`contract_number`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/ContractReferencedDocument/IssuerAssignedID` |  |
| **PO Number** (`order_id`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerOrderReferencedDocument/IssuerAssignedID` |  |
| **Date of Supply** (`delivery_date`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeDelivery/ActualDeliverySupplyChainEvent/OccurrenceDateTime/DateTimeString` | date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Service Period Start** (`sp_date_start`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/BillingSpecifiedPeriod/StartDateTime/DateTimeString` | date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS`; the start of the header service period, handed over to Invoicing as *period-start-date* |
| **Service Period End** (`sp_date_end`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/BillingSpecifiedPeriod/EndDateTime/DateTimeString` | date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS`; the end of the header service period, handed over to Invoicing as *period-end-date* |
| **Delivery Number** (`delivery_number`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeDelivery/DespatchAdviceReferencedDocument/IssuerAssignedID` | the despatch advice reference (BT-16), handed over to Invoicing as *delivery-number* |
| **Exchange Rate** (`exchange_rate`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/TaxApplicableTradeCurrencyExchange/ConversionRate` |  |
| **Credit Reason** (`credit_reason`) | `normalize-space(/CrossIndustryInvoice/ExchangedDocument/IncludedNote[1]/Content)` | only the first element is read |
| **Cash Accounting Scheme** (`cash_accounting_scheme_reference`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/ApplicableTradeTax/TypeCode` |  |
| **Requester Email (XML)** (`requester_email_xml`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/URIUniversalCommunication[URIID/@schemeID='EM']/URIID` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/DefinedTradeContact/EmailURIUniversalCommunication/URIID` |
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeSettlementHeaderMonetarySummation/RoundingAmount` |  |
| **Supplier Party Identifier** (`sender_party_identifier`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/GlobalID[@schemeID='0009']` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/SpecifiedLegalOrganization/ID[@schemeID='0002']` |
| **Supplier Electronic Address** (`sender_electronic_address`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/SellerTradeParty/URIUniversalCommunication/URIID[@schemeID='0225']` |  |
| **Bill-To Party Identifier** (`recipient_party_identifier`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/GlobalID[@schemeID='0009']` | falls back to `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/SpecifiedLegalOrganization/ID[@schemeID='0002']` |
| **Bill-To Electronic Address** (`recipient_electronic_address`) | `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeAgreement/BuyerTradeParty/URIUniversalCommunication/URIID[@schemeID='0225']` |  |

### CII — Charge lines

Repeating node set: `/CrossIndustryInvoice/SupplyChainTradeTransaction/ApplicableHeaderTradeSettlement/SpecifiedTradeAllowanceCharge`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | literal `InvoiceMiscCharge` |  |
| **Charge Amount** (`charge_amount`) | `ActualAmount` | negated for an allowance (`ChargeIndicator/Indicator` `false`); decimal separator normalised; empty without an amount |
| **Charge Tax Rate** (`charge_tax_rate`) | `translate(CategoryTradeTax/RateApplicablePercent,',','.')` |  |

### CII — Line items

Repeating node set: `/CrossIndustryInvoice/SupplyChainTradeTransaction/IncludedSupplyChainTradeLineItem`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `normalize-space(concat(SpecifiedTradeProduct/Name,' ',SpecifiedTradeProduct/Description))` |  |
| **Quantity** (`item_quantity`) | `SpecifiedLineTradeDelivery/BilledQuantity` |  |
| **Price** (`item_amount_base`) | `SpecifiedLineTradeSettlement/SpecifiedTradeSettlementLineMonetarySummation/LineTotalAmount`, `SpecifiedLineTradeDelivery/BilledQuantity` | the line total divided by the billed quantity, so the line’s allowances and charges count once; empty when the quantity is missing or zero; decimal separator normalised |
| **Total** (`item_total_base`) | `SpecifiedLineTradeSettlement/SpecifiedTradeSettlementLineMonetarySummation/LineTotalAmount` |  |
| **Tax Rate** (`item_rate`) | `SpecifiedLineTradeSettlement/ApplicableTradeTax/RateApplicablePercent` |  |
| **Supplier Part Number** (`item_code`) | `SpecifiedTradeProduct/SellerAssignedID` |  |
| **PO Line Number** (`item_po_line_number`) | `SpecifiedLineTradeAgreement/BuyerOrderReferencedDocument/LineID` | captured for reference; not used by PO line matching |
| **Tax Exempt** (`item_tax_exempt`) | `SpecifiedLineTradeSettlement/ApplicableTradeTax/CategoryCode` | value translated through a 8-entry code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `SpecifiedLineTradeSettlement/ApplicableTradeTax/CategoryCode` | value translated through a 2-entry code list (see below) |
| **Tax Reference** (`item_tax_description`) | `SpecifiedLineTradeSettlement/ApplicableTradeTax/ExemptionReason`, `SpecifiedLineTradeSettlement/ApplicableTradeTax/CategoryCode` | the exemption reason followed by the text of the tax category (in French, e.g. `Catégorie: Autoliquidation` for `AE`; `S` adds none); empty for a category other than `S`, `AE`, `E`, `Z`, `G`, `O`, `K`, `L`, `M` |
| **Service Period Item Start** (`service_period_item_start`) | `SpecifiedLineTradeSettlement/BillingSpecifiedPeriod/StartDateTime/DateTimeString` | date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |
| **Service Period Item End** (`service_period_item_end`) | `SpecifiedLineTradeSettlement/BillingSpecifiedPeriod/EndDateTime/DateTimeString` | date normalised to ISO form, accepting both `YYYYMMDD` and `YYYYMMDDHHMMSS` |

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
