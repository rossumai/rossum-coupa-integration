---
title: "AP Base E-invoicing Mapping Specifications"
---

## Purpose of the document

This page describes how a structured e-invoice is mapped into the extraction schema. The subpages give the field-by-field specification for each supported country.

For the flow these mappings sit inside, see [AP Base E-invoicing](e-invoicing.md).

## Where the mapping lives

The mapping is held in the **Coupa E-Invoicing** extension, which subscribes to the `upload.created` event. The extension holds one configuration per supported national format, and it is deployed with the rest of the module configuration.

Each configuration has two parts.

**A trigger condition** — an XPath selector plus `file_type: xml`. The configurations are evaluated in order and the first whose selector matches the uploaded file determines how it is read. Selectors are written against local element names so they are namespace-agnostic, which is what allows one configuration to accept the several namespace variants that circulate for the same standard.

UBL and CII are used in several markets, so the trigger condition of each UBL and CII configuration identifies the country. It checks the signals below in this order and takes the first signal that names a supported country; a later signal is looked at only when no earlier one does:

| Signal | Read from (UBL / CII) | Values |
|---|---|---|
| 1. Profile | `CustomizationID` / `GuidelineSpecifiedDocumentContextParameter/ID` | contains `xrechnung` → DE; contains `CIUS-RO` → RO; contains `mfin.gov.rs` → RS; contains `OIOUBL-2` or `oioubl.dk` → DK; contains `@ae-` (PINT AE) → AE |
| 2. Buyer electronic address scheme | buyer `EndpointID/@schemeID` / buyer `URIUniversalCommunication/URIID/@schemeID` | DE: `0204`, `9930`; FR: `0009`, `0002`, `0225`, `9957`; BE: `0208`, `9925`; RO: `9947`; RS: `9948`; NO: `0192`; DK: `0184`, `0198`, `0096`; AE: `0235` |
| 3. Buyer VAT number | buyer `PartyTaxScheme/CompanyID` (tax scheme `VAT`) / buyer `SpecifiedTaxRegistration/ID` (scheme `VA`) | starts with `DE`, `FR`, `BE`, `RO`, `RS`, `NO` or `DK`; AE: a UAE tax registration number (TRN), which has no country prefix: 15 digits, starting with `1` and ending with `03` |
| 4. Buyer postal country | buyer `PostalAddress/Country/IdentificationCode` / buyer `PostalTradeAddress/CountryID` | `DE`, `FR`, `BE`, `RO`, `RS`, `NO`, `DK`, `AE` |

For example, an XRechnung sent to a buyer with a French VAT number goes to Germany, because the profile is checked first. As every configuration applies the same order, at most one of them matches a file.

There is deliberately no catch-all configuration. A UBL or CII document whose signals name no supported country matches nothing rather than being attributed to a country it did not come from, and Document Intelligence fails its import in the E-invoicing Inbox. CII configurations exist for Germany and France only, so a Cross Industry Invoice whose first signal names Belgium, Romania, Serbia, Norway, Denmark or the United Arab Emirates matches nothing either.

**A field list** — for each schema field, one or more XPath selectors. The mapping supports rather more than plain node selection:

- **Fallback selectors.** Several selectors can be given for one field; the first that returns a value wins. This is how the Polish invoice number falls back from `P_2A` to `P_2`, and how a line’s part number falls back from `CN` through `PKWiU` to `GTIN`. Only a path that selects nothing falls through to the next selector: a selector written as an expression that returns a string (`concat()`, `substring()`, `normalize-space()`, …) is final, even when the string is empty.
- **Literals.** A quoted selector assigns a constant. This is how `source_country` is set per configuration.
- **Combined addresses.** The supplier and buyer addresses (`sender_address`, `recipient_address`) are folded into one value with `concat()` and `normalize-space()`: street, postal code and city, the state where the format carries one (AE), and the country code — “street, postal code city\[, state\], country code”, the form supplier matching searches. CFDI identifies both parties by postal code only. A country prefix is likewise prepended to a tax number so it matches the form held in the master data.
- **Address objects.** Two hidden fields hold the supplier’s address as the address object Invoicing reads: **Invoice From Address (XML)** (`invoice_from_address_json`) and **Ship From Address (XML)** (`ship_from_address_json`). The mapping builds the JSON in XPath from the parts Coupa’s own mappings read — street (KSeF: a second street line as well), city, postal code, the state for AE, and the country code — and leaves the field empty unless the address has a street, a city, a postal code and an ISO 3166-1 country code: Invoicing requires them and cannot store an address with another country code. The RO, RS and AE mappings fill a missing street with `unknown` and a missing postal code with `00000`, Coupa’s placeholders, in these fields only. Invoice From is mapped for every format except CFDI (KSeF: Polish suppliers only), Ship From for the UBL formats and CII France, as in Coupa; both are read from the supplier’s postal address. They are handed over to Invoicing as *invoice-from-address* and *ship-from-address*, and Invoicing uses the supplier address with exactly these parts or adds one. PDF documents fill neither field.
- **Aggregation.** XPath functions compute values the document states only in parts — the Polish net and tax totals are summed across the numbered `P_13_*` and `P_14_*` elements.
- **Date normalisation.** Dates are converted to ISO form, accepting the several shapes the standards allow, and some are gated on the document type code so that, for example, a corrected-invoice date is only taken from a credit note.
- **Code lists.** A `mapping` table translates a national code into the schema enumeration, with `__default__` covering everything not listed. This is how document kinds and the various tax indicators are normalised.
- **Case normalisation.** The currency is not translated through a code list: every configuration lower-cases the ISO code with `translate()`, which is the form the schema's currency options use.
- **Conditional values.** Where a value depends on a test, the expression builds it with `concat()` and `substring()` so that a part is included only when its condition holds. This is how the Italian split payment flag is derived from the VAT chargeability, and how the Mexican document type and credit reason are derived from the receipt type and the relationship code.
- **Per-line lookups.** Where a format keeps the line’s order reference outside the line, the line selector reaches back into the document for it. FatturaPA references the invoice line by number from `DatiOrdineAcquisto/RiferimentoNumeroLinea`, KSeF from the `DodatkowyOpis` additional descriptions, and CFDI from the addenda by the line’s article identifier. These are written as one selector per line position: FatturaPA covers the first 500 lines, KSeF and CFDI the first 100. In FatturaPA, an order reference that names no line applies to the lines without a numbered reference, provided it is the only such reference on the invoice.
- **Repeating groups.** Line items and charge lines are expressed as a parent selector that picks the repeating node set, with a nested field list whose selectors are relative to each node.

