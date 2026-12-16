# Changelog

All notable changes to the Coupa Integration Baseline (CIB) will be documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [3.1.0] - 2026-12-16

CIB has no update or upgrade path between versions. A deployed CIB becomes
an independent fork, so 3.1.0 is for new deployments; existing 3.0.0 and
earlier deployments are not upgraded.

### Added
- **Serbia**. `Serbia` workspace with an `AP Documents - RS` queue, a copy of
  the RO queue (line-level taxation engine, the same hooks and business
  rules), `country_code` `RS`, locale `sr_Latn_RS`; it trains the line-level
  engine like the other country queues. A `Move to RS queue` rule on the
  E-invoicing Inbox. `Coupa E-Invoicing` gains a UBL 2.1 / SRBDT (SEF
  e-Faktura) mapping that sets `source_country` to `RS`, aligned with Coupa's
  RS mapping: Serbian document type labels and tax category texts, the
  supplier note as Coupa writes it, the date of supply from `TaxPointDate`
  (else the delivery date), and the line description from the item name and
  description. The PO number is read as Coupa reads it: from
  `OrderReference`, else from `PaymentMeans/PaymentID`, which also goes to
  *Payment Order Reference*.
- **Norway**. `Norway` workspace with an `AP Documents - NO` queue, a copy of
  the RS queue (line-level taxation engine, the same hooks and business
  rules), `country_code` `NO`, locale `nb_NO`; it trains the line-level
  engine like the other country queues. A `Move to NO queue` rule on the
  E-invoicing Inbox. `Coupa E-Invoicing` gains a UBL 2.1 / EHF 3.0 (Peppol
  BIS Billing 3.0) mapping that sets `source_country` to `NO`, aligned with
  Coupa's NO mapping: English document type labels and the supplier note as
  Coupa writes it; the supplier's tax number as Coupa forms it (a Norwegian
  VAT number without the `NO` prefix and with `MVA`, else the organisation
  number with `MVA`), the buyer's from its organisation number (else its VAT
  number, the same way); zero-rated lines (category `Z`) are tax exempt; the
  tax description is the exemption reason followed by the category text; the
  date of supply from the delivery date only; the original invoice of a
  credit note only for the credit note type codes.
- **Denmark**. `Denmark` workspace with an `AP Documents - DK` queue, a copy
  of the NO queue (line-level taxation engine, the same hooks and business
  rules), `country_code` `DK`, locale `da_DK`; it trains the line-level
  engine like the other country queues. A `Move to DK queue` rule on the
  E-invoicing Inbox. `Coupa E-Invoicing` gains one mapping for the three
  formats Danish suppliers send (OIOUBL 2.1, OIOUBL 3 and Peppol BIS Billing
  3.0) that sets `source_country` to `DK`, aligned with Coupa's DK mapping:
  Danish document type labels and the supplier note as Coupa writes it; the
  supplier's tax number without spaces, the buyer's from its CVR number (else
  its VAT or legal entity number); the requester from the buyer reference;
  the FIK payment reference (payment means 93) as Coupa forms it; the
  original invoice of a credit note only for the credit note type codes.
  Where Coupa's mapping reads only one format's way, CIB reads all three: the
  line tax rate from the line's tax category or its line tax total, the
  OIOUBL 2.1 tax categories (`StandardRated`, `ZeroRated`, `ReverseCharge`)
  as well as the EN 16931 ones (zero-rated and exempt lines are tax exempt),
  the due date from the payment means when there is no `DueDate`, and the
  OIOUBL 2.1 net amount as the total less the tax (OIOUBL 2.1's
  `TaxExclusiveAmount` is the tax amount).
- **United Arab Emirates**. `United Arab Emirates` workspace with an `AP
  Documents - AE` queue, a copy of the DK queue (line-level taxation engine,
  the same hooks and business rules), `country_code` `AE`, locale `ar_AE`
  (Rossum has no `en_AE`); it trains the line-level engine like the other
  country queues. A `Move to AE queue` rule on the E-invoicing Inbox. `Coupa
  E-Invoicing` gains a PINT AE mapping (Peppol PINT, UAE specialisation,
  which UAE suppliers send under the UAE e-invoicing mandate) that sets
  `source_country` to `AE`, aligned with Coupa's AE mapping: English document
  type labels and the supplier note as Coupa writes it (with the tax
  exemption reason codes), the date of supply from the tax point date, the
  credit reason from the discrepancy response's description or reason code,
  the line tax from the line's VAT amount (`ItemPriceExtension`), the line
  tax category from the line's tax subtotal or its item, only `E` tax exempt,
  and the line service period. Where Coupa's mapping doesn't fit PINT AE, CIB
  reads it as PINT AE defines it: the tax total and the line VAT only in the
  invoice's currency (an invoice not in AED also states its tax in AED), the
  original invoice of every credit note (including self-billing ones), labels
  for the PINT AE document types Coupa doesn't know (480, 389, 261), and the
  line description with the item description only when it differs from the
  name (PINT AE requires one, which often repeats the name; as DK).
