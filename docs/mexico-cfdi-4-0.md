---
title: "Mexico — CFDI 4.0"
---

Mexican invoices are CFDI (*Comprobante Fiscal Digital por Internet*) version 4.0 receipts, stamped by the tax authority (SAT). CFDI is a national schema, so the root element and its namespace identify the market.

CFDI differs from the other supported markets in ways that shape the mapping:

- **Almost everything is an attribute.** CFDI carries its values as XML attributes (`@Total`, `@Rfc`, …) rather than as element text.
- **The invoice number is the fiscal stamp.** The legally unique identifier of a CFDI is the UUID of its SAT stamp (`TimbreFiscalDigital/@UUID`). The issuer's own series and folio are kept separately in the CFDI section.
- **Only some receipt types are invoices.** CFDI also covers payment, transfer and payroll receipts. The trigger condition accepts only income (`I`) and expense (`E`) receipts.
- **Credit notes are expressed through relationships.** An expense receipt, or a receipt related to earlier CFDIs as a credit note for the related documents (`01`) or for returned goods (`03`), is a credit note.
- **Addresses are postal codes.** CFDI 4.0 identifies the place of issue and the receiver’s fiscal domicile by postal code only, so a CFDI fills no Invoice From address.

## Field mapping

**Trigger condition** — `file_type: xml` and:

```
/*[local-name()='Comprobante' and namespace-uri()='http://www.sat.gob.mx/cfd/4' and (@TipoDeComprobante='I' or @TipoDeComprobante='E')]
```

The namespace test restricts the configuration to CFDI 4.0; a CFDI 3.3 file matches nothing. Receipts of type `P` (payment), `T` (transfer) and `N` (payroll) match nothing either. A file that no configuration matches is not mapped at all: Document Intelligence fails its import in the E-invoicing Inbox.

### Header fields

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Source Country** (`source_country`) | literal `MX` |  |
| **Invoice Number** (`document_id`) | `/Comprobante/Complemento/TimbreFiscalDigital/@UUID` | the SAT fiscal UUID |
| **Type of Receipt** (`type_of_receipt`) | `/Comprobante/@TipoDeComprobante` | `I` or `E`, kept verbatim |
| **Document Type** (`document_type`) | `/Comprobante/@TipoDeComprobante`, `/Comprobante/CfdiRelacionados/@TipoRelacion` | `credit_note` when the receipt type is `E` or a relationship is `01` or `03`, otherwise `tax_invoice` (see below) |
| **Invoice Date** (`date_issue`) | `/Comprobante/@Fecha` | date part only (first 10 characters) |
| **Supplier Name** (`sender_name`) | `/Comprobante/Emisor/@Nombre` |  |
| **Supplier Tax ID** (`sender_tax_id`) | `/Comprobante/Emisor/@Rfc` | the issuer's RFC |
| **Supplier Address** (`sender_address`) | `/Comprobante/@LugarExpedicion` | the postal code of the place of issue followed by `MX` (for example `06600, MX`) |
| **Bill-To Name** (`recipient_name`) | `/Comprobante/Receptor/@Nombre` |  |
| **Buyer Tax ID** (`recipient_tax_id`) | `/Comprobante/Receptor/@Rfc` | ignored when it is empty or the generic foreign-receiver RFC `XEXX010101000`; falls back to `/Comprobante/Receptor/@NumRegIdTrib`, the foreign tax registration number |
| **Bill-To Address** (`recipient_address`) | `/Comprobante/Receptor/@DomicilioFiscalReceptor` | postal code of the receiver's fiscal domicile |
| **Payment Terms** (`terms`) | `/Comprobante/@CondicionesDePago` |  |
| **Series** (`series`) | `/Comprobante/@Serie` |  |
| **Folio Number** (`folio_number`) | `/Comprobante/@Folio` | falls back to `/Comprobante/Complemento/CFDIRegistroFiscal/@Folio` when the receipt has no `Folio` |
| **Use of CFDI** (`use_of_invoice`) | `/Comprobante/Receptor/@UsoCFDI` |  |
| **Form of Payment** (`form_of_payment`) | `/Comprobante/@FormaPago` |  |
| **Payment Method** (`payment_method`) | `/Comprobante/@MetodoPago` |  |
| **Issuance Place** (`issuance_place`) | `/Comprobante/@LugarExpedicion` |  |
| **Confirmation Code** (`confirmation`) | `/Comprobante/@Confirmacion` |  |
| **Type of Relationship** (`type_of_relationship`) | `(/Comprobante/CfdiRelacionados/@TipoRelacion)[1]` | the first relationship |
| **Gross Total** (`amount_total`) | `/Comprobante/@Total` |  |
| **Net Total** (`amount_total_base`) | `/Comprobante/@SubTotal`, `/Comprobante/@Descuento` | `SubTotal` minus the discount `Descuento`, rounded to 2 decimals: `SubTotal` is stated before the discount, which is mapped as a negative charge line |
| **Total Tax** (`amount_total_tax`) | `/Comprobante/Impuestos/@TotalImpuestosTrasladados` | transferred taxes only; withholdings (`TotalImpuestosRetenidos`) are not mapped |
| **Currency** (`currency`) | `/Comprobante/@Moneda` | lower-cased with `translate()` and matched directly against the schema's currency options; no code list |
| **Exchange Rate** (`exchange_rate`) | `/Comprobante/@TipoCambio` |  |
| **Credit Reason** (`credit_reason`) | `/Comprobante/CfdiRelacionados/@TipoRelacion` | a fixed text: `Credit note for returned goods` for relationship `03`, `Credit note for related documents` for `01`; with both, `03` wins; empty otherwise |
| **Original Invoice Number** (`original_document_id`) | `/Comprobante/CfdiRelacionados[@TipoRelacion='01' or @TipoRelacion='03'][1]/CfdiRelacionado/@UUID` | only when that relationship lists exactly one related CFDI |

