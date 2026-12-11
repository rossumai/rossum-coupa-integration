---
title: "AP Base E-invoicing"
---

## Purpose of the document

This page describes how the AP Base processes structured electronic invoices (e-invoices) as opposed to PDF or scanned documents. It covers the e-invoice channels, the country queue model, the routing logic, and the status synchronisation back to Coupa.

The field-level mappings for each national format are documented in the subpages of [AP Base E-invoicing Mapping Specifications](e-invoicing-mapping-specifications.md). The extraction schemas used by the country queues are documented in the subpages of [AP Base Country Extraction Schemas](country-extraction-schemas.md).

## Why e-invoicing is different

In the classic AP Base flow a document arrives as a PDF (by email, upload, or API), its values are extracted by AI, and the resulting invoice is handed over to the Coupa Invoicing module ("Invoicing"). The document is the source of truth and extraction confidence drives automation.

With an e-invoice the data is already structured. There is nothing to extract — the values are read deterministically from the XML. What the AP process still needs is everything *around* extraction:

- validation of the invoice against master data (supplier, PO, contract, tax codes, payment terms),
- enrichment (account coding, unit of measure, line typing, service periods),
- the review step, where an AP clerk resolves anything that does not reconcile,
- and the export that hands the invoice over to Invoicing and optionally submits it there.

The AP Base therefore treats an e-invoice as a document whose captured values are populated by a mapping instead of by the AI engine, and then runs it through the same business logic as any other AP document.

> **Note:** Because the values arrive from a mapping rather than from AI prediction, the extraction confidence never blocks automation for these documents. The fields remain captured fields, so a reviewer can still correct them against the rendered document.

## E-invoice channels

E-invoices do **not** reach Document Intelligence directly from the network (Peppol access point or government portal). They arrive through one of three channels.

| Channel | Source of the files | Delivery to Document Intelligence | Status reported back to Invoicing |
|---|---|---|---|
| Invoicing native integration | **Sovos Clearance Retrieval** — Invoicing retrieves clearance e-invoices from government platforms and Peppol for selected countries (for example France, Poland, Belgium); **Buyer SFTP** — customer-managed XML feeds received by Invoicing over SFTP | Invoicing uploads the document set to the **E-invoicing Inbox** queue | Yes — through the Status Sync extensions |
| Certified marketplace partner | The partner obtains the files from the networks and government portals | The partner sends the files directly to the Document Intelligence API | No |
| Email | In some countries suppliers deliver e-invoices by email (for example Germany) | Email sent directly to a Document Intelligence address (recommended); the existing Coupa Inbox email address only for suppliers who already send to it | No |

### Invoicing native integration

Invoicing and Document Intelligence work as one process across the two Coupa modules:

1. Invoicing receives the e-invoice and stores it as an **Enrichable Document**.
2. A scheduled job in Invoicing uploads the XML (and any rendered PDF and supporting attachments) to the **E-invoicing Inbox** queue.
3. The XML is mapped into the extraction schema, the source country is determined, and the document is routed to the matching country queue.
4. The country queue runs the full AP Base business logic — matching, validation, enrichment and review.
5. The export pipeline hands the invoice back to Invoicing and, where enabled, submits it in Invoicing.
6. Throughout the process the document status is reported back onto the Enrichable Document.

The anchor of the process is therefore the e-invoice’s Enrichable Document in Invoicing, not the document being reviewed. Its id is stored on the document in the hidden `upload_id` field and is what the status synchronisation writes against. Enabling the channel on the Invoicing side is covered in the Integration Setup section (internal).

### Certified marketplace partners

A certified marketplace partner retrieves the e-invoices from the networks and government portals itself and uploads them through the Document Intelligence API. From that point the document is processed by the same mapping, routing and country-queue logic, and the invoice is handed over to Invoicing by the same export pipeline.

Because the document did not come through an Invoicing upload, it has no `upload_id`, and the status synchronisation skips it — there is no Invoicing record to update.

### Email

In some countries — for example Germany — suppliers deliver e-invoices by email. The document enters through the same email channels as any other invoice (see *Document flows* in [AP Base Technical Architecture](technical-architecture.md)). It is then processed by the same business logic and handed over to Invoicing by the same export pipeline. No status is reported back to an Invoicing record, because the document does not come through the Invoicing native integration.

> **Note:** Ask suppliers to send their invoices by email directly to a Document Intelligence address. Keep the Coupa Inbox email address only for suppliers who already send to it directly; never forward invoices to it from your own mailbox.

## Ingestion — the Coupa E-Invoicing extension

On the technical side, ingestion is performed by the **Coupa E-Invoicing** extension, a webhook subscribed to the `upload.created` event. The extension holds one configuration per supported national format. Each configuration has:

- a **trigger condition** — an XPath selector evaluated against the uploaded XML, plus `file_type: xml`. The first configuration whose selector matches determines how the file is read.
- a **field list** — for every schema field, one or more XPath selectors. The first selector that returns a value wins, so a configuration can express fallbacks (for example the Polish `P_2A` invoice number falling back to `P_2`).

Beyond plain node selection, a field mapping can:

- concatenate and normalise values, which is how multi-line addresses are folded into a single `sender_address` / `recipient_address` value and how a country prefix is prepended to a tax number,
- aggregate with XPath functions such as `sum()`, used for the Polish net and tax totals which are spread across numbered `P_13_*` / `P_14_*` elements,
- translate a code list into the schema enumeration via a `mapping` table — for example the KSeF `RodzajFaktury` document kind, where `KOR`, `KOR_ROZ` and `KOR_ZAL` become `credit_note` and `VAT`, `ROZ`, `UPR` and `ZAL` become `tax_invoice`, or the FatturaPA `TipoDocumento`, where `TD04` and `TD08` become `credit_note`,
- normalise a value in XPath alone — the currency code, for example, is lower-cased with `translate()` and matched directly against the schema's currency options, rather than being translated through a code list,
- assign a literal, which is how `source_country` is set per configuration.

Fields the target schema does not contain are skipped rather than failing the import, so one configuration can serve queues with slightly different schemas.

## Format coverage

The extension currently activates nine configurations, one per format and country:

| Configuration | Format | Trigger | Country |
|---|---|---|---|
| KSeF FA (3) | Polish National e-Invoice System, v1 | `Faktura` | PL |
| UBL 2.1 / RO-CIUS | UBL Invoice / CreditNote in the Romanian e-Factura profile | `Invoice` or `CreditNote` identified as Romanian (see below) | RO |
| UBL 2.1 / Peppol BIS 3.0 | UBL Invoice / CreditNote | `Invoice` or `CreditNote` identified as French (see below) | FR |
| UBL 2.1 / Peppol BIS 3.0 | UBL Invoice / CreditNote | `Invoice` or `CreditNote` identified as Belgian (see below) | BE |
| UBL 2.1 / Peppol BIS 3.0 | UBL Invoice / CreditNote | `Invoice` or `CreditNote` identified as German (see below) | DE |
| UN/CEFACT CII | Cross Industry Invoice (X-Rechnung, ZUGFeRD, Factur-X) | `CrossIndustryInvoice` identified as German (see below) | DE |
| UN/CEFACT CII | Cross Industry Invoice (Factur-X) | `CrossIndustryInvoice` identified as French (see below) | FR |
| FatturaPA v1.2 | Italian electronic invoice exchanged through the SDI | `FatturaElettronica` | IT |
| CFDI 4.0 | Mexican digital tax receipt stamped by the SAT | `Comprobante` in the CFDI 4.0 namespace, with `TipoDeComprobante` `I` (income) or `E` (expense) | MX |

UBL and CII are used in several markets, so the trigger condition of each UBL and CII configuration identifies the country. It checks the signals below in this order and takes the first signal that names a supported country; a later signal is looked at only when no earlier one does:

| Signal | Read from (UBL / CII) | Values |
|---|---|---|
| 1. Profile | `CustomizationID` / `GuidelineSpecifiedDocumentContextParameter/ID` | contains `xrechnung` → DE; contains `CIUS-RO` → RO |
| 2. Buyer electronic address scheme | buyer `EndpointID/@schemeID` / buyer `URIUniversalCommunication/URIID/@schemeID` | DE: `0204`, `9930`; FR: `0009`, `0002`, `0225`, `9957`; BE: `0208`, `9925`; RO: `9947` |
| 3. Buyer VAT number prefix | buyer `PartyTaxScheme/CompanyID` (tax scheme `VAT`) / buyer `SpecifiedTaxRegistration/ID` (scheme `VA`) | `DE`, `FR`, `BE`, `RO` |
| 4. Buyer postal country | buyer `PostalAddress/Country/IdentificationCode` / buyer `PostalTradeAddress/CountryID` | `DE`, `FR`, `BE`, `RO` |

For example, an XRechnung sent to a buyer with a French VAT number goes to Germany, because the profile is checked first. As every configuration applies the same order, at most one of them matches a file.

There is deliberately no catch-all configuration. A UBL or CII document whose signals name no supported country matches nothing and stays in the Inbox unmapped, rather than being attributed to a country it did not come from. CII configurations exist for Germany and France only, so a Cross Industry Invoice whose first signal names Belgium or Romania matches nothing either.

