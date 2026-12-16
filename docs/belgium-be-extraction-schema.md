---
title: "AP Base Belgium (BE) Extraction Schema"
---

This is the schema of the **AP Documents - BE** queue. It processes Belgian AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue.

**E-invoice formats mapped into this schema:** UBL 2.1 / Peppol BIS 3.0, identified by a Belgian buyer electronic address scheme (`0208`, `9925`), a buyer VAT number starting with `BE` or a buyer postal country of `BE`. See [Belgium — Peppol BIS 3.0](belgium-peppol-bis-3-0.md).

## Country-specific fields

The Belgian schema adds no fields beyond the e-invoicing fields common to every country schema. Its field set is identical to the German schema.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