The CFDI carries no due date, bank account, contract number, header-level PO number, service period or full supplier address, so those fields — **Invoice From Address (XML)** included — are not mapped.

### Charge lines

Repeating node set: `/Comprobante`, only when `@Descuento` is non-zero — so at most one charge line.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Charge Type** (`charge_type`) | literal `InvoiceMiscCharge` |  |
| **Charge Amount** (`charge_amount`) | `@Descuento × -1` | the discount, negated |
| **Charge Tax Rate** (`charge_tax_rate`) | literal `0` |  |
| **Charge Tax Amount** (`charge_tax`) | literal `0` |  |

### Line items

Repeating node set: `/Comprobante/Conceptos/Concepto`

Selectors below are relative to each selected node.

| Document Intelligence field | Source in the e-invoice | Notes |
|---|---|---|
| **Description** (`item_description`) | `@Descripcion` |  |
| **Quantity** (`item_quantity`) | `@Cantidad` |  |
| **Price** (`item_amount_base`) | `@ValorUnitario` |  |
| **Total** (`item_total_base`) | `@Importe` |  |
| **Supplier Part Number** (`item_code`) | `@NoIdentificacion` |  |
| **PO Number** (`item_order_id`) | `/Comprobante/Addenda/AddendaLineas/AddendaLinea[@NoIdentificacion = line's @NoIdentificacion]/@NumeroDeDocumentoDeLaOrdenDeCompra` | looked up in the addenda by the line's article identifier, written as one selector per line position (lines 1–100) |
| **PO Line Number** (`item_po_line_number`) | `/Comprobante/Addenda/AddendaLineas/AddendaLinea[@NoIdentificacion = line's @NoIdentificacion]/@NumeroLineaOrden` | looked up in the same way; captured for reference, not used by PO line matching |
| **Tax Rate** (`item_rate`) | `Impuestos/Traslados/Traslado[1]/@TasaOCuota` | taken as is when the factor type is `Cuota` (a fixed amount per unit); for `Tasa` the decimal rate is multiplied by 100, so `0.160000` becomes `16` |
| **Tax Amount** (`item_tax`) | `sum(Impuestos/Traslados/Traslado/@Importe)` | all transferred taxes on the line |
| **Tax Exempt** (`item_tax_exempt`) | `Impuestos/Traslados/Traslado/@TipoFactor` | `t` when a transferred tax has factor type `Exento`, otherwise `f` |
| **Tax Reverse Charge** (`item_tax_reverse_charge`) | literal `f` | CFDI has no reverse-charge indicator |

> **Warning:** The addenda is not part of the SAT standard: its structure is agreed between trading partners. The line-level PO number and PO line number are mapped only for invoices whose addenda uses the `AddendaLineas/AddendaLinea` structure with the attributes above. For every other invoice the mapping supplies no PO number at all, because CFDI carries no header-level PO number either; the document is processed as non-PO unless a PO number is entered or selected (Blanket PO Match) in the Mexican queue.

### Code lists

`document_type`

The expression first builds an intermediate value — `xc` when the receipt is a credit note by the rule above, `x` otherwise — which the code list then translates.

| Value of the expression | Value in Document Intelligence |
|---|---|
| `xc` | `credit_note` |
| `__default__` | `tax_invoice` |

`item_tax_exempt`

Built the same way: `xt` when a transferred tax is `Exento`, `x` otherwise.

| Value of the expression | Value in Document Intelligence |
|---|---|
| `xt` | `t` |
| `__default__` | `f` |

## Reading this specification

Selectors are written against local element names, so they match regardless of the namespace prefixes a sender uses. Where several selectors are listed for one field the first that returns a value wins. Fields whose target does not exist in the destination queue's schema are skipped rather than failing the import.

Some values are not read from a single attribute but computed — the document type and credit reason are derived from the receipt type and relationship code, the discount is negated into a charge line, and the line tax rate is converted from a decimal. Where that is the case the table names the source attribute or attributes and the note describes what the expression does. The authoritative expression is the one in the extension configuration.

The destination schema for this market is documented in [AP Base Mexico (MX) Extraction Schema](mexico-mx-extraction-schema.md).
