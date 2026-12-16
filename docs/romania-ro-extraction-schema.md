---
title: "AP Base Romania (RO) Extraction Schema"
---

This is the schema of the **AP Documents - RO** queue (workspace **Romania**). It processes Romanian AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue. The queue locale is ro_RO.

**E-invoice format mapped into this schema:** UBL 2.1 in the RO-CIUS profile of e-Factura, the Romanian national e-invoicing system, identified by an RO-CIUS profile (`CIUS-RO`), a buyer electronic address scheme `9947`, a buyer VAT number starting with `RO` or a buyer postal country of `RO`. See [Romania — RO-CIUS (e-Factura)](romania-ro-cius-e-factura.md).

## Country-specific fields

The Romanian schema adds no fields beyond the e-invoicing fields common to every country schema. Its field set is identical to the Belgian, German and Serbian schemas; `country_code` is `RO`.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
