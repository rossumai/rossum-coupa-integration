---
title: "United Arab Emirates — PINT AE"
---

Suppliers in the United Arab Emirates send their e-invoices in **PINT AE**, the UAE specialisation of the Peppol International invoice (PINT), in the UBL 2.1 syntax, over the UAE’s Peppol-based e-invoicing network. One UBL configuration of the **Coupa E-Invoicing** extension reads them and fills the UAE schema of the **AP Documents - AE** queue. The configuration follows PINT AE version 1.0.4.

| Document | Identified by |
|---|---|
| Invoice (type codes `380`, `480`) and credit note (`381`, `81`) | `CustomizationID` `urn:peppol:pint:billing-1@ae-1`, `ProfileID` `urn:peppol:bis:billing` |
| Self-billing invoice (`389`) and self-billing credit note (`261`) | `CustomizationID` `urn:peppol:pint:selfbilling-1@ae-1`, `ProfileID` `urn:peppol:bis:selfbilling` |

Three properties of the configuration shape the mapping:

- **Read as Coupa reads it.** Coupa’s own UAE e-invoice mapping is based on its Serbian one; so is this configuration, which starts from the Serbian configuration and follows Coupa’s UAE mapping wherever that differs from Coupa’s Serbian one: English document type labels, the tax exemption reason codes in the supplier note, the credit reason, the line tax, the tax category and the line service period.
- **Amounts in the invoice’s currency.** An invoice that is not in AED also states its tax in AED (in a second tax total and in each line’s VAT amount). The configuration reads the amounts in the invoice’s own currency; the exchange rate is kept as **Exchange Rate**.
- **Credit notes.** A PINT AE credit note, including a self-billing one, is a UBL `CreditNote` document; its lines are read from `CreditNoteLine`. When it references several invoices, the first one is read.

## Field mapping

**Trigger condition** — `file_type: xml`, a UBL `Invoice` or `CreditNote` root element, and a UAE signal. Like every UBL and CII configuration, it checks the routing signals in order and takes the first one that names a supported country (see *Format coverage* in [AP Base E-invoicing](e-invoicing.md)). The UAE’s signals are:

| Signal | The UAE’s value |
|---|---|
| 1. Profile | `CustomizationID` contains `@ae-`, as both PINT AE profile identifiers do |
| 2. Buyer electronic address scheme | buyer `EndpointID/@schemeID` = `0235` (UAE Tax Identification Number) |
| 3. Buyer VAT number | buyer `PartyTaxScheme/CompanyID` (tax scheme `VAT`) is a UAE Tax Registration Number: 15 digits, starting with `1` and ending with `03`. A TRN has no country prefix, so the number’s form identifies it |
| 4. Buyer postal country | buyer `PostalAddress/Country/IdentificationCode` = `AE` |

The VAT number test is strict (exactly 15 digits, nothing else), so a European VAT number never matches it; a number that fails it passes on to the postal country.

There is no CII configuration for the UAE: a Cross Industry Invoice whose first signal names the UAE matches no configuration, and Document Intelligence fails its import in the E-invoicing Inbox (*Unsupported mime-type: text/xml*).

In the paths below, `/Invoice` stands for the root element, `Invoice` or `CreditNote`.

### Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `AE` | the routing key of the E-invoicing Inbox |
| **Invoice Number** (`document_id`) | `/Invoice/ID` |  |
| **Document Type** (`document_type`) | `/Invoice/InvoiceTypeCode` | a `CreditNote` root element counts as `381`; value translated through a code list (see below) |
| **Invoice Date** (`date_issue`) | `/Invoice/IssueDate` |  |
| **Payment Due Date** (`date_due`) | `/Invoice/DueDate` | falls back to `PaymentMeans/PaymentDueDate`, the due date of a UBL credit note (and of an invoice without `DueDate`) |
| **Description** (`header_description`) | `/Invoice/Note` |  |
| **Notes** (`notes_manual`) | document type, `OrderReference/ID`, `Note`, `PaymentTerms/Note`, the supplier’s `Contact`, `PaymentMeans/PayeeFinancialAccount`, tax exemption reason codes | one line, the parts separated by spaces, as Coupa writes the supplier note (see *Supplier note* below); handed over to Invoicing as *supplier-note* |
| **Supplier Name** (`sender_name`) | `/Invoice/AccountingSupplierParty/Party/PartyName/Name` | falls back to `PartyLegalEntity/RegistrationName` |
| **Supplier Address** (`sender_address`) | `AccountingSupplierParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | joined as `StreetName BuildingNumber, PostalZone CityName, CountrySubentity, country code`, leaving out empty parts and their separators; whitespace normalised. Supplier matching compares it with the street, city, postal code and state of the supplier addresses in Coupa |
| **Invoice From Address (XML)** (`invoice_from_address_json`) | the supplier’s `PostalAddress`: `StreetName`, `CityName`, `PostalZone`, `CountrySubentity`, `Country/IdentificationCode` | a hidden field: the supplier’s address as JSON (street, city, postal code, state (the emirate), country code), handed over to Invoicing as *invoice-from-address*; Invoicing uses the supplier address with exactly these parts, or adds one. Written only when it has a street, a city and a postal code and the country code is an ISO 3166-1 alpha-2 code: Invoicing requires them and can’t store an address with another country code. When the city is there, AP Base fills a missing street with `unknown` and a missing postal code with `00000`, as Coupa’s own mapping for the format does; **Supplier Address** keeps the address as the e-invoice gives it |
| **Ship From Address (XML)** (`ship_from_address_json`) | the same supplier address, without `CountrySubentity` | a hidden field: the same JSON without the state, handed over to Invoicing as *ship-from-address*; written under the same conditions |
| **Supplier Tax ID** (`sender_tax_id`) | `AccountingSupplierParty/Party/PartyTaxScheme/CompanyID` | the supplier’s TRN; spaces removed; falls back to `PartyLegalEntity/CompanyID` |
| **Bill-To Name** (`recipient_name`) | `/Invoice/AccountingCustomerParty/Party/PartyName/Name` | falls back to `PartyLegalEntity/RegistrationName` |
| **Bill-To Address** (`recipient_address`) | `AccountingCustomerParty/Party/PostalAddress`: `StreetName`, `BuildingNumber`, `PostalZone`, `CityName`, `CountrySubentity`, `Country/IdentificationCode` | joined as for the supplier |
| **Buyer Tax ID** (`recipient_tax_id`) | `AccountingCustomerParty/Party/PartyTaxScheme[TaxScheme/ID='VAT']/CompanyID` | the buyer’s TRN; spaces removed |
| **IBAN** (`iban`) | `/Invoice/PaymentMeans/PayeeFinancialAccount/ID` |  |
| **Gross Total** (`amount_total`) | `/Invoice/LegalMonetaryTotal/TaxInclusiveAmount` |  |
| **Net Total** (`amount_total_base`) | `/Invoice/LegalMonetaryTotal/TaxExclusiveAmount` |  |
| **Total Tax** (`amount_total_tax`) | `/Invoice/TaxTotal/TaxAmount` in the invoice’s currency | the tax total whose `@currencyID` is the `DocumentCurrencyCode`; falls back to the first tax total (see *Differences from Coupa’s mapping*) |
| **Currency** (`currency`) | `/Invoice/DocumentCurrencyCode` | lower-cased with `translate()` and matched directly against the schema’s currency options; no code list |
| **Original Invoice Number** (`original_document_id`) | `BillingReference/InvoiceDocumentReference/ID` | the first referenced invoice; only populated when the document type code is `81` or `381`, or the root element is `CreditNote` |
| **Original Invoice Date** (`original_date_issue`) | `BillingReference/InvoiceDocumentReference/IssueDate` | as for the original invoice number |
| **Contract Number** (`contract_number`) | `/Invoice/ContractDocumentReference/ID` |  |
| **PO Number** (`order_id`) | `/Invoice/OrderReference/ID` |  |
| **Date of Supply** (`delivery_date`) | `/Invoice/TaxPointDate` | falls back to `/Invoice/Delivery/ActualDeliveryDate` |
| **Service Period Start** (`sp_date_start`) | `/Invoice/InvoicePeriod/StartDate` | the invoice period; handed over to Invoicing as *period-start-date* |
| **Service Period End** (`sp_date_end`) | `/Invoice/InvoicePeriod/EndDate` | the invoice period; handed over to Invoicing as *period-end-date* |
| **Delivery Number** (`delivery_number`) | `/Invoice/DespatchDocumentReference/ID` | the despatch advice reference; handed over to Invoicing as *delivery-number* |
| **Exchange Rate** (`exchange_rate`) | `/Invoice/TaxExchangeRate/CalculationRate` | PINT AE requires it on an invoice that is not in AED |
| **Credit Reason** (`credit_reason`) | `DiscrepancyResponse/Description` | falls back to the `DiscrepancyResponse/ResponseCode` (the credit note reason code), then to the whole `DiscrepancyResponse`; whitespace normalised |
| **Cash Accounting Scheme** (`cash_accounting_scheme_reference`) | `AccountingSupplierParty/Party/PartyTaxScheme/TaxScheme/ID` |  |
| **Payment Order Reference** (`payment_order_reference`) | `/Invoice/PaymentMeans/PaymentID` | the payment reference |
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

Selectors below are relative to each selected node. *The line’s tax category* is the line tax subtotal’s `TaxTotal/TaxSubtotal/TaxCategory/ID` when present, otherwise `Item/ClassifiedTaxCategory/ID`, as in Coupa’s UAE mapping.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `Item/Name`, `Item/Description` | the item name followed by its description, unless the description repeats the name (see *Differences from Coupa’s mapping*) |
| **Quantity** (`item_quantity`) | `InvoicedQuantity` | or `CreditedQuantity` on a credit note line; decimal separator normalised |
| **Price** (`item_amount_base`) | (computed) | `LineExtensionAmount` ÷ quantity; with a quantity of zero, the line amount itself |
| **Total** (`item_total_base`) | `LineExtensionAmount` |  |
| **Tax Amount** (`item_tax`) | `ItemPriceExtension/TaxTotal/TaxAmount` | the line’s VAT amount, only when its `@currencyID` is the invoice’s currency; falls back to `Item/ClassifiedTaxCategory/TaxAmount`. Otherwise the tax is calculated from the rate |
| **Tax Rate** (`item_rate`) | `Item/ClassifiedTaxCategory/Percent` | decimal separator normalised |
| **PO Line Number** (`item_po_line_number`) | `OrderLineReference/LineID` | captured for reference; not used by PO line matching |
| **Supplier Part Number** (`item_code`) | `Item/SellersItemIdentification/ID` |  |
| **Tax Exempt** (`item_tax_exempt`) | the line’s tax category | value translated through a code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | the line’s tax category | value translated through a code list (see below) |
| **Tax Reference** (`item_tax_description`) | `Item/ClassifiedTaxCategory/TaxExemptionReason`, the line’s tax category | the exemption reason followed by the text of the tax category (see below) |
| **Tax Out of Scope** (`item_tax_out_of_scope`) | the line’s tax category | value translated through a code list (see below) |
| **Service Period Item Start** (`service_period_item_start`) | `InvoicePeriod/StartDate` | the line’s own invoice period; handed over to Invoicing on the invoice line as *period-start-date* |
| **Service Period Item End** (`service_period_item_end`) | `InvoicePeriod/EndDate` | the line’s own invoice period; handed over to Invoicing on the invoice line as *period-end-date* |

### Supplier note

**Notes** (`notes_manual`) is built as Coupa writes the supplier note of a UAE e-invoice, as one line with the parts separated by spaces; the PO number, contact and payment labels are written even when the value after them is empty:

1. the document type in English (see the code list below);
2. `PO Number:` followed by `OrderReference/ID`;
3. the invoice `Note` and the `PaymentTerms/Note`;
4. `Contact (if present on invoice):` followed by the supplier contact’s name, telephone and e-mail;
5. `Payment (if present on invoice):` followed by the payee account (`PayeeFinancialAccount/ID`) and its name;
6. for each tax subtotal with a tax exemption reason code: `Reason Code: <code>, for taxable amount: <amount>`.

Coupa’s mapping writes the exemption reason code of every tax subtotal; the configuration’s XPath 1.0 expressions cannot loop, so AP Base writes those of the first 5 tax subtotals.

### Code lists

`document_type`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `381` | `credit_note` |
| `81` | `credit_note` |
| `__default__` | `tax_invoice` |

A `CreditNote` root element is read as `381`, so a PINT AE credit note — including a self-billing credit note (`261`) — is always a credit note.

Document type in the supplier note

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `380` | Commercial Invoice |
| `388` | Tax Invoice |
| `381` | Credit Note |
| `81` | Credit note related to goods or services |
| `383` | Debit Note |
| `386` | Prepayment Invoice |
| `480` | Invoice out of scope of tax |
| `389` | Self-billing invoice |
| `261` | Self-billing credit note |
| any other code | Unknown Invoice Type |

The first six labels are Coupa’s (PINT AE itself does not allow `383`, `386` or `388`). Coupa’s mapping has no label for `480`, `389` and `261`, which PINT AE defines; AP Base adds them.

`item_tax_exempt`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `E` | `t` |
| `__default__` | `f` |

Only exempt lines (`E`) are tax exempt, as in Coupa’s UAE mapping; zero-rated lines (`Z`) are not.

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

The description is the line’s `TaxExemptionReason`, when present, followed by the text of its tax category, as in Coupa’s UAE mapping. A line whose category is not in the list gets no description.

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `S` | *(no text: only the exemption reason, if any)* |
| `AE` | Category: Reverse Charge |
| `E` | Category: Exempt |
| `Z` | Category: Zero Rated |
| `O` | Category: Out of Scope |

PINT AE also defines the category `N`; it sets none of the three indicators and gets no description, as in Coupa’s mapping.

## Differences from Coupa’s mapping

The configuration was checked by running Coupa’s UAE mapping and the AP Base configuration on the same samples — the official PINT AE 1.0.4 examples (billing and self-billing) and other published test files — and on the e2e samples: every value both produce is the same, except where AP Base deliberately differs. Each difference reads a value as PINT AE defines it where Coupa’s mapping leaves it empty or wrong:

- **Tax total in the invoice’s currency** — an invoice that is not in AED has two tax totals, one in its own currency and one in AED. Coupa’s mapping takes the first one, whatever its currency; AP Base takes the one in the invoice’s currency, and the first one only when none matches.
- **Line VAT amount only in the invoice’s currency** — PINT AE defines each line’s VAT amount (`ItemPriceExtension/TaxTotal/TaxAmount`) in AED. Coupa’s mapping uses it whenever present, so the line tax of an invoice in another currency would be an AED amount. AP Base uses it only when it is in the invoice’s currency, and calculates the line tax from the rate otherwise.
- **Self-billing credit notes** — Coupa’s mapping treats only the type codes `381` and `81` as credit notes, so a self-billing credit note (`261`) loses its original invoice. AP Base keeps the original invoice of every `CreditNote` document.
- **Document type labels** — Coupa’s mapping shows `480`, `389` and `261` as *Unknown Invoice Type*; AP Base names them.
- **Exempt lines without a line tax** — Coupa’s mapping sends a line tax that is not a number for them; AP Base leaves it empty, and the tax is calculated from the 0 % rate.
- **Line description** — PINT AE requires an item description on every line, and it often repeats the item name. Coupa’s mapping joins name and description, so such a line reads the name twice; AP Base adds the description only when it differs from the name, as in the Danish configuration.
- **Supplier note** — the exemption reason codes of the first 5 tax subtotals (see *Supplier note*).

## Reading this specification

Selectors are written against local element names, so they match regardless of the namespace prefixes a sender uses. Where several selectors are listed for one field they are tried in order: a path that matches nothing passes on to the next one, but a computed expression (`translate()`, `substring()`, `concat()`) is the field’s value even when it is empty. That is why the credit reason’s fallbacks are written inside one expression, and the tax category is read with plain paths. Fields whose target does not exist in the destination queue’s schema are skipped rather than failing the import.

Some values are not read from a single element but computed — the addresses joined from their parts or written as JSON, the unit price from the line amount and quantity, negated allowances, the amounts chosen by currency, and the original invoice gated on the document type. Where that is the case the table names the source element or elements and the note describes what the expression does. The authoritative expression is the one in the extension configuration.

The Serbian configuration this one was derived from is specified in [Serbia — SEF e-Faktura (UBL 2.1 / SRBDT)](serbia-sef-e-faktura-ubl-2-1-srbdt.md). The destination schema for this market is documented in [AP Base United Arab Emirates (AE) Extraction Schema](united-arab-emirates-ae-extraction-schema.md).
