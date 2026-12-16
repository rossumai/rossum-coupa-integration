---
title: "Denmark — OIOUBL 2.1, OIOUBL 3 and Peppol BIS 3.0"
---

Danish suppliers send their e-invoices in three UBL formats, over NemHandel and the Peppol network. One UBL configuration of the **Coupa E-Invoicing** extension reads all three and fills the Danish schema of the **AP Documents - DK** queue:

| Format | Identified by | Status |
|---|---|---|
| **OIOUBL 2.1** (based on UBL 2.0) | `CustomizationID` `OIOUBL-2.1` (also `OIOUBL-2.02`), NES profiles (`urn:www.nesubl.eu:profiles:…`) | in use; end of life 15 November 2026 by NemHandel’s migration plan, which advises receivers to keep accepting it during the transition |
| **OIOUBL 3** (UBL 2.1, based on EN 16931) | `CustomizationID` `urn:fdc:oioubl.dk:trns:billing:invoice:3.0` or `…:creditnote:3.0`, `ProfileID` `urn:fdc:oioubl.dk:bis:…` | voluntary since 15 November 2025, receivers must support it since 15 May 2026 |
| **Peppol BIS Billing 3.0** with the Danish CIUS | the Peppol BIS `CustomizationID`, shared with every Peppol country | what Danish public authorities receive |

Three properties of the configuration shape the mapping:

- **Read as Coupa reads it.** The configuration starts from the Belgian Peppol BIS configuration and follows Coupa’s own Danish e-invoice mapping wherever that differs from Coupa’s Belgian one: the Danish supplier note, the tax numbers, the requester, the FIK payment line and the original invoice of a credit note.
- **All three formats.** Coupa’s Danish mapping reads some values only the way one of the formats writes them (the line tax rate, the tax category, the net total, the due date, FIK). Where that is the case, AP Base reads them the way each format writes them; these deliberate differences are listed below.
- **Credit notes.** A Danish credit note is a UBL `CreditNote` document; its lines are read from `CreditNoteLine`. An OIOUBL 2.1 credit note has no type code: a `CreditNote` root element counts as a credit note.

## Field mapping

**Trigger condition** — `file_type: xml`, a UBL `Invoice` or `CreditNote` root element, and a Danish signal. Like every UBL and CII configuration, it checks the routing signals in order and takes the first one that names a supported country (see *Format coverage* in [AP Base E-invoicing](e-invoicing.md)). Denmark’s signals are:

| Signal | Denmark’s value |
|---|---|
| 1. Profile | `CustomizationID` contains `OIOUBL-2` (OIOUBL 2.x) or `oioubl.dk` (OIOUBL 3); Peppol BIS has no Danish profile |
| 2. Buyer electronic address scheme | buyer `EndpointID/@schemeID` = `0184` (CVR number), `0198` (SE number) or `0096` (P number) |
| 3. Buyer VAT number prefix | buyer `PartyTaxScheme/CompanyID` starts with `DK` |
| 4. Buyer postal country | buyer `PostalAddress/Country/IdentificationCode` = `DK` |

An OIOUBL 2.1 buyer usually has a GLN endpoint (`schemeID` `GLN`, not a Peppol scheme) and often no `PartyTaxScheme`, so its profile decides. A Peppol invoice to a Danish buyer often uses the endpoint scheme `0088` (GLN), which is not country-specific: the `DK` VAT number or the postal country decides then.

There is no CII configuration for Denmark: a Cross Industry Invoice whose first signal names Denmark matches no configuration, and Document Intelligence fails its import in the E-invoicing Inbox (*Unsupported mime-type: text/xml*).

In the paths below, `/Invoice` stands for the root element, `Invoice` or `CreditNote`.

### Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `DK` | the routing key of the E-invoicing Inbox |
| **Invoice Number** (`document_id`) | `/Invoice/ID` |  |
| **Document Type** (`document_type`) | `/Invoice/InvoiceTypeCode` | a `CreditNote` root element counts as `381`; value translated through a code list (see below) |
| **Invoice Date** (`date_issue`) | `/Invoice/IssueDate` |  |
| **Payment Due Date** (`date_due`) | `/Invoice/DueDate` | falls back to `PaymentMeans/PaymentDueDate`: OIOUBL 2.1 (UBL 2.0) has no `DueDate` |
| **Description** (`header_description`) | `/Invoice/Note` |  |
| **Notes** (`notes_manual`) | document type, `OrderReference/ID`, contract, `Note`, `PaymentTerms`, contacts, `PaymentMeans`, tax exemption reasons, line notes | one line, as Coupa writes the supplier note (see *Supplier note* below); handed over to Invoicing as *supplier-note* |
| **Supplier Name** (`sender_name`) | `/Invoice/AccountingSupplierParty/Party/PartyName/Name` | falls back to `PartyLegalEntity/RegistrationName` |
| **Supplier Address** (`sender_address`) | `AccountingSupplierParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | joined as `StreetName BuildingNumber, PostalZone CityName, CountrySubentity, country code`, leaving out empty parts and their separators; whitespace normalised. Supplier matching compares it with the street, city, postal code and state of the supplier addresses in Coupa |
| **Invoice From Address (XML)** (`invoice_from_address_json`) | the supplier’s `PostalAddress`: `StreetName`, `CityName`, `PostalZone`, `Country/IdentificationCode` | a hidden field: the supplier’s address as JSON (street, city, postal code, country code), handed over to Invoicing as *invoice-from-address*; Invoicing uses the supplier address with exactly these parts, or adds one. Written only when it has a street, a city and a postal code and the country code is an ISO 3166-1 alpha-2 code: Invoicing requires them and can’t store an address with another country code; otherwise the field stays empty |
| **Ship From Address (XML)** (`ship_from_address_json`) | the same supplier address | a hidden field: the same JSON, handed over to Invoicing as *ship-from-address*; written under the same conditions |
| **Supplier Tax ID** (`sender_tax_id`) | `AccountingSupplierParty/Party/PartyTaxScheme/CompanyID` | any tax scheme (OIOUBL 2.1 uses `63`, not `VAT`); falls back to `PartyLegalEntity/CompanyID`; spaces removed, as Coupa does |
| **Bill-To Name** (`recipient_name`) | `/Invoice/AccountingCustomerParty/Party/PartyName/Name` | falls back to `PartyLegalEntity/RegistrationName` |
| **Bill-To Address** (`recipient_address`) | `AccountingCustomerParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | joined as for the supplier |
| **Buyer Tax ID** (`recipient_tax_id`) | `AccountingCustomerParty/Party/PartyIdentification/ID[@schemeID='DK:CVR']` | the buyer’s CVR number (OIOUBL 2.1); falls back to `PartyTaxScheme/CompanyID`, then `PartyLegalEntity/CompanyID`, spaces removed, as Coupa does |
| **IBAN** (`iban`) | `/Invoice/PaymentMeans/PayeeFinancialAccount/ID` | often a Danish account number rather than an IBAN |
| **Gross Total** (`amount_total`) | `/Invoice/LegalMonetaryTotal/TaxInclusiveAmount` |  |
| **Net Total** (`amount_total_base`) | `/Invoice/LegalMonetaryTotal/TaxExclusiveAmount` | OIOUBL 2.1: `TaxInclusiveAmount` − `TaxExclusiveAmount`, rounded to cents (see *Differences from Coupa’s mapping*) |
| **Total Tax** (`amount_total_tax`) | `/Invoice/TaxTotal/TaxAmount` |  |
| **Currency** (`currency`) | `/Invoice/DocumentCurrencyCode` | lower-cased with `translate()` and matched directly against the schema’s currency options; no code list |
| **Original Invoice Number** (`original_document_id`) | `BillingReference/InvoiceDocumentReference/ID` | the first referenced invoice; only populated when the document type code is one of `81`, `83`, `381`, `396`, `532` or the root element is `CreditNote` |
| **Original Invoice Date** (`original_date_issue`) | `BillingReference/InvoiceDocumentReference/IssueDate` | as for the original invoice number |
| **Contract Number** (`contract_number`) | `/Invoice/ContractDocumentReference/ID` |  |
| **PO Number** (`order_id`) | `/Invoice/OrderReference/ID` |  |
| **Date of Supply** (`delivery_date`) | `/Invoice/TaxPointDate` | falls back to `Delivery/ActualDeliveryDate` |
| **Service Period Start** (`sp_date_start`) | `/Invoice/InvoicePeriod/StartDate` | the invoice period; handed over to Invoicing as *period-start-date* |
| **Service Period End** (`sp_date_end`) | `/Invoice/InvoicePeriod/EndDate` | the invoice period; handed over to Invoicing as *period-end-date* |
| **Delivery Number** (`delivery_number`) | `/Invoice/DespatchDocumentReference/ID` | the despatch advice reference; handed over to Invoicing as *delivery-number* |
| **Exchange Rate** (`exchange_rate`) | `/Invoice/TaxExchangeRate/CalculationRate` |  |
| **Credit Reason** (`credit_reason`) | `DiscrepancyResponse/Description` | falls back to the whole `DiscrepancyResponse`; whitespace normalised |
| **Cash Accounting Scheme** (`cash_accounting_scheme_reference`) | `AccountingSupplierParty/Party/PartyTaxScheme/TaxScheme/ID` |  |
| **Payment Order Reference** (`payment_order_reference`) | `PaymentMeans/PaymentID`, `InstructionID`, `CreditAccount/AccountID`, `PayeeFinancialAccount/ID` | for FIK (payment means code `93`) the payment line `+71<payment id>+<creditor number><`; otherwise `PaymentID` (see *FIK payment line* below) |
| **Requester Email (XML)** (`requester_email_xml`) | `/Invoice/BuyerReference` | falls back to the buyer contact’s `ElectronicMail`; spaces removed, as Coupa does |
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `/Invoice/LegalMonetaryTotal/PayableRoundingAmount` |  |

