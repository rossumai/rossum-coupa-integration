---
title: "AP Base United Arab Emirates (AE) Extraction Schema"
---

This is the schema of the **AP Documents - AE** queue (workspace **United Arab Emirates**). It processes AP documents from the United Arab Emirates, both structured e-invoices received through Coupa and PDF documents sent directly to the queue. The queue locale is ar_AE (Arabic, United Arab Emirates): Document Intelligence has no English locale for the UAE.

**E-invoice format mapped into this schema:** PINT AE (UBL 2.1), identified by a PINT AE profile, the UAE buyer electronic address scheme (`0235`), a buyer VAT number in the form of a UAE Tax Registration Number or a buyer postal country of `AE`. See [United Arab Emirates — PINT AE](united-arab-emirates-pint-ae.md).

## Country-specific fields

The UAE schema adds no fields beyond the e-invoicing fields common to every country schema. Its field set is identical to the Belgian, German, Romanian, Serbian, Norwegian and Danish schemas; `country_code` is `AE`.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