**Fields the target schema does not contain are skipped**, not treated as an error. This is what allows one configuration to serve queues whose schemas differ slightly, and it is why a mapping can name a field that no longer exists without the import failing.

> **Warning:** The same behaviour means a mapping target that is misspelled, or that refers to a field removed from the schema, fails silently. When a value does not appear on the document, check that the target field id exists in that queue's schema before investigating the selector.

## Format coverage

Thirteen configurations are active, one per format and country:

| Format | Standard | Country |
|---|---|---|
| KSeF FA (3) | Polish National e-Invoice System, v1 | PL |
| UBL 2.1 / Peppol BIS 3.0 | OASIS UBL 2.1 Invoice / CreditNote | FR, BE, DE |
| UBL 2.1 / RO-CIUS | OASIS UBL 2.1 Invoice / CreditNote in the Romanian e-Factura profile | RO |
| UBL 2.1 / SRBDT | OASIS UBL 2.1 Invoice / CreditNote in the Serbian SEF e-Faktura profile | RS |
| UBL 2.1 / EHF 3.0 | OASIS UBL 2.1 Invoice / CreditNote in the Norwegian EHF 3.0 profile (Peppol BIS Billing 3.0) | NO |
| UBL / OIOUBL 2.1, OIOUBL 3, Peppol BIS 3.0 | OASIS UBL Invoice / CreditNote in the Danish formats OIOUBL 2.1 (UBL 2.0) and OIOUBL 3, and Peppol BIS Billing 3.0 with the Danish CIUS | DK |
| UBL 2.1 / PINT AE | OASIS UBL 2.1 Invoice / CreditNote in the PINT AE specification (Peppol International invoice, UAE specialisation), including self-billing | AE |
| UN/CEFACT CII | Cross Industry Invoice — X-Rechnung CII, ZUGFeRD, Factur-X | DE, FR |
| FatturaPA v1.2 | Italian electronic invoice, exchanged through the SDI | IT |
| CFDI 4.0 | Mexican digital tax receipt (income and expense types only) | MX |

> **Note:** Adding a market means more than adding a configuration here. It also requires a country queue and schema, a routing rule on the E-invoicing Inbox for the new `source_country` value, and the market's own rules and extensions. See *Adding a country* in [AP Base Country Extraction Schemas](country-extraction-schemas.md).

## Known behaviours

**A UBL credit note is always a credit note.** A document with a `CreditNote` root element is read as a credit note whatever its type code, and its lines and charges are read from `CreditNoteLine` and `AllowanceCharge` under that root. On an `Invoice` root (and in CII) the type codes `81`, `83`, `381`, `396` and `532` mark a credit note.

**Unit of measure is not taken from the e-invoice.** The unit of measure used for export is derived from the matched purchase order line (`item_po_line_uom_match`) and defaults to `EA` when there is no PO match. Invoicing requires the invoice line unit to match the PO line, so for PO-backed invoices the PO is the correct source. For non-PO e-invoices the unit stated on the document is not carried through.

**Charge sign conventions differ by market.** Where a format states surcharges and deductions in separate elements, the mapping normalises them into a single charge line set and negates the deductions. The Polish mapping is the clearest example, deriving both the charge type and the sign from the name of the element it is reading.

**The PO line number is captured, not matched.** Every configuration maps the line's order line reference into `item_po_line_number` where the format carries one. The baseline PO line matching does not use it; the order line number passed to Invoicing comes from the matched PO line.

**Totals are read, not recomputed.** The mapping takes the totals the document states. Where a format spreads a total across numbered elements the mapping aggregates them, but it does not otherwise reconcile the document's own arithmetic — that is the job of the AP Base validation logic once the document reaches a country queue.

[Poland — KSeF FA (3)](poland-ksef-fa-3.md)

[France — Peppol BIS 3.0 and CII](france-peppol-bis-3-0-and-cii.md)

[Belgium — Peppol BIS 3.0](belgium-peppol-bis-3-0.md)

[Germany — X-Rechnung and ZUGFeRD](germany-x-rechnung-and-zugferd.md)

[Italy — FatturaPA 1.2](italy-fatturapa-1-2.md)

[Mexico — CFDI 4.0](mexico-cfdi-4-0.md)

[Romania — RO-CIUS (e-Factura)](romania-ro-cius-e-factura.md)

[Serbia — SEF e-Faktura (UBL 2.1 / SRBDT)](serbia-sef-e-faktura-ubl-2-1-srbdt.md)

[Norway — EHF 3.0 (UBL 2.1 / Peppol BIS 3.0)](norway-ehf-3-0-ubl-2-1-peppol-bis-3-0.md)

[Denmark — OIOUBL 2.1, OIOUBL 3 and Peppol BIS 3.0](denmark-oioubl-2-1-oioubl-3-and-peppol-bis-3-0.md)

[United Arab Emirates — PINT AE](united-arab-emirates-pint-ae.md)