Type of Receipt (`type_of_receipt`) is not mapped: Coupa’s Danish mapping does not send it.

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

Selectors below are relative to each selected node. *The line’s VAT tax subtotal* is `TaxTotal/TaxSubtotal` whose tax scheme is `63` (OIOUBL 2.1, *Moms*) or `VAT`: an OIOUBL 2.1 line tax total can also hold excise duties of other schemes.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `Item/Name`, `Item/Description` | the item name followed by its description, unless the description repeats the name |
| **Quantity** (`item_quantity`) | `InvoicedQuantity` | or `CreditedQuantity` on a credit note line |
| **Price** (`item_amount_base`) | (computed) | `LineExtensionAmount` ÷ quantity; with a quantity of zero, the line amount itself |
| **Total** (`item_total_base`) | `LineExtensionAmount` |  |
| **Tax Amount** (`item_tax`) | `TaxTotal/TaxAmount` | the line tax total (OIOUBL 2.1 and 3); falls back to `Item/ClassifiedTaxCategory/TaxAmount`. Peppol BIS lines have neither: the tax is calculated from the rate |
| **Tax Rate** (`item_rate`) | `Item/ClassifiedTaxCategory/Percent` | falls back to the line’s VAT tax subtotal’s `TaxCategory/Percent`, then any line tax subtotal’s (OIOUBL 2.1 has the rate only there) |
| **PO Line Number** (`item_po_line_number`) | `OrderLineReference/LineID` | captured for reference; not used by PO line matching |
| **Supplier Part Number** (`item_code`) | `Item/SellersItemIdentification/ID` |  |
| **Tax Exempt** (`item_tax_exempt`) | `Item/ClassifiedTaxCategory/ID` | falls back to the line’s VAT tax subtotal’s `TaxCategory/ID`; value translated through a code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `Item/ClassifiedTaxCategory/ID` | as for Tax Exempt |
| **Tax Reference** (`item_tax_description`) | the tax category, `TaxScheme/Name` | the text of the tax category (see below) |
| **Tax Out of Scope** (`item_tax_out_of_scope`) | `Item/ClassifiedTaxCategory/ID` | as for Tax Exempt |
| **Service Period Item Start** (`service_period_item_start`) | `InvoicePeriod/StartDate` | the line’s own invoice period; handed over to Invoicing on the invoice line as *period-start-date* |
| **Service Period Item End** (`service_period_item_end`) | `InvoicePeriod/EndDate` | the line’s own invoice period; handed over to Invoicing on the invoice line as *period-end-date* |