- **Invoice From and Ship From addresses from e-invoices**. Two hidden
  fields, `invoice_from_address_json` (*Invoice From Address (XML)*) and
  `ship_from_address_json` (*Ship From Address (XML)*), on the E-invoicing
  Inbox, the country queues and the line-level taxation template, with engine
  fields on the line-level taxation engine. `Coupa E-Invoicing` fills them
  from the supplier's address in the e-invoice, with the parts Coupa's
  mappings read (street, city, postal code, the state for AE, country; RO, RS
  and AE with Coupa's placeholders for a missing street or postal code), and
  both Export Mapping hooks send them as `invoice-from-address` /
  `ship-from-address`. Coupa uses the supplier address with exactly these
  parts or adds one. An address is sent only when it has a street, city,
  postal code and an ISO 3166-1 country code (Coupa requires them, and can't
  store an address with another country code). Invoice From for every format
  except CFDI (KSeF: Polish suppliers only), Ship From for the UBL formats
  and CII France, as Coupa. PDF documents send neither.
- **Delivery number**. `delivery_number` (*Delivery Number*) after the
  delivery date, from the despatch advice reference (BT-16) of UBL and CII
  e-invoices, exported as `delivery-number`.
- **Service period in Coupa's period fields**. The header service period
  (`sp_date_start`, `sp_date_end`) is read from the e-invoice's invoice
  period (UBL `InvoicePeriod`, CII `BillingSpecifiedPeriod`, KSeF `OkresFa`),
  and both Export Mapping hooks send the header and line service periods as
  `period-start-date` / `period-end-date` as well (the invoice API ignores
  the line `start-date` / `end-date` unless the instance has custom fields of
  these names).

### Changed
- **Workspaces without order numbers.** `Inbox`, `Belgium`, `Poland` …
  `United Arab Emirates` instead of `1. Inbox`, `2. Belgium` … `13. United
  Arab Emirates`: Rossum lists workspaces by name, so `10. Serbia` came
  before `2. Belgium`. Queue names are unchanged.
- **E-invoice routing knows Serbia's signals**. Every UBL and CII trigger of
  `Coupa E-Invoicing` also lists RS's: the SEF profile (`mfin.gov.rs`), the
  buyer endpoint scheme 9948 and an `RS` VAT number. A UBL invoice with one
  of them now goes to the RS queue (by the strongest signal, as for the other
  countries), not by the buyer's postal country.
- **E-invoice routing knows Norway's signals**. Every UBL and CII trigger of
  `Coupa E-Invoicing` also lists NO's: the buyer endpoint scheme 0192 (EHF
  3.0 uses the Peppol BIS profile, so NO has none of its own) and a `NO` VAT
  number. A UBL invoice with one of them now goes to the NO queue (by the
  strongest signal, as for the other countries).
- **E-invoice routing knows Denmark's signals**. Every UBL and CII trigger of
  `Coupa E-Invoicing` also lists DK's: the OIOUBL profiles (`OIOUBL-2`,
  `oioubl.dk`), the buyer endpoint schemes 0184 (CVR), 0198 (SE number) and
  0096 (P number) and a `DK` VAT number. A UBL invoice with one of them now
  goes to the DK queue (by the strongest signal, as for the other countries).
- **E-invoice routing knows the UAE's signals**. Every UBL and CII trigger of
  `Coupa E-Invoicing` also lists AE's: the PINT AE profile (`@ae-`, billing
  and self-billing), the buyer endpoint scheme 0235 (UAE TIN) and a UAE TRN
  (VAT number without country prefix: 15 digits starting with 1 and ending
  with 03). A UBL invoice with one of them now goes to the AE queue (by the
  strongest signal, as for the other countries).
- **Lines of a non-PO document are amount lines**. `item_line_type` is
  `InvoiceAmountLine` for every line of an invoice or credit note that isn't
  PO-backed (`po_backed` `false`, contract-backed documents included), and
  `line_type` likewise for a document without line items, so Coupa gets the
  line's net as its price, without a quantity or unit of measure (and makes a
  credit-note amount line a price adjustment). PO-backed documents keep
  quantity lines (a line without its PO line too, so the user can still pair
  it; an unlinked credit-note line stays an "other" credit); a credit-note
  line linked to its original takes the original's type. `item_price_export`,
  `item_credit_type` and `credit_type` recognise amount lines by the line
  type.
