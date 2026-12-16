---
title: "AP Base Norway (NO) Extraction Schema"
---

This is the schema of the **AP Documents - NO** queue (workspace **Norway**). It processes Norwegian AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue. The queue locale is nb_NO (Norwegian Bokmål).

**E-invoice format mapped into this schema:** EHF 3.0, the Norwegian profile of Peppol BIS Billing 3.0 in UBL 2.1, identified by a Norwegian buyer electronic address scheme (`0192`), a buyer VAT number starting with `NO` or a buyer postal country of `NO`. See [Norway — EHF 3.0 (UBL 2.1 / Peppol BIS 3.0)](norway-ehf-3-0-ubl-2-1-peppol-bis-3-0.md).

## Country-specific fields

The Norwegian schema adds no fields beyond the e-invoicing fields common to every country schema. Its field set is identical to the Belgian, German, Romanian and Serbian schemas; `country_code` is `NO`.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
