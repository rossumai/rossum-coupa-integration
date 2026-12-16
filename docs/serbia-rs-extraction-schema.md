---
title: "AP Base Serbia (RS) Extraction Schema"
---

This is the schema of the **AP Documents - RS** queue (workspace **Serbia**). It processes Serbian AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue. The queue locale is sr_Latn_RS (Serbian, Latin script).

**E-invoice format mapped into this schema:** UBL 2.1 in the SRBDT profile of SEF, the Serbian national e-invoicing system, identified by an SRBDT profile, a Serbian buyer electronic address scheme (`9948`), a buyer VAT number starting with `RS` or a buyer postal country of `RS`. See [Serbia — SEF e-Faktura (UBL 2.1 / SRBDT)](serbia-sef-e-faktura-ubl-2-1-srbdt.md).

## Country-specific fields

The Serbian schema adds no fields beyond the e-invoicing fields common to every country schema. Its field set is identical to the Belgian, German and Romanian schemas; `country_code` is `RS`.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