- **Combined addresses with postal code, state and country**.
  `sender_address` and `recipient_address` from e-invoices read "street,
  postal code city[, state], country code", which supplier matching searches
  too. CFDI's supplier address is the place of issue's postal code and `MX`
  (the buyer's stays its postal code).
- **E-invoice mappings aligned with Coupa's current XSLTs**: the supplier
  note on one line (RO, RS, AE, France UBL and CII, Germany UBL), the RS line
  service period from the line's `InvoicePeriod`, and the Germany UBL payment
  terms from `PaymentTerms/Note`.
- **Customer-facing comments, notes and descriptions**. No internal
  references in what a customer's admin sees, and no behaviour change: the
  ticket references in three *MDH - Main* match notes are removed; both *Coupa
  E-Invoicing Status Sync* hooks no longer cite a design document or
  "Confirmed with Coupa"; *Metadata Propagator* describes what it fills
  instead of a copied example, without commented-out `print` lines; the
  *Export Pipeline - 4* and *5* descriptions have their step numbers right
  and name the Submit condition in field terms; the *MDH - Tax Codes*
  memorized query notes are reworded; the hidden
  `service_period_dates_parsed`, `service_period_item_dates_parsed` and
  `epd_info` descriptions say how to switch the field to Reasoning, before
  the prompt to use (Rossum reads a reasoning field's prompt from its
  `prompt` attribute, not the description). The Export Pipeline hooks'
  `read_more_url` and guide stay as the Store template *Export Pipeline -
  Request Processor* has them.

### Fixed
- **Negative lines and quantities or prices of 0 on invoices**. A negative
  line on a tax invoice (e.g. returned deposits, −296 × 0.25) was sent to
  Coupa as positive: the quantity lost its sign, the price kept the captured
  one. It now gets the sign on the quantity and its unit price unsigned, as
  credit-note lines do (`item_quantity_export`, `item_price_export`); without
  a captured line total, unit price × quantity is negative when the captured
  price or quantity is (`item_total_base_calculated`). A captured quantity or
  unit price of 0 was read as missing (quantity 1, empty price); it now
  counts as 0 (`item_quantity_calculated`, `item_amount_base_calculated`).
  Coupa's total now equals the invoice's, so *Coupa Total Mismatch* no longer
  fires.
- **E-invoice dates and prices**.
  - The due date of UBL credit notes (and of invoices without `DueDate`) is
    read from `PaymentMeans/PaymentDueDate`.
  - RO and Germany UBL read the date of supply from `TaxPointDate` first,
    then `ActualDeliveryDate`, as Coupa does.
  - CII line unit price (Germany, France) is the line total divided by the
    billed quantity: Germany subtracted line allowances twice, France ignored
    them.

### Deploy assets and documentation
- `deploy/cib_target.yaml` regenerated: 14 workspaces, 15 queues (new
  `Serbia`, `Norway`, `Denmark` and `United Arab Emirates` workspaces with
  their `AP Documents - RS` / `NO` / `DK` / `AE` queues and inboxes; every
  workspace renamed without its order number), 34 hooks (unchanged), 81 rules
  (new `Move to RS queue`, `Move to NO queue`, `Move to DK queue`, `Move to AE
  queue`), 2 engines with 3 new engine fields on the line-level taxation
  engine (`delivery_number`, `invoice_from_address_json`,
  `ship_from_address_json`).
- `deploy/cib_target_secrets.json`, `deploy/hooks.csv` and
  `deploy/required_scopes.json` unchanged: no new secrets, service URLs or
  Coupa OAuth scopes.
- `docs/`: new pages for Romania, Serbia, Norway, Denmark and the United Arab
  Emirates (extraction schema and e-invoice mapping each), and the 3.1.0
  changes in the configuration, extraction schema and e-invoicing pages.

---

## [3.0.0] - 2026-12-11

CIB has no update or upgrade path between versions. A deployed CIB becomes
an independent fork, so 3.0.0 is for new deployments; existing 2.3.0 and
earlier deployments are not upgraded.

3.0.0 is a major version because names and behaviour that customisations can
depend on changed: the `Coupa Integration Baseline` workspace and its two
queues are renamed (`Queue Templates`, `Line level taxation template`,
`Header level taxation template`), fields nothing read are removed, the
export no longer sends the `rossum_*` tags, credit notes are exported and
submitted differently, and some rules are renamed. Review a customisation
built on 2.x before reusing it.

### Added
- **United States**. `9. United States` workspace with an
  `AP Documents - US` queue, a copy of the header-level taxation queue (tax
  as one amount on the header, no tax codes, no e-invoice format), on the
  same engine, hooks and business rules as that queue, locale `en_US`.
- **Credit notes linked to their original invoice**. CIB finds a
  credit note's original invoice in Coupa and, on PO-backed credit notes, the
  original line of each line, and exports the credit note so that Coupa links
  it: the original's number and date as Coupa has them, each line as a
  quantity credit (−quantity at the original price), a price credit (the
  original quantity at −price), or `other` (a line without an original line,
  or one charged back), with `adjustment-type`; a linked line takes the
  original's description, unit of measure and type. Coupa releases the goods
  receipt only for linked lines.
  - New job *Coupa Master Data Import - Invoices (CIB)*: Coupa's invoices in
    the dataset `invoices_test`, full history, every 15 minutes (also the
    fields statements reconciliation needs).
  - *MDH - Main* `11. Original Invoice (credit notes)`: on the credit note's
    PO, then the same supplier and chart of accounts, by number and date,
    number and total, number, total; else the PO's or the supplier's newest
    invoices to pick from. `12.` matches each line with an original line on
    the same PO line (price, description, pick list); `13.` the one line of a
    credit note without line items. All three run on credit notes only.
  - Fields: *Original Invoice* (shown on credit notes), *Original Line* (a
    line column, and a header field shown on credit notes without line
    items), the matched values (hidden), *Credit Type*, *Gross Total
    (export)*, inputs for the match (`cn_po_number`, `cn_supplier_id`,
    `cn_original_id`, `original_date_issue_text`).
  - Rules: *Original Invoice Not Matched*, *Original Invoice Number / Date
    Differs* (info: the matched values are sent), *Credit Note Exceeds
    Original Invoice*, *Original Line Missing (Line Items)* (a PO-backed
    original, a line without PO line or original line), *Credit Note Without
    Lines, Original With Several*, *Credit Note PO Differs From Original*,
    *Credit Note Without PO, Original PO-Backed*, *Original Invoice Supplier
    Differs*, and two errors: *Credit Note Total Sign* and *Original Line On
    Another PO Line* (Coupa would refuse the credit note). Pairing the lines
    stays optional: without it the credit note is not submitted.
- **PO line chart of accounts and supplier mismatch per line.** `PO Line Chart
  of Accounts Mismatch (Line Items) (CIB)` and `PO Line Supplier Mismatch (Line
  Items) (CIB)` show an error on a line's PO Line, and block confirming, when the
  chart of accounts or supplier of its PO line differs from the exported one
  (Chart of Accounts (final), Supplier (final) – both taken from the first
  matched PO line), on every AP queue. Coupa refuses such a line:
  another supplier's PO line ("must have the same supplier as the invoice", not
  even as a draft), or a line account of another chart of accounts than the
  invoice's. They replace the line mismatch tag fields; the document-level
  mismatch stays with `Customer Mismatch Warning` and `Supplier Mismatch
  Warning`.
