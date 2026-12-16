---
title: "Italy — FatturaPA 1.2"
---

Italian electronic invoices are exchanged through the national *Sistema di Interscambio* (SDI) in the FatturaPA format. FatturaPA is a national schema rather than a Peppol profile, so its root element alone identifies the market and no buyer-country test is needed.

Three properties of FatturaPA shape the mapping:

- **One file, possibly several invoices.** A FatturaPA file has one header (`FatturaElettronicaHeader`) for the trading parties and one or more bodies (`FatturaElettronicaBody`), one per invoice. The configuration reads the **first body only**.
- **Order references live outside the lines.** The purchase order and its line number are stated in `DatiGenerali/DatiOrdineAcquisto`, which points back at invoice lines through `RiferimentoNumeroLinea`. The line mapping looks the reference up by the line's `NumeroLinea`.
- **VAT treatment is a code.** A line without VAT carries a *Natura* code (`N1`–`N7` and their sub-codes), which the mapping translates into the schema's exempt, reverse-charge and out-of-scope indicators and into a readable description.

## Field mapping

**Trigger condition** — `file_type: xml` and:

```
/FatturaElettronica
```

In the paths below, `Header` stands for `/FatturaElettronica/FatturaElettronicaHeader` and `Body` for `/FatturaElettronica/FatturaElettronicaBody[1]`.

### Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `IT` |  |
| **Invoice Number** (`document_id`) | `Body/DatiGenerali/DatiGeneraliDocumento/Numero` |  |
| **Document Type** (`document_type`) | `Body/DatiGenerali/DatiGeneraliDocumento/TipoDocumento` | value translated through a 3-entry code list (see below) |
| **Type of Receipt** (`type_of_receipt`) | `Body/DatiGenerali/DatiGeneraliDocumento/TipoDocumento` | the `TD..` code kept verbatim |
| **Invoice Date** (`date_issue`) | `Body/DatiGenerali/DatiGeneraliDocumento/Data` |  |
| **Payment Due Date** (`date_due`) | `(Body/DatiPagamento/DettaglioPagamento/DataScadenzaPagamento)[1]` | first instalment |
| **Date of Supply** (`delivery_date`) | `Body/DatiGenerali/DatiTrasporto/DataOraConsegna` | date part only (first 10 characters) |
| **Supplier Name** (`sender_name`) | `Header/CedentePrestatore/DatiAnagrafici/Anagrafica/Denominazione` | falls back to `Nome` + `Cognome` for a supplier that is a natural person |
| **Supplier Address** (`sender_address`) | `Header/CedentePrestatore/Sede/Indirizzo`, `NumeroCivico`, `CAP`, `Comune`, `Nazione` | joined as `Indirizzo NumeroCivico, CAP Comune, Nazione`, which reads street, postal code and city, country code; whitespace normalised |
| **Invoice From Address (XML)** (`invoice_from_address_json`) | `Header/CedentePrestatore/Sede/Indirizzo`, `NumeroCivico`, `Comune`, `CAP`, `Nazione` | street `Indirizzo NumeroCivico`, city `Comune`, postal code `CAP`, country `Nazione`; left empty unless all four are present and `Nazione` is an ISO 3166-1 country code. A hidden field, handed over to Invoicing as *invoice-from-address* (see *Address objects* in [AP Base E-invoicing Mapping Specifications](e-invoicing-mapping-specifications.md)) |
| **Supplier Tax ID** (`sender_tax_id`) | `Header/CedentePrestatore/DatiAnagrafici/IdFiscaleIVA/IdPaese` + `IdCodice` | the VAT number with its country prefix (for example `IT01234567890`); when the supplier has no `IdFiscaleIVA`, the `CodiceFiscale` is taken instead |
| **Bill-To Name** (`recipient_name`) | `Header/CessionarioCommittente/DatiAnagrafici/Anagrafica/Denominazione` | falls back to `Nome` + `Cognome` |
| **Bill-To Address** (`recipient_address`) | `Header/CessionarioCommittente/Sede/Indirizzo`, `NumeroCivico`, `CAP`, `Comune`, `Nazione` | joined as for the supplier |
| **Buyer Tax ID** (`recipient_tax_id`) | `Header/CessionarioCommittente/DatiAnagrafici/IdFiscaleIVA/IdPaese` + `IdCodice` | falls back to the `CodiceFiscale` as for the supplier |
| **IBAN** (`iban`) | `(Body/DatiPagamento/DettaglioPagamento/IBAN)[1]` | first instalment |
| **BIC/SWIFT** (`bic`) | `(Body/DatiPagamento/DettaglioPagamento/BIC)[1]` | first instalment |
| **Payment Order Reference** (`payment_order_reference`) | `(Body/DatiPagamento/DettaglioPagamento/CodicePagamento)[1]` | first instalment |
| **Gross Total** (`amount_total`) | `Body/DatiGenerali/DatiGeneraliDocumento/ImportoTotaleDocumento` | falls back to `(Body/DatiPagamento/DettaglioPagamento/ImportoPagamento)[1]`, because the document total is optional in FatturaPA |
| **Net Total** (`amount_total_base`) | `sum(Body/DatiBeniServizi/DatiRiepilogo/ImponibileImporto)` | aggregated across the VAT summaries |
| **Total Tax** (`amount_total_tax`) | `sum(Body/DatiBeniServizi/DatiRiepilogo/Imposta)` | aggregated across the VAT summaries |
| **Currency** (`currency`) | `Body/DatiGenerali/DatiGeneraliDocumento/Divisa` | lower-cased with `translate()` and matched directly against the schema's currency options; no code list |
| **Invoice Rounding Amount** (`invoice_rounding_amount`) | `Body/DatiGenerali/DatiGeneraliDocumento/Arrotondamento` | only populated when the element is present and not zero |
| **Original Invoice Number** (`original_document_id`) | `Body/DatiGenerali/DatiFattureCollegate[1]/IdDocumento` | the first linked invoice |
| **Original Invoice Date** (`original_date_issue`) | `Body/DatiGenerali/DatiFattureCollegate[1]/Data` | the first linked invoice |
| **Credit Reason** (`credit_reason`) | `normalize-space(Body/DatiGenerali/DatiGeneraliDocumento/Causale[1])` | first `Causale` only |
| **Contract Number** (`contract_number`) | `(Body/DatiGenerali/DatiContratto/IdDocumento)[1]` |  |
| **PO Number** (`order_id`) | `(Body/DatiGenerali/DatiOrdineAcquisto/IdDocumento)[1]` | the first order reference |
| **Split Payment Mechanism** (`split_payment_mechanism`) | `Body/DatiBeniServizi/DatiRiepilogo/EsigibilitaIVA` | `t` when any VAT summary has chargeability `S` (*scissione dei pagamenti*), otherwise `f` |

