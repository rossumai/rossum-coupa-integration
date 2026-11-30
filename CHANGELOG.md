# Changelog

All notable changes to the Coupa Integration Baseline (CIB) will be documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.3.0] - 2026-11-30

CIB has no update or upgrade path between versions. A deployed CIB becomes
an independent fork, so 2.3.0 is for new deployments; existing 2.2.x and
earlier deployments are not upgraded.

### Added
- `Description Too Long (Line Items) (CIB)` and
  `Description Too Long (No Line Items) (CIB)` rules on all nine AP queues.
  The export formulas cut descriptions to 1550 characters (see below), so
  these rules catch a value that was entered by hand in `item_description_export`
  / `description_export` and is longer than 1550 characters. They show an
  error and block automation.

### Changed
- `Coupa E-Invoicing`: country routing for UBL (BE, DE, FR, RO) and CII
  (DE, FR) no longer relies on the buyer's postal country alone. The buyer's
  country is now taken from the first of these that applies:
  1. the document's format ID (`CustomizationID` in UBL, the guideline ID in
     CII): `xrechnung` means DE, `CIUS-RO` means RO;
  2. the buyer's electronic address scheme: `0204` / `9930` DE,
     `0009` / `0002` / `0225` / `9957` FR, `0208` / `9925` BE, `9947` RO;
  3. the country prefix of the buyer's VAT ID;
  4. the buyer's postal country, as before.
- `deploy/cib_target.yaml` regenerated to include the two new rules.
  `cib_target_secrets.json`, `hooks.csv` and `required_scopes.json` are
  unchanged, so no new secrets, service URLs or Coupa OAuth scopes are needed.

### Fixed
- **Contract-backed invoices.** `Export Mapping - Line Level Taxation` and
  `Export Mapping - Header Level Taxation` now send the contract to Coupa by
  `id` instead of `number`. `MDH - Main` matches an open contract (`approved`
  or `published`) first and falls back to any status, maps the contract `id`,
  and shows the status in the label. An amended contract keeps its number, so
  several Coupa contracts can share one; the warning now asks the user to
  select the right one.
- `backing_document`: a `published` contract now counts as contract-backed,
  not only an `approved` one.
- `recipient_export`: the Coupa id is exported as an integer, so a matched
  value such as `2.0` no longer exports as `"2.0"`.
- `sender_export`, `sender_name_export`, `recipient_export` and
  `recipient_name_export`: a contract-backed document whose contract has no
  supplier or customer now falls back to the PO line or the document. Before,
  it exported an empty value.
- `description_export` and `item_description_export` cut descriptions to
  Coupa's limit of 1550 characters and end them with ` [truncated]`. Before,
  a longer description failed the export (CD-628429).
- `Coupa E-Invoicing`, CFDI 4.0 (MX): `credit_reason` had `TipoRelacion`
  `01` and `03` swapped. `03` now maps to returned goods, `01` to related
  documents.
- `MDH - Main`: the requestor email comes from a projected `requestor-email`
  field (from `requisition-header.requested-by.email`), which is an empty
  string when that email is missing.

---

## [2.2.1] - 2026-11-23

### Fixed
- `AP Documents - RO`: the queue carried a cluster-internal `rir_url`
  (`http://morgan-api.prod-rir.svc.cluster.local`), which made deploying 2.2.0
  fail. It is now `null`, like every other CIB queue.
- `deploy/` assets are unchanged.

---

## [2.2.0] - 2026-11-23

CIB has no update or upgrade path between versions. A deployed CIB becomes
an independent fork, so 2.2.0 is for new deployments; existing 2.1.x and
2.0.x deployments are not upgraded.

### Added
- **Romania.** `8. Romania` workspace with an `AP Documents - RO` queue on the
  shared line-level engine, and a `Move to RO queue` rule on the E-invoicing
  Inbox. `Coupa E-Invoicing` gains a UBL 2.1 / RO-CIUS (ANAF e-Factura)
  mapping that sets `source_country` to `RO`. It is selected when the
  `CustomizationID` contains `CIUS-RO` or the buyer's country is `RO`, and is
  evaluated before the other UBL mappings. Document type, PO and contract
  references, contact and payment details are written into `notes_manual` in
  Romanian, and VAT-exemption reasons into each line's `item_tax_description`.
