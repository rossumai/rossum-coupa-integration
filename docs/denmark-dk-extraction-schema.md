---
title: "AP Base Denmark (DK) Extraction Schema"
---

This is the schema of the **AP Documents - DK** queue (workspace **Denmark**). It processes Danish AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue. The queue locale is da_DK (Danish).

**E-invoice formats mapped into this schema:** OIOUBL 2.1, OIOUBL 3 and Peppol BIS Billing 3.0 with the Danish CIUS, all UBL, identified by an OIOUBL profile, a Danish buyer electronic address scheme (`0184`, `0198`, `0096`), a buyer VAT number starting with `DK` or a buyer postal country of `DK`. See [Denmark — OIOUBL 2.1, OIOUBL 3 and Peppol BIS 3.0](denmark-oioubl-2-1-oioubl-3-and-peppol-bis-3-0.md).

## Country-specific fields

The Danish schema adds no fields beyond the e-invoicing fields common to every country schema. Its field set is identical to the Belgian, German, Romanian, Serbian and Norwegian schemas; `country_code` is `DK`.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