- **Buyer tax ID exported.** The matched customer tax registration is sent as
  `buyer-tax-registration`. Its matching follows Coupa's: only
  buyer addresses (not supplier remit-to addresses), numbers compared without
  spaces and `- . / ( ) :` and case-insensitively, and no match against other
  entities' registrations (Coupa would refuse the number). Known limit: when
  the chart of accounts belongs to a legal entity with its own bill-to address,
  Coupa takes that address's registrations, which CIB's datasets don't carry.
- **Header tax code from memorized lines.** A document without line items
  exports its description and header tax code as its one line; the header
  recall now also takes the code memorized for a line with that description
  (header records first).

### Changed
- **Queue templates**. The `Coupa Integration Baseline`
  workspace is now `Queue Templates`, its queues (with their schemas and
  inboxes) `Line level taxation template` and `Header level taxation
  template`. Only the names change; the extraction engines keep theirs.
- **Notes from header-level queues too.** *Export Mapping - Header Level
  Taxation (CIB)* sends *Notes* as the invoice's `supplier-note` when it is
  set, as the line-level mapping does, so the header-level template and the
  US queue hand the reviewer's notes over to Coupa as well.
- **Contract-backed invoices need tax codes too.** On line-level taxation
  queues a contract-backed invoice is submitted for approval only when every
  line has a tax code, as a PO-backed one (before, it was submitted with
  uncoded lines, and without a warning). The two tax-code rules warn on
  contract-backed documents too and are renamed *Tax Code Required (No Line
  Items, PO or Contract Backed) (CIB)* and *Item Tax Code Required (Line
  Items, PO or Contract Backed) (CIB)*.
- **The US queue trains the header-level engine.** *AP Documents - US* is a
  training queue of the *AP Documents - header level taxation* engine, as
  every country queue is of the line-level one; until now the engine trained
  only on the header-level template, which gets no documents.
- **Quality spot check 2 % on every queue**, Rossum's default for new
  queues. The E-invoicing Inbox, BE, PL, FR and both baseline queues had 0,
  which Rossum no longer accepts (its minimum is 0.1 %, a stored 0 counts as
  0.1 %); DE, IT, MX and RO already had 2 %. All ten queues send 2 % of the
  documents they would automate to review.
- **Export Pipeline hooks on the current Request Processor**.
  The five *Export Pipeline - 1…5 (CIB)* hooks run the current code of the
  Rossum Store template *Export Pipeline - Request Processor*. A Rossum API
  call that fails with HTTP 429 or 503 is retried, and so is a GET, PATCH,
  PUT or DELETE that fails with 408, 502, 504 or a connection error (up to 3
  times, with backoff, honouring `Retry-After`). The error names the status
  code, method and URL. Settings and the calls to Coupa are unchanged.
