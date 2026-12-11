---
title: "AP Base Italy (IT) Extraction Schema"
---

This is the schema of the **AP Documents - IT** queue. It processes Italian AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue. The queue locale is `it_IT`.

**E-invoice format mapped into this schema:** FatturaPA 1.2 — the Italian national e-invoice exchanged through the *Sistema di Interscambio* (SDI), identified by a `FatturaElettronica` root element. See [Italy — FatturaPA 1.2](italy-fatturapa-1-2.md).

## Country-specific fields

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Split Payment Mechanism** | "id": "split_payment_mechanism", "type": "enum", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Indicates that the Italian split payment (*scissione dei pagamenti*) applies: the buyer pays the VAT directly to the tax authority instead of to the supplier. Set by the mapping to `t` when any VAT summary of the invoice declares VAT chargeability `S`, otherwise `f`. Options `t` (Yes) and `f` (No). | *split-payment-mechanism* |

Apart from this field the Italian schema is identical to the German and Belgian schemas.

## VAT nature codes

FatturaPA states the reason a line carries no VAT as a *Natura* code. The mapping translates it into the shared line-level e-invoicing fields:

| *Natura* | Field set |
|---|---|
| `N1`, `N2`, `N2.1`, `N2.2` | **Tax Out of Scope** (`item_tax_out_of_scope`) |
| `N3`, `N3.1` – `N3.6`, `N4` | **Tax Exempt** (`item_tax_exempt`) |
| `N6`, `N6.1` – `N6.9` | **Tax Reverse Charge** (`item_tax_reverse_charge`) |
| any code | **Tax Description** (`item_tax_description`), as `code - text` |

`N5` (margin scheme) and `N7` (VAT paid in another EU state) are kept in the description only. The four fields are set on the invoice line in Invoicing as *line-tax-exempt*, *line-tax-reverse-charge*, *line-tax-out-of-scope* and *line-tax-description*; *line-tax-out-of-scope* is sent only when the indicator is set, and *line-tax-description* is not sent when it holds only a tax rate.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft. The export sends `IT` as the tax country override (`country_code`).

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
