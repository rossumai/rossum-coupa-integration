---
title: "Poland — KSeF FA (3)"
---

The Polish National e-Invoice System (Krajowy System e-Faktur, KSeF) uses its own national schema rather than a Peppol profile. This page specifies how the FA (3) structure is mapped into the extraction schema.

KSeF differs from the other supported markets in three ways that shape the mapping: the totals are stated across numbered elements and must be aggregated, the tax indicators are carried as codes in the rate element itself, and surcharges and deductions are stated separately at settlement level and have to be normalised into charge lines.

## Field mapping

**Trigger condition** — `file_type: xml` and:

```
/Faktura
```

### Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Invoice Number** (`document_id`) | `/Faktura/Fa/P_2A` | falls back to `/Faktura/Fa/P_2` |
| **Document Type** (`document_type`) | `/Faktura/Fa/RodzajFaktury` | value translated through a 8-entry code list (see below) |
| **Type of Receipt** (`type_of_receipt`) | `/Faktura/Fa/RodzajFaktury` |  |
| **Invoice Date** (`date_issue`) | `/Faktura/Fa/P_1` |  |
| **Due Date** (`date_due`) | `/Faktura/Fa/Platnosc/TerminPlatnosci/Termin` |  |
| **Supplier Name** (`sender_name`) | `/Faktura/Podmiot1/DaneIdentyfikacyjne/Nazwa` |  |
| **Supplier Address** (`sender_address`) | `/Faktura/Podmiot1/Adres/AdresL1`, `/Faktura/Podmiot1/Adres/AdresL2` | derived by an XPath expression (211 characters) |
| **Supplier Tax Number** (`sender_tax_id`) | `concat(/Faktura/Podmiot1/Adres/KodKraju,/Faktura/Podmiot1/DaneIdentyfikacyjne/NIP)` |  |
| **Customer Name** (`recipient_name`) | `/Faktura/Podmiot2/DaneIdentyfikacyjne/Nazwa` |  |
| **Customer Address** (`recipient_address`) | `/Faktura/Podmiot2/Adres/AdresL1`, `/Faktura/Podmiot2/Adres/AdresL2` | derived by an XPath expression (211 characters) |
| **Customer Tax Number** (`recipient_tax_id`) | `concat(/Faktura/Podmiot2/Adres/KodKraju,/Faktura/Podmiot2/DaneIdentyfikacyjne/NIP)` |  |
| **IBAN** (`iban`) | `/Faktura/Fa/Platnosc/RachunekBankowy/NrRB` |  |
| **Total Amount** (`amount_total`) | `/Faktura/Fa/P_15` |  |
| **Total Without Tax** (`amount_total_base`) | `sum(/Faktura/Fa/*[starts-with(local-name(),'P_13_') and not(contains(local-name(),'W'))])` |  |
| **Tax Amount** (`amount_total_tax`) | `sum(/Faktura/Fa/*[starts-with(local-name(),'P_14_') and not(contains(local-name(),'W'))])` |  |
| **Currency** (`currency`) | `/Faktura/Fa/KodWaluty` | lower-cased with `translate()` and matched directly against the schema's currency options; no code list |
| **Original Invoice Number** (`original_document_id`) | `/Faktura/Fa/NrFaKorygowanej` | falls back to `/Faktura/Fa/FakturaKorygujaca/NrFakturyKorygowanej` |
| **Original Invoice Date** (`original_date_issue`) | `/Faktura/Fa/OkresFaKorygowanej/P_6K_Od` | falls back to `/Faktura/Fa/FakturaKorygujaca/DataFakturyKorygowanej` |
| **Contract Number** (`contract_number`) | `/Faktura/Fa/WarunkiTransakcji/Umowy/NrUmowy` |  |
| **PO Number** (`order_id`) | `(/Faktura/Fa/WarunkiTransakcji/Zamowienia/NrZamowienia)[1]` |  |
| **Delivery Date** (`delivery_date`) | `/Faktura/Fa/P_6` |  |
| **Exchange Rate** (`exchange_rate`) | `(/Faktura/Fa/FaWiersz/KursWaluty)[1]` |  |
| **Credit Reason** (`credit_reason`) | `normalize-space(/Faktura/Fa/PrzyczynaKorekty[1])` | only the first element is read |
| **Split Payment Mechanism** (`split_payment_mechanism`) | `/Faktura/Fa/Adnotacje/P_18A` | value translated through a 2-entry code list (see below) |
| **Cash Accounting Scheme Reference** (`cash_accounting_scheme_reference`) | `/Faktura/Fa/Adnotacje/P_16` |  |
| **Payment Order Number** (`payment_order_number`) | `/Faktura/Fa/Platnosc/IPKSeF` |  |
| **Payment Order Reference** (`payment_order_reference`) | `/Faktura/Fa/Platnosc/FormaPlatnosci` |  |
| **Source Country** (`source_country`) | literal `PL` |  |
| **Invoice Misc Charge** (`invoice_misc_charge`) | `/Faktura/Fa/Rozliczenie/SumaOdliczen` |  |
| **Invoice Shipping Charge** (`invoice_shipping_charge`) | `/Faktura/Fa/Rozliczenie/SumaObciazen` |  |