### Charge lines

Repeating node set: `Body/DatiGenerali/DatiGeneraliDocumento/DatiCassaPrevidenziale`, only entries whose `ImportoContributoCassa` is greater than zero.

Selectors below are relative to each selected node. The *cassa previdenziale* is the professional pension fund contribution that Italian professionals add to their invoices.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | literal `InvoiceShippingCharge` |  |
| **Charge Amount** (`charge_amount`) | `ImportoContributoCassa` |  |
| **Charge Tax Rate** (`charge_tax_rate`) | `AliquotaIVA` |  |
| **Charge Tax Amount** (`charge_tax`) | (computed) | `round(ImportoContributoCassa × AliquotaIVA) ÷ 100` |

### Line items

Repeating node set: `Body/DatiBeniServizi/DettaglioLinee`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `normalize-space(Descrizione)` |  |
| **Quantity** (`item_quantity`) | `Quantita` |  |
| **Price** (`item_amount_base`) | `PrezzoUnitario` |  |
| **Total** (`item_total_base`) | `PrezzoTotale` |  |
| **Tax Rate** (`item_rate`) | `AliquotaIVA` |  |
| **Tax Amount** (`item_tax`) | (computed) | `round(PrezzoTotale × AliquotaIVA) ÷ 100` — FatturaPA states VAT per summary, not per line |
| **PO Number** (`item_order_id`) | `Body/DatiGenerali/DatiOrdineAcquisto[RiferimentoNumeroLinea = NumeroLinea]/IdDocumento` | looked up by the line’s `NumeroLinea`, written as one selector per line number (lines 1–500); a line that no numbered reference names takes the order reference without `RiferimentoNumeroLinea`, when the file has exactly one such reference |
| **PO Line Number** (`item_po_line_number`) | `Body/DatiGenerali/DatiOrdineAcquisto[RiferimentoNumeroLinea = NumeroLinea]/NumItem` | looked up in the same way; captured for reference, not used by PO line matching |
| **Supplier Part Number** (`item_code`) | `(CodiceArticolo/CodiceValore)[1]` | the first article code |
| **Tax Exempt** (`item_tax_exempt`) | `Natura` | value translated through a code list (see below) |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | `Natura` | value translated through a code list (see below) |
| **Tax Reference** (`item_tax_description`) | `Natura` | translated into a readable description (see below) |
| **Tax Out of Scope** (`item_tax_out_of_scope`) | `Natura` | value translated through a code list (see below) |
| **Service Period Item Start** (`service_period_item_start`) | `DataInizioPeriodo` |  |
| **Service Period Item End** (`service_period_item_end`) | `DataFinePeriodo` |  |