- The RO queue is attached to the same baseline hooks and business rules as
  the other country queues. `Get Barcodes - KSeF PL` stays on the PL queue
  only.

### Fixed
- **Business rules on the IT and MX queues.** In 2.1.0 the 44 baseline
  business rules were not assigned to `AP Documents - IT` and
  `AP Documents - MX`, so documents on those queues were not validated by
  them. All 44 rules are now assigned to the IT, MX and RO queues.

### Changed
- `AP Documents - MX` schema: removed the hidden, unused `barcode_qrcode`
  multivalue. Only `Get Barcodes - KSeF PL` fills it, and that hook is not on
  the MX queue.
- `deploy/cib_target.yaml` regenerated to include the Romania workspace,
  queue, schema, inbox and the `Move to RO queue` rule.
  `cib_target_secrets.json`, `hooks.csv` and `required_scopes.json` are
  unchanged, so no new secrets, service URLs or Coupa OAuth scopes are needed.

---

## [2.1.0] - 2026-11-05

CIB has no update or upgrade path between versions. A deployed CIB becomes
an independent fork, so 2.1.0 is for new deployments; existing 2.0.x
deployments are not upgraded.

### Added
- **Italy.** `6. Italy` workspace with an `AP Documents - IT` queue on the
  shared line-level engine, and a `Move to IT queue` rule on the E-invoicing
  Inbox. `Coupa E-Invoicing` gains a `FatturaElettronica` (FatturaPA) mapping
  that sets `source_country` to `IT`; `TD04` / `TD08` map to credit notes.
- **Mexico.** `7. Mexico` workspace with an `AP Documents - MX` queue on the
  shared line-level engine, and a `Move to MX queue` rule on the E-invoicing
  Inbox. `Coupa E-Invoicing` gains a CFDI 4.0 `Comprobante` mapping
  (`TipoDeComprobante` `I` or `E`) that sets `source_country` to `MX`.
  - New `cfdi_section` on the MX queue and the Inbox: `series`, `folio_number`,
    `use_of_invoice`, `form_of_payment`, `payment_method`, `issuance_place`,
    `confirmation`, `type_of_relationship`.
  - `Export Mapping - Line Level Taxation` sends these as `series`,
    `folio-number`, `use-of-invoice`, `form-of-payment`, `payment-method`,
    `issuance-place`, `confirmation` and `type-of-relationship` when they are
    set.
- `item_po_line_number` line-item field on every queue, an engine field on
  both extraction engines, and mapped from the e-invoice XML.
- Nine new engine fields on `AP Documents - line level taxation` (the CFDI
  fields above plus `item_po_line_number`) and one on
  `AP Documents - header level taxation` (`item_po_line_number`).
- The IT and MX queues are attached to the same baseline hooks and business
  rules as the other country queues. `Get Barcodes - KSeF PL` stays on the
  PL queue only.

### Changed
- `Coupa E-Invoicing`: UBL and CII selectors for `Invoice` and `CreditNote`
  are merged into single expressions. Seller/buyer tax and party IDs, the
  currency code and the credit-note reason now resolve with an explicit
  fallback order.
- `Coupa E-Invoicing`: the currency code is now lowercased directly from the
  XML instead of going through a fixed 16-currency mapping table, so a
  currency outside that table is no longer mapped to `other`.
- E-invoicing Inbox schema: `source_country` is now required. `currency`,
  `charge_amount` and `charge_type` are no longer required on the Inbox.
- `deploy/cib_target.yaml` regenerated to include the new workspaces, queues,
  schemas, inboxes, rules and engine fields. `cib_target_secrets.json`,
  `hooks.csv` and `required_scopes.json` are unchanged, so no new secrets,
  service URLs or Coupa OAuth scopes are needed.

---

## [2.0.1] - 2026-09-24