### Supplier note

**Notes** (`notes_manual`) is built as Coupa writes the supplier note of a Danish e-invoice, as one line with the parts separated by spaces and Danish labels; the labels are written even when the value after them is empty:

1. the document type in Danish (see the code list below);
2. `Købsordrenummer:` followed by `OrderReference/ID`, and `Kontraktnummer:` with the contract number when there is one;
3. the invoice `Note`; `Betalingsbetingelser:` with the `PaymentTerms/Note`; `Betalingsbeløb:` with the `PaymentTerms/Amount` and its currency;
4. the supplier’s and the buyer’s contact (name, telephone, e-mail) and the buyer’s `PartyIdentification/ID`;
5. the payment means: code, due date, payment note, channel code, payee account and its name;
6. the tax exemption reason code of each tax subtotal, with its taxable amount;
7. the notes of the lines (`Note Line# <line id>: <note>`).

Coupa’s mapping writes the exemption reasons of every tax subtotal and the notes of every line; the configuration’s XPath 1.0 expressions cannot loop, so AP Base writes those of the first 5 tax subtotals and of the first 10 lines.

### FIK payment line

For a FIK payment (*Fælles Indbetalingskort*, payment means code `93`) Coupa writes the payment line as `+<card type><<payment id>+<creditor number><`. The formats carry it differently, and AP Base reads both:

- **OIOUBL 2.1** — `PaymentID` is the card type (`71`, `73`, `75`), `InstructionID` the payment id and `CreditAccount/AccountID` the creditor number: `+71<000000012345678+12345678<`, as in Coupa.
- **Peppol BIS and OIOUBL 3** (Danish CIUS rules DK-R-010/011) — `PaymentID` is `71#<payment id>` and the creditor number is in `PayeeFinancialAccount/ID`. AP Base splits the `PaymentID` at `#` and forms the same line.

Any other payment means: **Payment Order Reference** is the `PaymentID`, as in every UBL configuration.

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

A `CreditNote` root element is read as `381`, so a Danish credit note is always a credit note, including an OIOUBL 2.1 credit note without a type code.

Document type in the supplier note

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `380` | regning |
| `381` | kreditbeløb |
| `393` | Faktoreret faktura |
| `82` | Metered services invoice |
| `80` | Debetnota relateret til varer eller tjenesteydelser |
| `84` | Debetnota relateret til økonomiske justeringer |
| `395` | Forsendelsesfaktura |
| `575` | Forsikringsselskaber fakturerer |
| `623` | Speditørs faktura |
| `780` | Fragtfaktura |
| `383` | Debetnota |
| `386` | Forudbetalingsfaktura |
| `396` | Faktoreret kreditnota |
| `81` | Kreditnota relateret til varer eller tjenesteydelser |
| `83` | Kreditnota relateret til økonomiske justeringer |
| `532` | Speditører kredit |
| `326` | Delregning |
| `384` | Rettelsesfaktura |
| `389` | Autorisation til direkte debitering |
| `875` | Delvis konstruktionsberegning |
| `876` | Delvis endelig konstruktionsberegning |
| `877` | Endelig konstruktionsberegning |
| no type code, or any other | kreditbeløb for a `CreditNote` document, regning otherwise |

Tax categories: OIOUBL 2.1 uses its own codes (`StandardRated`, `ZeroRated`, `ReverseCharge`), OIOUBL 3 and Peppol BIS the EN 16931 codes. AP Base reads both.

`item_tax_exempt`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `ZeroRated` | `t` |
| `Z` | `t` |
| `E` | `t` |
| `G` | `t` |
| `K` | `t` |
| `__default__` | `f` |

Zero-rated lines are tax exempt, as Coupa’s Danish mapping marks `ZeroRated` (and as in the Norwegian configuration for `Z`).

`item_tax_reverse_charge`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `ReverseCharge` | `t` |
| `AE` | `t` |
| `__default__` | `f` |

`item_tax_out_of_scope`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `O` | `t` |
| `__default__` | `f` |

`item_tax_description`