- **Memorization hooks on the current Write Data to Mongo**.
  *Supplier memorization*, *Customer memorization* and *Tax Coding
  Memorization* run the current code of the Rossum Store template *Write Data
  to Mongo*, with their settings in its format: each field in
  `datapoints_to_save` says whether it is a natural key (`is_natural_key`, was
  `unique_natural_key`) or a primary key (`is_primary_key`, was
  `keep_first_record`), and `skip_record_insert` is a list of rule groups
  (`schema_id`, `operator`, `value`). The memorized records keep their shape
  and datasets. Behaviour changes:
  - A supplier or customer memorized with another match is replaced by the
    match the user confirmed (it was kept).
  - Tax Coding Memorization replaces the record of every line with the same
    supplier, customer and description (only the first line's was replaced).
- **Supplier (final) and Chart of Accounts (final) only when they differ**. The supplier, chart of accounts and payment terms the invoice
  uses are hidden again. New rules show them only when they differ from what
  was matched on the document: *Show Supplier (final)* and *Show Chart of
  Accounts (final)* when the backing PO or contract, a PO line or (supplier)
  a credit note's original has another one; *Show Payment Terms (final)*
  when early payment discount terms apply, with an info message saying the
  invoice uses them. *Supplier Mismatch Warning* and *Customer Mismatch
  Warning* put their warning on the final field (it was on *Supplier* /
  *Chart of Accounts*) and say the invoice uses the backing document's value.
  *Required - Recipient Match* shows its message on *Chart of Accounts*.
- **Credit notes submitted**. A credit note is submitted for
  approval under the same conditions as an invoice, once its original invoice
  is matched and, if the original is PO-backed, every line has its original
  line (it was always a draft). The gross total (`supplier-total`,
  `gross-total`, `total-with-taxes`) is sent with the credit note's sign.
- **Rounding as Coupa does**. The amounts CIB sends
  to Coupa as money are rounded half-up to 2 decimals, as Coupa keeps them,
  so the user sees the value Coupa stores: the line tax (2a), now also the
  tax of a document without line items (`amount_total_tax_calculated`), the
  aggregated charge and its tax (`charges_net_amount_total_calculated`,
  `charges_total_tax_calculated`) and, on the header-level queue, the
  shipping, handling and misc charges. Prices and quantities keep 6
  decimals, as in Coupa. 2 decimals for every currency for now.
- **Tax rates not rounded; the matched code's rate is exported**. `item_rate_calculated` and `tax_rate_calculated`
  are no longer rounded to 1 decimal (an 8.875 % rate stays 8.875 %, a tax
  computed from it too). *MDH - Tax Codes* rounds both the rate and the
  codes' percentages to 1 decimal for the match, so codes such as 6.25 % or
  9.975 % now match their rate. A tax line with a tax code is exported with
  the code's percentage, from the new hidden field *Tax Code Rate*
  (`item_tax_code_rate_match`, `tax_code_rate_match`, filled by *MDH - Tax
  Codes*): a rate computed from the captured amounts (e.g. 20.96 %) is never
  sent with a 21 % code, which a VAT code refuses, and Coupa keeps no rate
  when none is sent. A line without a code is exported with its rate.
- **One credit-note sign rule**. The line net, total
  and tax (`item_amount_base_calculated`, `item_total_base_calculated`,
  `item_tax_calculated`) share one rule instead of three hand-copied
  variants. When all lines of a credit note carry the same printed sign,
  every line is a credit and gets the sign of the *Credit notes amounts*
  setting; when the signs are mixed, the lines with the header's sign are
  credits and the others debits (the opposite sign). A line counts as
  negative when its total, unit price or quantity is. The new hidden header
  field *Credit Note Lines Polarity* (`credit_note_lines_polarity`: positive,
  negative or mixed) holds the lines' printed polarity. A line's tax gets its
  line's sign (it took the sign of the captured tax, often empty). Charges
  keep one sign, the setting's. *Coupa Total (calculated)* adds the lines with
  these signs, so a debit line counts against the credits, as in Coupa (it
  gave every line the setting's sign).
- **Sum checks on credit notes**. *Total Without Tax Not
  Equal to Sum of Item Totals*, *Total Amount Not Equal to Without Tax + Tax*
  and, on the header-level queue, *Subtotal Not Equal to Sum of Item Totals*,
  *Total Amount Not Equal to Subtotal + Tax + Charges* and *Total Amount Not
  Equal to Line Sum + Tax + Charges* compare a credit note's values with the
  sign Coupa gets them with: the captured header values signed by the
  setting, the calculated line totals, the charges with the setting's sign.
  Invoices are compared as captured, as before. The checks no longer fire
  when the printed signs differ from the setting or between header and lines,
  and they do fire when the export would send a different net. *Line Total
  Not Equal to Quantity x Unit Price* compares without signs on credit notes
  (the minus may be printed on the total, the price or the quantity only).
  *Coupa Total Mismatch* shows *Coupa Total (calculated)* when it fires.
  Known limit: a negative charge (a discount) on a credit note is exported
  with the credit sign; *Coupa Total Mismatch* and *Total Without Tax…* flag
  it.
- **Charges**. The charge amount is net everywhere: a
  charge's rate without a captured rate is tax ÷ amount (it was tax ÷ (amount −
  tax)). A rate is never signed, also on credit notes. The rate of the one
  aggregated `InvoiceShippingCharge` sent to Coupa is amount-weighted (Σ tax ÷
  Σ net; it was the plain average of the rates). The charge tax follows the
  *positive* credit-note setting too (it was always negative on credit notes).