### Fixed
- `Coupa E-Invoicing`: the `UN/CEFACT CII - France` mapping now triggers only
  when the buyer's `CountryID` is `FR`. Previously it matched any CII invoice.
- `deploy/required_scopes.json` was not valid JSON in 2.0.0, so the CIB init
  script skipped the Coupa credential scope check. Restored.

---

## [2.0.0] - 2026-09-24

Major release. CIB 2.0 is a **fresh install only** — there is no in-place upgrade
path from 1.x. Deploy it into a clean organisation.

### Added
- **E-invoicing.** An `E-invoicing Inbox` queue that parses inbound e-invoice XML
  (KSeF, UBL, CII, ZUGFeRD/X-Rechnung, Factur-X) via the `Coupa E-Invoicing` hook
  and routes each document to a country queue.
- **Country AP queues** for Belgium, Poland, France and Germany, sharing the
  baseline schema plus the fields their market requires.
- `Coupa E-Invoicing Status Sync` and `… - Inbox` hooks, reporting Rossum
  annotation status back to Coupa's `invoice_enrichable_documents` endpoint.
- `Get Barcodes - KSeF PL` hook for Polish KSeF barcode retrieval.
- 21 fields on the line-level baseline queue that previously existed only on the
  country queues, so the shared line-level export mapping resolves everywhere.
  Twenty are captured with `score_threshold: 0.0` and no pretrained seed;
  `type_of_receipt` is a `data` field written from the e-invoice XML.
- `deploy/` — the deploy file, secrets template, `hooks.csv` and
  `required_scopes.json` that the CIB init script consumes. Previously these
  lived in the init-script repository and had to be kept in sync by hand.
  They are generated from this release's `cib-org/` tree, so they always match it.

### Changed
- **Export rewritten onto the Request Processor.** The eight REST-API-export and
  data-value-extractor webhooks (`Create Draft`, `Attach Image Scan`,
  `Attach Rossum URL`, `Submit document` and their four `- parse response`
  partners) are replaced by five serverless `Export Pipeline - N.` functions
  chained with `run_after`. They carry no per-cluster URL, so a deployment no
  longer has to point them at the right region.
  - New stage: `Export Pipeline - 4. Attach Supplementary Files`.
  - API responses now land in `document_relations` instead of schema fields;
    `Handle Coupa Responses` reads them from there and gates the submit step on
    `sf_submit_for_approval`.
- **Extraction engines rebuilt** as `AP Documents - line level taxation` (63
  fields, serving the baseline line queue, the inbox and the four country
  queues) and `AP Documents - header level taxation` (41 fields). All Coupa
  pretrained field bindings carry over from 1.x unchanged.
- Schema reorganised: `coupa_technical_fields` is split into `Export Pipeline`,
  `Submission Control`, `Validation & Tags` and `Header Queue Compatibility`.
- Business rule names no longer carry the `TEST - ` prefix.
- `MDH - Coupa Invoice Check` takes its Coupa URLs as literals rather than from
  the removed `oauth_url` / `create_draft_url` schema fields. The init script
  rewrites both at deploy time.
- `contract_number_normalized` no longer strips non-alphanumeric characters. The
  MDH contract lookup matches Coupa's `number` exactly, so stripping broke any
  contract number containing a separator.

### Removed
- 13 export-plumbing schema fields superseded by the Request Processor:
  `api1_status`, `api{1,2,3,4}_response_body`, `api{2,3,4}_url`,
  `api{2,4}_gate`, `oauth_url`, `create_draft_url`.

### Unchanged from 1.1.0
All 48 baseline business rules keep their trigger conditions and actions
byte-for-byte, every shared schema formula is identical, and `MDH - Main` and
`MDH - Tax Codes` — which carry the PO, supplier and customer matching cascades
— are unchanged.

---

## [1.1.0] - 2026-06-19

### Changed
- Import hooks: changed sorting from `created_at` to `id` for more reliable ordering on bulk-imported data (applies to all 12 Coupa Webhook Import hooks)

---

## [1.0.0] - 2026-06-17

### Added
- Initial public release of the Coupa Integration Baseline (CIB)