A UBL document with a `CreditNote` root element is always read as a credit note, whatever its type code. On an `Invoice` root (and in CII) the type codes `81`, `83`, `381`, `396` and `532` mark a credit note.

The Polish, Italian and Mexican formats are national, so their root element alone identifies the country. The Mexican configuration additionally accepts only CFDI 4.0 receipts of type income (`I`) or expense (`E`): payment receipts (`P`), transfer receipts (`T`) and payroll receipts (`N`) are not invoices, match nothing and stay in the Inbox unmapped.

## The E-invoicing Inbox queue

All e-invoices land in a single **E-invoicing Inbox** queue before they reach a country queue. The Inbox is a triage queue, not a processing queue. Its schema is a deliberately small subset of the AP schema — the header, supplier, customer, amounts, charges and line item fields that the mappings populate, and nothing else. There are no matching fields, no calculated export fields and no export pipeline mapping.

The Inbox exists so that:

- one upload target serves every country, which keeps the Coupa side of the configuration simple,
- the source country can be determined from the document itself rather than from the upload target,
- a document in an unexpected or unsupported format is visible in one place instead of failing silently.

The Inbox schema is documented in [AP Base E-invoicing Inbox Schema](e-invoicing-inbox-schema.md).

## Routing to the country queues

Routing is implemented with rules on the Inbox queue. Each rule fires on the `annotation_confirmed` event, tests the `source_country` field, and moves the document to the matching country queue with re-import enabled:

| Rule | Condition | Target queue |
|---|---|---|
| Move to BE queue | `field.source_country == 'BE'` | AP Documents - BE |
| Move to DE queue | `field.source_country == 'DE'` | AP Documents - DE |
| Move to FR queue | `field.source_country == 'FR'` | AP Documents - FR |
| Move to PL queue | `field.source_country == 'PL'` | AP Documents - PL |
| Move to IT queue | `field.source_country == 'IT'` | AP Documents - IT |
| Move to MX queue | `field.source_country == 'MX'` | AP Documents - MX |
| Move to RO queue | `field.source_country == 'RO'` | AP Documents - RO |

Re-import is required because the country schema is much richer than the Inbox schema. On arrival in the country queue the document is processed from the beginning: the values carried over from the Inbox are kept, the formula fields are evaluated, and matching against the master data runs for the first time.

> **Warning:** Routing happens on confirmation, which means an e-invoice is seen twice by a reviewer in the worst case — once in the Inbox and once in the country queue. In a production configuration the Inbox is expected to confirm automatically, because every value in the Inbox schema comes from the mapping and no rule blocks it. If documents queue up in the Inbox for review, check the Inbox automation settings before assuming a mapping problem.

## Country queues

Each supported country — Belgium, Germany, France, Poland, Italy, Mexico and Romania — has its own queue and its own copy of the extraction schema. Every country queue is set to the locale of its market (`nl_BE`, `de_DE`, `fr_FR`, `pl_PL`, `it_IT`, `es_MX`, `ro_RO`), which governs how dates and numbers are read from PDF documents sent to that queue. The country schemas derive from the AP Base line-level taxation schema and add only what the market requires — see [AP Base Country Extraction Schemas](country-extraction-schemas.md).

A country queue is a full AP processing queue. It carries the complete AP Base logic: supplier and customer identification, PO and contract matching, tax coding, payment terms and early payment discount, duplicate handling, tagging and the export pipeline. Invoices for that country that arrive as PDF can use the same queue and go through the same logic.

Queues for PDF documents only, such as **AP Documents - US**, are outside this flow: they have no e-invoice format, no routing rule and no status synchronisation.

## Status synchronisation back to Coupa

Because Invoicing keeps the e-invoice as an **Enrichable Document** from the moment it receives it — the invoice itself is created later by Document Intelligence — the Enrichable Document has to be kept informed of what happens to the document in Document Intelligence. Two instances of the **Coupa E-Invoicing Status Sync** extension do this: one bound to the seven country queues (BE, DE, FR, PL, IT, MX, RO) and one bound to the Inbox. Both subscribe to `annotation_status.changed` and update the Enrichable Document whose id the document carries in `upload_id`.

The document status is translated to a Coupa external status:

| Document Intelligence status | Coupa `external_status` | Also sets `status: not_completed` |
|---|---|---|
| `to_review` | `reviewing` | no |
| `postponed` | `postponed` | no |
| `exported` | `exported` (with the Coupa invoice id) | no |
| `rejected` | `rejected` | yes |
| `deleted` | `deleted` | yes |
| `failed_export` | `export failed` | yes |
| `failed_import` | `import failed` | yes |

The Inbox instance uses the same map without the `exported` and `rejected` entries, because documents leave the Inbox by routing rather than by export.