- **Tax check shows the line taxes.** *Header Tax Not Equal to Sum of Line Taxes
  and Charges* compares the header tax with the new hidden *Line + Charge Taxes
  (rounded)* (`line_taxes_rounded_total`: the line taxes and the charge tax as
  Coupa adds them) and shows that field when it fires, so the user sees the
  difference; it fires together with *Coupa Total Mismatch* when the total is
  off because of tax rounding. Spreading the cents onto the lines so that
  Coupa lands on the document's total comes later, as an opt-in.
- **PO Line shows the PO line.** The *PO Line* dropdown (lines and documents
  without lines) reads "1, Engine Gaskets W1 · 1530.0 PCS × 8.70 = 13311.00
  USD · created": line number, description, quantity and UoM, price, total,
  currency and status. *PO Line Status* and *PO Line Currency* are
  hidden; the rules *PO Line is Closed* and *Currency Mismatch* still check
  them and show their messages on *PO Line* / *Currency*.
- **Smaller visible schema.** Hidden: Supplier ID (final) and Chart of
  Accounts ID (final) (exported ids; their readable twins Supplier (final) and
  Chart of Accounts (final) stay), and the contract's supplier, chart of
  accounts and status – the *Contract* dropdown label now shows them
  (`{number} - {name} ({status}) · supplier · chart of accounts`). *Required -
  Recipient Match* shows its error on Chart of Accounts (final). Bill-To Tax ID
  is now Buyer Tax ID, as in Coupa.
- **Export tags.** The export sent `rossum_submit` or `rossum_draft` with every
  invoice and `rossum_automated` with automated ones. It now sends
  only `doc_intel_automated`, for automated documents; whether an invoice is
  submitted or a draft is its Coupa status. The `rossum_tag` field (and its
  formula) is removed from the AP queues: only the export read it. Anything in
  Coupa filtering on the old tags (views, approval rules) has to use the status
  or `doc_intel_automated`.
- **Labels as in Coupa.** The AP queues' labels follow Coupa's invoice screens: Gross Total, Net Total, Total Tax; on the lines Price, Total,
  Tax Rate, Tax Amount, Tax Code, PO Line, Tax Reference; Supplier, Supplier
  Tax ID, Supplier Remit-To, Chart of Accounts (was Customer Match), Ship-To,
  Bill-To name / address / tax ID, Contract, Payment Due Date, Date of Supply,
  Cash Accounting Scheme, Shipping / Handling / Misc. The "(Coupa)" suffix is
  gone; values CIB derives for the export are "(final)", user overrides
  "(manual)". The header level taxation queue had five labels of its own
  (Amount Due, Subtotal, …); it now has the same as the others. Rule messages
  use the new labels (rule names are unchanged). Hidden now: the exported price
  and quantity (lines and header) and the calculated Net Total and Coupa Total
  – their discrepancies are reported by the rules. No `schema_id` changes.
- **Fallback lists capped.** When nothing matched, *Entities* offered every
  active entity and *Customer Tax Registration* every active tax registration. Entities now offers the first 100 by name (the user can search
  for the others); the tax-registration fallback is gone, its field stays
  empty when the number and owner match nothing.
- **Blanket PO suggestions without a full scan.** `MDH - Main` configuration
  10 (*Order Blanket Header*) converted the supplier and entity of every PO
  line (86,534 in CIB's test org) on each document event before filtering. It now filters the supplier's lines first (indexed), then the
  entity, and looks up only their issued POs; the result is the same, sorted
  by PO number.
- **Customer ID (export) and Supplier ID (export) visible.** `recipient_export`
  and `sender_export`, the entity and supplier ids the export sends, are no
  longer hidden on the AP queues (so is the message of *Required - Recipient
  Match*, which is on `recipient_export`).

### Removed
- **`document-type` in the export payload**. Coupa computes it
  from `is-credit-note` (it has no field for it), so the payload line set
  nothing. Customisations that read it in the template must use
  `is-credit-note`.
- **Fields nothing read**.
  Removed from the AP queues, with their formulas and the *MDH - Main*
  mappings that wrote them; nothing read them (formulas, rules, export
  templates, hooks, MDH queries):
  - PO line matches written for nothing – lines: `item_po_line_total_match`,
    `item_po_line_price_match`, `item_po_line_quantity_match`,
    `item_po_line_supplier_display_name_match`,
    `item_po_line_description_match`, `item_order_header_ship_to_addr_match`;
    documents without lines: `po_line_total_match`, `po_line_price_match`,
    `po_line_quantity_match`, `po_line_supplier_display_name_match`. Quantity,
    price and total now show in the *PO Line* label (see *Changed*).
  - Never filled: `item_po_line_split_billing_match`,
    `item_order_requestor_match`, `line_level_taxation`.
  - Supplier details: `sender_country_code_match`,
    `sender_display_name_match`, `sender_number_match` (the *Supplier* label
    shows name and display name).
  - Unused formulas: `item_order_item_number_export`,
    `order_item_number_export` (the export sends the PO line number match),
    `item_description_calculated`, `item_po_closed`, `epd_amount`; header-level
    queue: `tax_rate_calculated` (read only on the line-level queues).
  - Absorbed into their only reader, same values: `item_net_total_coupa`
    (computed in `coupa_total_calculated`), `quantity_header_calculated`
    (`quantity_export` is 1).
- **Tag fields nothing read.** Removed from the AP queues with their formulas: `enforced_draft_tag`, `inv_total_issue_tag`, `charges_tag`,
  `epd_tag`, `inactive_po_line_tag`, `item_inactive_po_line_tag`,
  `recipient_mismatch_tag`, `supplier_mismatch_tag`,
  `item_recipient_mismatch_tag`, `item_supplier_mismatch_tag`. The export never
  sent them, and no rule or formula read them (`sf_submit_for_approval` only in
  commented-out code). The section *Validation & Tags* is now *Validation*.
  Customisations reading these fields have to use the rules or the fields they
  were computed from.

### Fixed
- **Header-level taxation queue**.
  - PO-backed invoices are submitted for approval again. Since the credit
    notes change above, *Submit for Approval* also asked for *Fully Tax
    Coded*, a field the header-level schema doesn't have (no tax codes on the
    header), so the formula failed. It now submits every PO-backed invoice,
    as before.
  - *Subtotal Not Equal to Sum of Item Totals* and *Total Amount Not Equal to
    Line Sum + Tax + Charges* run only with line items, as their line-level
    counterparts do since: without lines they compared the header
    with 0 and warned on every document without line items.
  - *Required - Total Amount or Total Without Tax* runs on the header-level
    queue too; it had none, so a document with neither total got no error
    about it.