OIOUBL 2.1 codes get the tax scheme’s name (*Moms*) followed by Coupa’s Danish text; EN 16931 codes get the texts of the Belgian configuration. A standard-rated EN line (`S`) gets no text.

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `StandardRated` | Moms Standard Rate |
| `ReverseCharge` | Moms Kategori: Reverse Charge |
| `ZeroRated` | Moms Kategori: Zero Rated |
| `AE` | Category: Reverse Charge |
| `E` | Category: Exempt |
| `Z` | Category: Zero Rated |
| `G` | Category: Free export item, tax not charged |
| `K` | Category: VAT exempt for EEA intra-community supply |
| `O` | Category: Services outside scope of tax |

## Differences from Coupa’s mapping

The configuration was checked by running Coupa’s Danish mapping and the AP Base configuration on the same samples — the official examples of OIOUBL 2.1 (schematron 1.17.2), OIOUBL 3 (package 3.2.4) and the Danish CIUS (1.17.0), and the e2e samples: every value both produce is the same, except where AP Base deliberately differs. Each difference fixes a value that Coupa’s mapping leaves empty or wrong for one of the formats:

- **Line tax rate of Peppol BIS lines** — Coupa’s mapping reads the line rate and tax only from the line’s tax total, which Peppol BIS lines don’t have (its rate is empty, its tax not a number). AP Base reads `Item/ClassifiedTaxCategory/Percent` first, as for every Peppol country.
- **Tax category** — Coupa’s mapping sets the tax description, exempt and reverse-charge flags only when the item has a `ClassifiedTaxCategory`, and only for the OIOUBL 2.x codes. OIOUBL 2.1 lines carry the category only in their tax total; OIOUBL 3 and Peppol BIS use the EN 16931 codes. AP Base reads the category from either place and knows both code lists, so reverse-charge and exempt lines are recognised in every format.
- **Net total of OIOUBL 2.1** — in OIOUBL 2.1, `LegalMonetaryTotal/TaxExclusiveAmount` is the total *tax* amount (schematron rule F-INV127: the sum of the tax subtotals must equal `TaxExclusiveAmount`). Coupa’s mapping sends it as the net. AP Base takes the gross total less that amount for OIOUBL 2.x documents (`CustomizationID` starting with `OIOUBL-2`), and `TaxExclusiveAmount` otherwise.
- **FIK payment line in Peppol BIS and OIOUBL 3** — Coupa applies the OIOUBL 2.1 layout to a `71#…` payment id and gives `+71#<payment id><+<`; AP Base forms the same line as for OIOUBL 2.1 (see *FIK payment line*).
- **Due date** — Coupa’s Danish mapping sends no due date (the payment due date appears only in the supplier note). AP Base reads `DueDate`, as in every UBL configuration, and falls back to `PaymentMeans/PaymentDueDate`, OIOUBL 2.1’s only due date.
- **Payment reference of other payment means** — Coupa sends one only for FIK; AP Base keeps the `PaymentID`, as in every UBL configuration.
- **Supplier note** — the exemption reasons of the first 5 tax subtotals and the notes of the first 10 lines (see *Supplier note*).

## Reading this specification

Selectors are written against local element names, so they match regardless of the namespace prefixes a sender uses. Where several selectors are listed for one field they are tried in order: a path that matches nothing passes on to the next one, but a computed expression (`translate()`, `substring()`, `concat()`) is the field’s value even when it is empty. That is why the Danish fallbacks between values that are cleaned or chosen by format (the tax numbers, the requester, the payment line, the net total) are written inside one expression, and the tax category is read with plain paths. Fields whose target does not exist in the destination queue’s schema are skipped rather than failing the import.

Some values are not read from a single element but computed — the OIOUBL 2.1 net total, the FIK payment line, the addresses joined from their parts or written as JSON, the unit price from the line amount and quantity, negated allowances, and the original invoice gated on the document type code. Where that is the case the table names the source element or elements and the note describes what the expression does. The authoritative expression is the one in the extension configuration.

The Belgian configuration this one was derived from is specified in [Belgium — Peppol BIS 3.0](belgium-peppol-bis-3-0.md). The destination schema for this market is documented in [AP Base Denmark (DK) Extraction Schema](denmark-dk-extraction-schema.md).