Documents without an `upload_id` are skipped — they did not arrive through a Coupa upload, so there is no Coupa record to update. This is what allows PDF documents and e-invoices to share a queue.

Once Document Intelligence reports the invoice id after the export, the Enrichable Document moves to its final state and accepts no further status updates. Later status changes of the document (for example a deletion after the export) are therefore not recorded; Invoicing answers that the document is not found, and the extension logs a warning instead of failing.

The Coupa base URL and OAuth client id are read from the `coupa_api_base_url` and `oauth_client_id` schema fields when the queue's schema has them, and fall back to the extension settings otherwise. The country schemas carry both fields. The Inbox schema carries only `oauth_client_id`, so the Inbox instance takes the client id from the schema and the base URL from its own settings. This keeps the queue as the single source of truth for its Coupa instance, matching how the export pipeline resolves the same values.

## Country-specific handling

### Poland — KSeF

Poland's national system introduces two mechanics that no other supported market needs, so the Polish schema carries a dedicated KSeF section:

- **KSeF identifier and offline invoices.** An invoice issued while the issuer is offline does not yet carry a KSeF number. The `KSeF Offline Invoice (PL)` rule raises a blocking validation error while `ksef_offline_invoice` is true, so the document cannot be confirmed until the KSeF ID has been assigned and the document updated.
- **Verification codes.** The `Get Barcodes - KSeF PL` extension runs on `annotation_content.initialize` and populates the QR/barcode values that the Polish rules require. It is bound to the Polish queue only.

### Germany

Germany is served by two configurations, because both syntaxes are in real use — UBL (X-Rechnung) and CII (X-Rechnung CII profile and ZUGFeRD). Both map into the same German schema and queue. An XRechnung profile identifies a German invoice in either syntax before any other signal is checked.

### France

France is served by UBL (Peppol BIS 3.0) and CII (Factur-X). The French schema additionally carries the electronic address and party identifier fields for both trading parties, which Peppol uses for routing and which French compliance requires to be retained.

### Italy — FatturaPA

Italian invoices are exchanged through the national Sistema di Interscambio (SDI) in the FatturaPA format, which the Italian configuration reads. Two Italian mechanics are carried into the schema:

- **Split payment (*****scissione dei pagamenti*****).** When any VAT summary of the invoice declares VAT chargeability `S`, the mapping sets `split_payment_mechanism` to true, and it is passed to Invoicing as `split-payment-mechanism`.
- **VAT nature codes.** Lines without VAT carry a *Natura* code (`N1`–`N7` and their sub-codes). The mapping translates it into the exempt, reverse-charge and out-of-scope indicators, and into a readable tax description.

A FatturaPA file may carry several invoice bodies in one batch. The configuration reads the first body only.

### Mexico — CFDI

Mexican invoices are CFDI 4.0 digital tax receipts, stamped by the tax authority (SAT). The invoice number is the stamp's fiscal UUID (`TimbreFiscalDigital/@UUID`); the issuer's series and folio are kept separately. The Mexican schema carries a dedicated **CFDI** section for the receipt attributes the SAT requires (series, folio, use of CFDI, form and method of payment, place of issue, confirmation code and type of relationship), and these are passed to Invoicing.

A receipt is treated as a credit note when it is an expense receipt (`E`) or when it relates to earlier CFDIs as a credit note for related documents (`TipoRelacion` `01`) or for returned goods (`03`). The credit reason reads “Credit note for returned goods” for `03` and “Credit note for related documents” for `01`; when both relations are present, `03` wins. **Net Total** (`amount_total_base`) is the receipt’s `SubTotal` minus its `Descuento` (discount).

### Romania — RO-CIUS (e-Factura)

Romanian invoices are exchanged through the national e-Factura system in the RO-CIUS profile of UBL 2.1, which one UBL configuration reads. A `CIUS-RO` profile identifies a Romanian invoice before any other signal; otherwise the Romanian buyer electronic address scheme (`9947`), VAT number prefix or postal country does (see *Format coverage* above). Romania has no CII configuration. The field mapping is specified in Romania — RO-CIUS (e-Factura), the Romanian schema in AP Base Romania (RO) Extraction Schema.

## Export

E-invoices are exported by the same pipeline as any other AP Base document. See the Export pipeline section of [AP Base Technical Architecture](technical-architecture.md).

The full five-stage pipeline runs on every country queue, including the stage that submits the invoice. Whether a particular document is submitted or left as a draft is decided by the AP Base submission logic on the document itself, not by which country queue it is in.

The E-invoicing Inbox has no export pipeline. Documents leave it by routing to a country queue, and it is the country queue whose export pipeline hands the invoice over to Invoicing.