- **Coupa responses are read in every shape Coupa sends**. *Handle Coupa Responses (CIB)* failed on a submission refused
  with the messages nested in a list (`unhashable type: 'dict'`, Coupa's
  answer when *validate invoice API fields* is on), so an invoice Coupa had
  created ended as a failed export. It now reads every response format
  Coupa's API produces: errors keyed by field or wrapped in `request` (also
  nested), OAuth and detailed errors, plain-text or HTML pages (unhandled
  errors, gateways) and empty bodies (401/403), and it never fails by itself.
  - One message per export, with a line per failed Coupa call (the document
    list shows only the first message): an error only when the invoice
    couldn't be created, a warning when it was created and a later call
    failed. The email and XML attachments are checked too.
  - The submission's "The invoice is '…' and can not be approved" is a
    warning only when the invoice stayed where it was (e.g. Draft); no
    message when it moved on (Pending Approval, Pending Receipt, On Hold,
    Processing, Awaiting Enrichment, Approved).
  - Without a Coupa message, the status code says what went wrong
    (authentication, permission, validation, Coupa unavailable, …), with the
    first line of a plain-text answer.
- **No line-sum warnings on documents without line items**.
  *Header Tax Not Equal to Sum of Line Taxes and Charges* and *Total Without
  Tax Not Equal to Sum of Item Totals* compared the header with the sum of
  the lines, 0 without lines, so they fired on every document without line
  items (with automation blockers). They now run only with line items; the
  totals stay checked by *Total Amount Not Equal to Without Tax + Tax* and
  *Coupa Total Mismatch*.
- **No formula errors on missing values**. The amount and export
  formulas return empty (or their documented default) when a total, net
  amount, unit price or quantity wasn't captured, instead of failing with an
  error next to the schema's *required* errors: `item_price_export`,
  `price_export`, `item_amount_base_calculated`, `item_total_base_calculated`,
  `item_tax_calculated` (`amount_total` compared with 0 without a default),
  `tax_rate_calculated` (division by zero), `item_quantity_export`,
  `coupa_total_calculated` (empty price, charges or charge tax).
- **Coupa Total (calculated) rounds as Coupa does**.
  Coupa rounds each line's net and tax to the currency's decimals (half-up)
  and adds the rounded values; CIB added unrounded values, so it warned of
  mismatches Coupa didn't have (AM-05: 3 lines of 1.02) and missed ones it had
  (a 446-line invoice ended 0.24 higher in Coupa). The line tax
  (`item_tax_calculated`, exported) and each line's net in the Coupa total are
  now rounded half-up to 2 decimals; *Coupa Total Mismatch* compares rounded
  values. 2 decimals for every currency for now.
- **FatturaPA line PO reference.** A FatturaPA line takes the PO reference
  (`DatiOrdineAcquisto`) that names its line number (`RiferimentoNumeroLinea`). The one reference without line numbers, which FatturaPA applies
  to the lines no other reference names, was used only when it was the
  document's only reference: next to line-level references, those lines got no
  PO and CIB fell back to the header PO, the first reference – a wrong PO and
  no PO-line match. The *Coupa E-Invoicing* Italy configuration now takes it for
  them. Line-level references now work up to line 500 (was 100; XPath 1.0 needs
  one selector per line number). Several references without line numbers are
  still ambiguous: every line gets the first one.
- **Supplier ID on documents without a supplier.** `sender_export` (Supplier
  ID (final)) raised `int() argument must be … not 'NoneType'` while no
  supplier was matched. It now handles the ids like
  `recipient_export`: empty stays empty, otherwise the integer id (no
  `169.0`).
