---
title: "AP Base Mexico (MX) Extraction Schema"
---

This is the schema of the **AP Documents - MX** queue. It processes Mexican AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue. The queue locale is `es_MX`.

**E-invoice format mapped into this schema:** CFDI 4.0 — the Mexican digital tax receipt stamped by the SAT, identified by a `Comprobante` root element in the CFDI 4.0 namespace. Only income (`I`) and expense (`E`) receipts are mapped. See [Mexico — CFDI 4.0](mexico-cfdi-4-0.md).

## Identification of a Mexican invoice

On a CFDI the **Invoice Number** (`document_id`) is the fiscal UUID of the SAT stamp, not the issuer's own number. The issuer's series and folio — what a supplier usually prints as the invoice number — are kept in the **CFDI** section below. **Invoice Number (manual)** copies the UUID (36 characters, within the 40-character limit), so for e-invoices duplicate detection compares UUIDs and the invoice is handed over to Invoicing with the UUID as its invoice number. Customers who want the series and folio as the invoice number in Invoicing need the **Invoice Number (manual)** formula on this schema adjusted.

An expense receipt (`E`), or a receipt related to an earlier CFDI as a credit note for the related documents (`01`) or a return of goods (`03`), is processed as a credit note; the related CFDI's UUID becomes the **Original Invoice Number** when the relationship lists exactly one. **Credit Reason** is “Credit note for returned goods” for `03` (it wins when both relationships are present) and “Credit note for related documents” for `01`; it is handed over to Invoicing as the credit reason.

## CFDI section

The Mexican schema has a dedicated **CFDI (Mexico)** section holding the receipt attributes the SAT requires. All of them are captured fields, populated from the CFDI by the mapping and editable. Each is passed to Invoicing when it has a value.

| **Name** | Properties | Description | Coupa mapping |
|---|---|---|---|
| **Series** | "id": "series", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | The issuer's series (`Serie`). | *series* |
| **Folio Number** | "id": "folio_number", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | The issuer's folio (`Folio`), or the folio of the `CFDIRegistroFiscal` complement when the receipt has none. | *folio-number* |
| **Use of CFDI** | "id": "use_of_invoice", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | The receiver's declared use of the receipt (`UsoCFDI`), a SAT catalogue code. | *use-of-invoice* |
| **Form of Payment** | "id": "form_of_payment", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | SAT form of payment code (`FormaPago`). | *form-of-payment* |
| **Payment Method** | "id": "payment_method", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | SAT payment method (`MetodoPago`) — single payment or payment in instalments. | *payment-method* |
| **Issuance Place** | "id": "issuance_place", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Postal code of the place of issue (`LugarExpedicion`). | *issuance-place* |
| **Confirmation Code** | "id": "confirmation", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | SAT confirmation code (`Confirmacion`), required only for receipts with unusual amounts or exchange rates. | *confirmation* |
| **Type of Relationship** | "id": "type_of_relationship", "type": "string", "hidden": false, "source": "captured", "required": false, "score_threshold": 0.0 | Relationship of this receipt to the related CFDIs (`TipoRelacion`), for example `01` for a credit note for the related documents, `03` for a return of goods or `04` for a substitution. | *type-of-relationship* |

## Addresses and tax numbers

CFDI 4.0 identifies the place of issue and the receiver's fiscal domicile by postal code only. For e-invoices **Supplier Address** therefore holds the place of issue's postal code and `MX`, and **Bill-To Address** the receiver's postal code, so any matching or memorization step that uses the address gets little more than a postal code to work with. No Invoice From or Ship From address is handed over for a CFDI. For a foreign receiver the generic RFC `XEXX010101000` is ignored and the foreign tax registration number is taken instead.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft. The export sends `MX` as the tax country override (`country_code`) and the CFDI section attributes listed above.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
