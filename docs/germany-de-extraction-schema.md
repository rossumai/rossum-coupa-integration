---
title: "AP Base Germany (DE) Extraction Schema"
---

This is the schema of the **AP Documents - DE** queue. It processes German AP documents, both structured e-invoices received through Coupa and PDF documents sent directly to the queue.

**E-invoice formats mapped into this schema:** two syntaxes, because both are in real use in the German market.

- UBL 2.1 / Peppol BIS 3.0, identified by an X-Rechnung profile, a German buyer electronic address scheme (`0204`, `9930`), a buyer VAT number starting with `DE` or a buyer postal country of `DE` — the X-Rechnung UBL profile.
- UN/CEFACT Cross Industry Invoice, identified by the same signals (the X-Rechnung guideline, the German buyer electronic address schemes, the buyer VAT number, the buyer postal country) — the X-Rechnung CII profile and ZUGFeRD.

Both map into this single schema and queue. See [Germany — X-Rechnung and ZUGFeRD](germany-x-rechnung-and-zugferd.md).

## Country-specific fields

The German schema adds no fields beyond the e-invoicing fields common to every country schema. Its field set is identical to the Belgian schema; the two differ only in the formats mapped into them — Germany accepts both UBL and CII, Belgium UBL only.

## Export

The export pipeline runs all five stages on this queue: it hands the invoice over to Invoicing, attaches the original file, the link back to the source document and its review history, and any supplementary files, and submits the document where the AP Base submission logic evaluates it as ready. That logic, not the queue, decides for each document whether the invoice is submitted or left as a draft.

## What this page does not repeat

This schema is derived from [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md). Every field not listed above behaves exactly as documented there, including all matching, calculated and export fields, and the shared e-invoicing fields listed in [AP Base Country Extraction Schemas](country-extraction-schemas.md).