- **Contracts Coupa accepts.** Coupa takes a contract on an invoice line only
  if it is published, used for buying, not an amendment or master contract
  (without a PO) and valid now; an approved or expired one failed the export
  ("Unable to find valid Contract record"). `MDH - Main`
  configuration 9 now matches only such contracts (any other contract with the
  number is still shown, without backing the document); the *Contracts* import
  also reads `start-date`, `end-date` and `type`. Both export mappings send the
  contract on every line as well as on the header, so Coupa defaults the line
  coding from the contract.
- **Tax-code recall at the document's rate.** `MDH - Tax Codes` recalled a
  memorized code for the supplier, customer and description whatever its rate
  and country, picked any one of several, and matched the empty description
  that FatturaPA, CFDI and KSeF documents all share, so e.g. a Mexican 16 %
  code was pre-selected on Italian invoices. A memorized code is
  now recalled only at the document's rate (`item_rate_calculated`, header
  `tax_rate_calculated`), the newest first, and never for an empty
  description. With line items, only the line codes make a document "fully
  tax coded" (`fully_tax_coded`, line-level queues): the header code is hidden
  and not exported then.
- **No tax-code memorization without a tax code.** *Tax Coding Memorization*
  stored a record for every confirmed line, also when neither the line nor the
  header had a tax code. Such lines are no longer stored (settings
  only; the extension's code is unchanged). Known, not fixed here: the
  extension replaces the earlier record of a supplier, customer and
  description for the first line of a document only, so later lines pile up
  duplicates; the recall takes the newest (see below).
- **Ship-to address from the PO.** `MDH - Main` configuration 8 converted the
  id of every address before comparing, and failed when the PO had no ship-to
  address. It now converts the PO's value once (empty: no match).
- **Fuzzy matching sees all candidates.** A `$search` stage returns only its
  top 50 hits unless `$limit` follows it directly; the fuzzy PO-line
  description queries (configurations 6, 7) and the fuzzy ship-to address
  query (configuration 8) filtered first, so on a large PO or address list
  the right candidate could be cut off. They now take up to 1000
  hits before filtering.
- **PO-line matching without a service period.** In `MDH - Main`
  configurations 6 and 7 (*Order Line*), the service-period step errored on
  an empty service period and, on a missing one, returned every PO line
  without a period, so the matching stopped there and never tried the part
  number or the description. The step is now skipped when the
  document or the PO line has no service period.
- **UBL credit notes.** A UBL document with a `CreditNote` root was a credit
  note only with type code 81, 83, 381, 396 or 532; any other code made it a
  `tax_invoice`. A `CreditNote` root is now always a credit note;
  an `Invoice` root is mapped by its `InvoiceTypeCode` as before (RO, FR, BE,
  DE UBL).
- **Rule messages on hidden fields.** Rossum shows no message attached to a
  hidden field. *PO Not Found in Coupa (Line Items)* had its
  warning and automation blocker on the hidden `item_order_id_calculated`, so
  a document with the PO on its lines only (e.g. CFDI) never told the user;
  they are now on the line's PO Number (`item_order_id`). *PO Not Found in
  Coupa* is on `order_id` (its `order_id_calculated` is hidden in the header
  level taxation queue). *ShowHide - Hide Order Item Match* now shows PO Line
  Match on documents without line items only when they are PO-backed.
  `tools/check_rule_messages.py` (pre-commit) fails when a rule's message is
  on a field hidden on one of its queues.
- **Totals with charges.** `Total Without Tax Not Equal to Sum of Item Totals`
  compared the net with the lines alone, so every document with a charge or
  allowance warned although its totals agreed. It now compares
  the net with the lines plus the charges. For CFDI (MX), whose `SubTotal` is
  before the discount (`Descuento`, imported as a negative charge), Total
  Without Tax is now `SubTotal − Descuento`, so a CFDI with a discount no
  longer gets *Total Amount Not Equal to Without Tax + Tax*.
- **Invoice Date Out of Range message.** The message said "cannot be more
  than one year in the past and three months in the future", while the rule
  allows 180 days ahead. It now reads "… or more than 180 days in
  the future."

### Deploy assets and documentation
- `deploy/cib_target.yaml` regenerated: 10 workspaces, 11 queues (new
  `9. United States` / `AP Documents - US` with its inbox), 34 hooks (new job
  *Coupa Master Data Import - Invoices (CIB)*), 77 rules, 2 engines.
- `deploy/cib_target_secrets.json`: one new secret slot, the Coupa client
  secret of *Coupa Master Data Import - Invoices (CIB)*.
- `deploy/hooks.csv`: one new row for that job (secret patched, invoked
  after the deploy). No new service URLs.
- `deploy/required_scopes.json` unchanged: no new Coupa OAuth scopes.
- The first import of the invoices job reads the whole invoice history and
  can take about an hour; until it finishes, credit notes can't be matched
  with their originals.
- New `docs/`: the AP Base documentation (configuration, extraction
  schemas, e-invoicing), published with GitHub Pages.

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
- `AP Documents - RO`: the queue carried a `rir_url` pointing at a
  cluster-internal extraction-service address, which made deploying 2.2.0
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