> **Warning:** Lines numbered above 500 receive no line-level PO number or PO line number from a numbered reference; they take the order reference without line numbers when the file has exactly one. Otherwise PO line matching for those lines falls back to the header PO number, the first order reference of the file.

### Code lists

`document_type`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `TD04` | `credit_note` |
| `TD08` | `credit_note` |
| `__default__` | `tax_invoice` |

`TD04` is the credit note and `TD08` the simplified credit note. Every other document type — including the debit notes `TD05` and `TD09` — is processed as an invoice.

`item_tax_exempt`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `N3`, `N3.1`, `N3.2`, `N3.3`, `N3.4`, `N3.5`, `N3.6` | `t` |
| `N4` | `t` |
| `__default__` | `f` |

`item_tax_reverse_charge`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `N6`, `N6.1` – `N6.9` | `t` |
| `__default__` | `f` |

`item_tax_out_of_scope`

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `N1` | `t` |
| `N2`, `N2.1`, `N2.2` | `t` |
| `__default__` | `f` |

`N5` (margin scheme) and `N7` (VAT paid in another EU state) set none of the three indicators.

`item_tax_description`

The description is looked up from a list embedded in the expression, so it is written as `code - text`. A line without a *Natura* code gets no description.

| Value in the e-invoice | Value in Document Intelligence |
|---|---|
| `N1` | `N1 - Excluded (art. 15)` |
| `N2` | `N2 - Not subject to VAT` |
| `N2.1` | `N2.1 - Not subject to VAT (arts. 7 to 7-septies)` |
| `N2.2` | `N2.2 - Not subject to VAT (other cases)` |
| `N3` | `N3 - Non-taxable` |
| `N3.1` | `N3.1 - Non-taxable: exports` |
| `N3.2` | `N3.2 - Non-taxable: intra-community supplies` |
| `N3.3` | `N3.3 - Non-taxable: supplies to San Marino` |
| `N3.4` | `N3.4 - Non-taxable: operations treated as exports` |
| `N3.5` | `N3.5 - Non-taxable: declarations of intent` |
| `N3.6` | `N3.6 - Non-taxable: other operations` |
| `N4` | `N4 - Exempt` |
| `N5` | `N5 - Margin scheme` |
| `N6` | `N6 - Reverse charge` |
| `N6.1` | `N6.1 - Reverse charge: scrap and recovered materials` |
| `N6.2` | `N6.2 - Reverse charge: gold and silver` |
| `N6.3` | `N6.3 - Reverse charge: construction subcontracting` |
| `N6.4` | `N6.4 - Reverse charge: buildings` |
| `N6.5` | `N6.5 - Reverse charge: mobile phones` |
| `N6.6` | `N6.6 - Reverse charge: electronic products` |
| `N6.7` | `N6.7 - Reverse charge: construction services` |
| `N6.8` | `N6.8 - Reverse charge: energy sector` |
| `N6.9` | `N6.9 - Reverse charge: other cases` |
| `N7` | `N7 - VAT paid in another EU state` |

## Reading this specification

Selectors are written against local element names, so they match regardless of the namespace prefixes a sender uses. Where several selectors are listed for one field the first that returns a value wins. Fields whose target does not exist in the destination queue's schema are skipped rather than failing the import.

Some values are not read from a single element but computed — totals are aggregated, tax amounts are calculated from the net amount and rate, and the split payment flag is derived from the VAT chargeability. Where that is the case the table names the source element or elements and the note describes what the expression does. The authoritative expression is the one in the extension configuration.

The destination schema for this market is documented in [AP Base Italy (IT) Extraction Schema](italy-it-extraction-schema.md).