### Charge lines

Repeating node set: `/Faktura/Fa/Rozliczenie/SumaObciazen | /Faktura/Fa/Rozliczenie/SumaOdliczen`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | (computed) | derived by an XPath expression (168 characters) |
| **Charge Amount** (`charge_amount`) | (computed) | derived by an XPath expression (259 characters); decimal separator normalised |
| **Charge Tax Rate** (`charge_tax_rate`) | literal `0` |  |

### Line items

Repeating node set: `/Faktura/Fa/FaWiersz`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `P_7` |  |
| **Quantity** (`item_quantity`) | `P_8B` |  |
| **Unit Price Net** (`item_amount_base`) | `P_9A` |  |
| **Line Total Net** (`item_total_base`) | `P_11` |  |
| **Line Tax Amount** (`item_tax`) | `P_11Vat` |  |
| **Line Tax Rate** (`item_rate`) | (computed) | derived by an XPath expression (249 characters) |
| **Supplier Part Number** (`item_code`) | `CN` | falls back to `PKWiU`; falls back to `GTIN` |
| **PO Line Number** (`item_po_line_number`) | `/Faktura/Fa/DodatkowyOpis[NrWiersza = NrWierszaFa][Klucz = 'NumerPozycjiZamowienia']/Wartosc` | looked up for the line by its `NrWierszaFa` among the invoice-level additional descriptions, written as one selector per line number (lines 1–100); captured for reference, not used by PO line matching |
| **Tax Exempt** (`item_tax_exempt`) | `P_12` | value translated through a 2-entry code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `P_12` | value translated through a 2-entry code list (see below) |
| **Tax Description** (`item_tax_description`) | `P_12` |  |

### Code lists

`document_type`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `KOR` | `credit_note` |
| `KOR_ROZ` | `credit_note` |
| `KOR_ZAL` | `credit_note` |
| `ROZ` | `tax_invoice` |
| `UPR` | `tax_invoice` |
| `VAT` | `tax_invoice` |
| `ZAL` | `tax_invoice` |
| `__default__` | `tax_invoice` |

`split_payment_mechanism`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `1` | `t` |
| `__default__` | `f` |

`item_tax_exempt`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `__default__` | `f` |
| `zw` | `t` |

`item_tax_reverse_charge`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `__default__` | `f` |
| `oo` | `t` |

## Reading this specification

Selectors are written against local element names, so they match regardless of the namespace prefixes a sender uses. Where several selectors are listed for one field the first that returns a value wins. Fields whose target does not exist in the destination queue's schema are skipped rather than failing the import.

Some values are not read from a single element but computed — dates are normalised to ISO form, totals are aggregated, decimal separators are normalised, and some fields are gated on the document type code. Where that is the case the table names the source element or elements and the note describes what the expression does. The authoritative expression is the one in the extension configuration.

The destination schema for this market is documented in [AP Base Poland (PL) Extraction Schema](poland-pl-extraction-schema.md).
