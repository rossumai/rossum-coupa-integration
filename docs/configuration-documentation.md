---
title: "AP Base Configuration Documentation"
---

## Purpose of the document

This document and its subpages describe the standard Document Intelligence configuration for the Accounts Payable (AP) process in Coupa.

## High-level Design

Document Intelligence is the capture and validation stage of Coupa invoice processing. In simple terms, it can be understood as the Accounts Payable part of the Invoice-to-Pay process. Each document is read, checked against master data — suppliers, purchase orders, contracts, tax codes and payment terms — enriched, and handed over to the Coupa Invoicing module, where the invoice continues through the rest of the process.

## At a glance

- Documents (Invoices or Credit Notes) reach Document Intelligence through one of the supported ingestion channels — see the ingestion channels overview in [Document Intelligence Documentation](index.md).

  - For PDF and scanned documents, email is the most common and recommended channel, as it enables the built-in communication features for the customer. Send the invoices by email **directly to Document Intelligence**: every AP queue has its own inbox address. Keep the Coupa Inbox only for suppliers who already send their invoices to it directly; never forward invoices to it from your own mailbox.
  - Structured electronic invoices take a different path and are read from the XML rather than extracted. See [AP Base E-invoicing](e-invoicing.md).
- Values are extracted from each document by the AI model according to the specified extraction schema (see the AP Base Standard extraction schemas in the subpages).
- The extracted data is validated by business rules and enriched using master data.
- Finally, the data is mapped to Coupa fields and the Invoice or Credit Note is handed over to Invoicing module for tolerance checks and approval chains.

  - This process may occur automatically if the AI is confident and all validation rules are satisfied, or it may require human intervention in case of discrepancies.
  - The outcome is visible on the review screen, and any integration errors are displayed directly to the user.

## Document Workflows

The standard configuration supports the following AP document workflows:

- Non-PO (Draft): It is possible to implement custom account coding to allow direct submission of non-PO documents. This functionality is not part of the standard configuration.
- PO-backed (Submitted or Draft)
- Contract-backed (Submitted or Draft)

## Basic concepts

This section outlines the basic concepts used in the baseline. These concepts are referenced throughout the documentation; each starts with a short summary, followed by the details.

### Extraction schema

**In short:** The fields read from each document are defined by predefined schemas — one per taxation model, kept as queue templates, and one per e-invoicing country — which can be extended for the customer.

The baseline uses predefined document extraction schemas (see subpages for details). These schemas are designed based on experience with AP documents from various countries and are critical to the baseline logic.

The baseline ships a family of schemas rather than a single one:

- **Line-level taxation** and **header-level taxation** — the two generic schemas, selected according to the customer's taxation model. They are kept in the **Queue Templates** workspace as the queues **Line level taxation template** and **Header level taxation template**: the templates to copy when a new queue is added.
- **Country schemas** — one per supported e-invoicing country (Belgium, Poland, France, Germany, Italy, Mexico, Romania, Serbia, Norway, Denmark, the United Arab Emirates: the queues **AP Documents - BE** … **AP Documents - AE**), derived from the line level taxation template and extended with what that market requires. See [AP Base Country Extraction Schemas](country-extraction-schemas.md).
- **United States** — the queue **AP Documents - US** (workspace **United States**) is a copy of the header level taxation template: the same schema, locale en_US, no tax codes and no e-invoice format. See [AP Base Standard Extraction Schema (header level taxation)](standard-extraction-schema-header-level-taxation.md).
- **E-invoicing Inbox** — a small triage schema used by the queue that receives e-invoices before they are routed to a country queue. See [AP Base E-invoicing Inbox Schema](e-invoicing-inbox-schema.md).

The extraction schema is open and can be customized based on customer needs. Any schema modification must be analyzed, and appropriate adjustments to the integration logic must be designed and implemented.

### Extraction engine

**In short:** Every AP queue reads its documents with a Coupa-specific extraction engine, deployed with the configuration, that learns from the reviewers’ corrections.

There is one engine per taxation model: **AP Documents - line level taxation** serves the Line level taxation template, the country queues and the E-invoicing Inbox; **AP Documents - header level taxation** serves the Header level taxation template and AP Documents - US. The engines provide pretrained extraction for the Coupa field set.

The engines are learning-enabled: corrections made by reviewers on a queue registered as one of the engine's training queues improve extraction for that organization over time. Both templates, the country queues, the E-invoicing Inbox and AP Documents - US are training queues. Fields filled from an e-invoice rather than predicted have a score threshold of 0, so their confidence never blocks automation.

> **Note:** On a queue bound to an engine, the schema and the engine must agree: every captured field needs a matching engine field, and the schema field must not carry `rir_field_names`. Adding a captured field therefore means creating the engine field first, then the schema field. More in [AP Base Technical Architecture](technical-architecture.md).

### Master data

**In short:** Suppliers, purchase orders, contracts, tax codes, the invoice history and other master data from Coupa are used to match and validate every document.

The business logic relies on master data — suppliers (with their remit-to addresses), chart of accounts (account types), purchase orders and their lines, contracts, tax codes and tax registrations, payment terms, units of measure, addresses, lookup values and the invoice history (invoices). The data is kept in sync with Coupa by scheduled jobs, one per object, and used for matching and validation during review. Each run pulls only the records created or updated since the previous one; by default purchase orders, their lines and the invoices are refreshed every 15 minutes, most other objects every two hours, payment terms and units of measure once a day.

The invoice history (dataset `invoices_test`) is used to find the original invoice of a credit note (see Credit Notes below). Its first replication covers all invoices of the instance; until it has finished, credit notes cannot be matched with their original invoices.

Which objects and fields are used, and the dataset names, are described in [AP Base Technical Architecture](technical-architecture.md).

### Dynamic submission in Invoicing

**In short:** PO-backed and contract-backed invoices are submitted automatically when every submission condition is met; otherwise they are handed over to Invoicing as drafts.

In the PO-backed and Contract-backed workflows, documents may be either submitted or saved as drafts. The submission condition is evaluated for every document and shown in **Submit For Approval?**: an invoice is submitted when it is PO-backed or contract-backed and the reviewer did not set **Enforce Draft**. On line level taxation queues (the country queues and the Line level taxation template) a PO-backed or contract-backed invoice must also have a tax code on every line; header level taxation queues (AP Documents - US and the Header level taxation template) have no tax codes, so tax coding is not a condition there. A credit note is submitted under the same conditions once it is linked to its original invoice (see Credit Notes). If no blockers are present, the document is submitted in Invoicing. If submission fails, the document remains in draft status, and a warning is displayed on the document. The goal is to submit as many invoices as possible, so that the AP part of the process is clearly separated from the steps that follow. The AP Base, however, does not yet implement the logic to an extent that allows all documents to be submitted. A higher rate of submitted invoices can be achieved by tailoring the logic during the onboarding of the particular customer.

### Line items and the invoice in Invoicing

**In short:** Line items are optional during review. When a document has none, a single line is built from the header values, because Invoicing requires at least one line.

Invoicing requires at least one line item to be present on the created invoice. However, line item data is not always available after data extraction. There are, in general, two reasons for that:

1. There is no tabular information on the document at all.

   1. For the AI to deliver the best accuracy and thus the highest possible value, certain annotation practices need to be followed. If there is no tabular information on the document, the Line Items table should be left empty and only the available header level information should be extracted. The reviewer should not create a line from values scattered around the page just to satisfy the needs of Invoicing.
2. Often the structure of the line items provided on the document is complex, the granularity is high and the information has no value for the process. In such a case, the reviewer might want to ignore the line items and only use the header level information from the document.

Because of the cases described above, line items are optional during review. The reviewer can choose whether the lines will be extracted. If the line items are not present in the extracted data, the header fields that stand in for a line are used (Description, Supplier Part Number, and the Tax Code and PO Line fields shown when there are no line items). These fields allow for populating all values that would normally be present on the line items. A fallback line item is then created for the invoice in Invoicing as a combination of the header level amounts and the mentioned special fields.

There are notes about this mechanism on related fields in the schema reference.

### Memorisation mechanism

**In short:** When a reviewer picks a supplier, a Chart of Accounts or a tax code from a list, the choice is remembered and filled in automatically the next time the same context appears.

Apart from extracting the data from the documents, the module also adds value by matching the document against different master data objects to enrich the data. Most of the objects are matched based on other values extracted from the document. There are cases when the data present on the document does not uniquely identify the master data entry. In these cases, the reviewer would always have to select a value from the offered prefiltered list.

Example:

- There is Supplier Name: “Sample Supplier DE” extracted from the document
- There are “Sample Supplier GMBH“ and “Sample Supplier Inc” entries in the Supplier master.
- None of the names in the master data match the name on the document. The fuzzy string matching mechanism will be used to match the supplier.
- The system will return both suppliers (as their names are similar enough to the information on the document) and ask the user to select one.
- Without additional logic the user would be selecting the supplier on all documents.

To improve efficiency and potentially automate the process, the baseline includes a memorisation functionality. Whenever the reviewer selects a value from a list that is subject to this feature, the selection is remembered for the context of the particular document. The next time the same context is detected (the same supplier name extracted, in our example), the previously selected value is populated automatically. If the previous selection was not correct, the reviewer can still override the value populated by the recall functionality and select another value from the full list. The new value will also be used next time by the recall feature.

The baseline remembers three choices:

- **Supplier** — remembered for the Supplier Name and Supplier Address extracted from the document.
- **Chart of Accounts** — remembered for the Bill-To Name and Bill-To Address extracted from the document.
- **Tax Code** (line level taxation) — remembered for the supplier, the Chart of Accounts and the line description (on a document without line items, its Description (manual)); it is filled in again only for a line with the same tax rate, and only while the tax code is active.

The choices are remembered from documents a reviewer has processed; documents processed automatically add nothing to the memory.

### Duplicates handling

**In short:** Documents already received — the same file, or the same invoice number and supplier — are flagged, and the reviewer is warned when the invoice already exists in Invoicing.

Duplicates handling in general serves as a safeguard to avoid double payments for the same goods or services and also to reduce double work in the process. Creation of duplicate invoices is blocked by Invoicing itself, so the more important part of the functionality during capture is to avoid wasting time processing documents that were already processed.

In the context of the capture and review workflow, there are two types of duplicates:

- Duplicate documents in Document Intelligence

  - Other documents already received for processing that are either exactly the same file (bitwise) or different files with the same extracted values.
- Duplicate invoices in Invoicing

  - In this case there are no duplicates among the documents received for processing; however, the same invoice already exists in Invoicing.

Both scenarios and their solutions are described in detail below. Duplicates found among the documents in Document Intelligence using any of the methods are marked and connected via a duplicate relation.

#### Duplicate documents in Document Intelligence

There are two main concepts of searching for duplicate documents:

#### File based duplicate detection

The file based duplicates are searched based on the bitwise comparison of the file. For a document to be detected as a duplicate, exactly the same file has to be imported multiple times. Even a small difference in the file causes the duplicate not to be detected.

For example if a supplier exports the same invoice to PDF twice from their source ERP system the files would not be detected as duplicates using this method even though they would look exactly the same when opened in editor. The reason is that the files would have different metadata (creation date) and they would not be identical on the bit level.

The second method described below provides a solution for such situations.

#### Extracted data based duplicate detection

This method uses the values extracted from the documents for the duplicates search. In the standard baseline logic, documents with the same **Invoice Number (manual)** and **Supplier ID (final)** (the supplier the invoice will use) are considered duplicates. A duplicate is marked in the **Duplicate** field, a warning is shown and automation is blocked.

#### Duplicate invoices in Invoicing

Apart from searching for duplicates among previously processed documents, it is beneficial to know if a document that is processed for the first time already exists as an invoice in Invoicing.

Coupa has multiple ways for invoices to be created, and in some cases, the invoice might already exist in Invoicing when the document is received for capture for the first time. In such a case, processing the document might not be necessary anymore; the reviewer could skip it and avoid double work.

A dedicated feature provides the necessary context to the reviewer so they can make a decision and eventually skip the processing of the document. Every time a new document is processed, the document is opened, or the Invoice Number or supplier is modified, the Coupa API is queried to see if the invoice already exists in Invoicing. If there is an invoice with the same Invoice Number for the same supplier in Invoicing, a warning is shown, automation is blocked, and the statuses of those invoices (there can be more) are listed in the visible field **Coupa Invoices Statuses**.

### Tagging

**In short:** Tags on the invoice record document-level information for views and approval rules in Invoicing. The baseline sets one tag, doc_intel_automated, on invoices processed without review.

Tags on the invoice in Invoicing are used as a way to indicate document-level information that is not related to any specific value on the invoice. Workflow exceptions are the typical use case for tags in customer extensions. Whether an invoice was submitted or left as a draft is its status in Invoicing, so no tag is set for it.

The concept of tags can be enhanced based on customer needs.

There can also be logic (approvals, submission blockers) built based on the tags in Invoicing. Invoicing also allows for document filtering based on tags and building views.

Standard tags used by the AP Base are:

| Tag name | Logic |
|---|---|
| doc_intel_automated | Set when the document was processed without review (automated). |

## Business Logic Overview

This section summarizes the core business logic of the baseline. Each topic starts with a short summary; the details below it are for readers who need them. Field-level details are documented in the extraction schema pages.

### Payment Terms

**In short:** The payment term is matched from the due date or the payment terms stated on the document (or the supplier's default); a mismatch with the supplier's payment term is flagged.

Invoicing does not have an editable Due Date field by default (unless the customer decides to add a custom field for this purpose). The Payment Due Date field in Invoicing is always calculated based on the Payment Term selected on the invoice.

The AP Base follows the standard Coupa configuration and uses information extracted from the document to match a payment term (see details about the matching logic in the schema documentation child pages).

The Payment Term is matched by the number of days for net payment, taken from the first of these that gives a value: the Due Date minus the Invoice Date, the number in the extracted Payment Terms, or the payment days of the supplier's payment term. Only active net payment terms without a discount are matched. If exactly one term matches, it is selected; otherwise the reviewer selects one from the offered terms.

There is also a check if the Payment Term on the document matches the Payment Term configured for the supplier; a discrepancy is flagged with a warning and automation is blocked.

The Payment Term the invoice uses is in **Payment Terms (final)**. The field is shown only when it differs from the matched Payment Terms Match, which is when early payment discount terms apply (see below); an info message on it says so.

Coupa also offers an option to specify Payment Terms on the PO level. This information is not used in the AP Base logic; however, it is a simple change of the configuration to utilize it.

### Early Payment Discount

**In short:** Optional and disabled by default. Early payment discounts stated on the invoice are recognised and matched to a payment term with the same discount, so that the discount can be taken while it has not expired.

The standard AP Base logic includes a feature to detect and match early payment discounts (EPD) and pass them to Invoicing, allowing Coupa to process discounted payments.

> **Note:** This functionality is **disabled by default** and can be enabled upon request. It uses a Reasoning field; Reasoning fields are licensed separately, and their usage has to be discussed with your Coupa account team before the feature is enabled.

#### How it works

1. **Detection:** The logic uses a **Reasoning field** (LLM) to analyze the extracted **Payment Terms** string from the document.
2. **Evaluation:** If an early payment discount is detected in the string, the Reasoning field evaluates two key values:

   - Discount Percentage (e.g., 2%)
   - Discount Days (e.g., 10 days)
3. **Matching:** The system then attempts to find a matching payment term in the master data (from the Payment Terms dataset). A match is successful if a payment term exists with the *exact same* discount percentage and discount days.
4. **Export:** If a matching payment term is found and the discount has not expired yet (the Invoice Date plus the discount days is still ahead), that term is used on the invoice in Invoicing (**Payment Terms (final)**, shown with an info message). This ensures that Coupa is aware of the applicable discount and can process the payment (ok2pay data export) accordingly.

If no discount is detected, the discount has expired, or a detected discount does not have a corresponding payment term defined in the master data, the standard payment term logic applies.

### Customer (Chart of Accounts) Identification

**In short:** The customer entity (Chart of Accounts) is recognised from the document. On PO-backed and contract-backed invoices the backing document's Chart of Accounts is used, and a mismatch is flagged.

The extraction schema contains fields identifying the customer’s entity of the document (Bill-To Name, Bill-To Address, Buyer Tax ID). They are used to look up a record in the account types (Chart of Accounts): the value remembered for the same Bill-To Name and Address, then the tax ID, the name and the address. The match is stored in **Chart of Accounts**. For PO-backed documents, the Chart of Accounts is taken from the first matched PO line; for contract-backed documents, from the contract's default billing. A check compares the Chart of Accounts matched based on the context of the document with the one of the backing document; in case of a discrepancy, a warning message is shown and automation is blocked. The resulting invoice in Invoicing has the Chart of Accounts linked on the header level, together with the customer's tax registration matched in **Bill-To Tax Registration**.

The Chart of Accounts the invoice uses is in **Chart of Accounts (final)**. The field is shown only when it differs from the one matched on the document: the backing PO or contract, or a PO line, has another Chart of Accounts; the discrepancy warning is shown on it. A PO line on another Chart of Accounts than the invoice's is an error on that line, because Invoicing would refuse it.

### Supplier Identification

**In short:** The supplier is recognised from the name and tax number on the document. On PO-backed and contract-backed invoices the backing document's supplier is used, and a mismatch is flagged.

The standard schema contains fields identifying the supplier of the document (Supplier Name, Supplier Address, Supplier Tax ID). They are used to look up an active supplier: the value remembered for the same Supplier Name and Address, then the tax ID, the name and the address. The match is stored in **Supplier**. For PO-backed documents, the Supplier is taken from the first matched PO line; for contract-backed documents, from the contract. A check compares the Supplier matched based on the context of the document with the Supplier of the backing document; in case of a discrepancy, a warning message is shown and automation is blocked. The resulting invoice in Invoicing has the Supplier linked on the header level.

The Supplier the invoice uses is in **Supplier (final)**. The field is shown only when it differs from the one matched on the document: the backing PO or contract, a PO line, or a credit note's original invoice has another Supplier; the discrepancy warning is shown on it. A PO line of another Supplier than the invoice's is an error on that line, because Invoicing would refuse it.

### Bank Details

**In short:** Not part of the baseline. How bank details are stored differs between customers, so their selection and verification are built during the implementation.

The AP Base does not implement any specific logic for handling of the Bank Details (information about the bank accounts etc.). The reason is that maintenance of the Supplier Bank Details data varies a lot between the customers.

Coupa by default works with the Remit-To Address object. There can be Remit-To addresses linked to the supplier. The Remit-To might serve as a banking connection in the US, however in the majority of other countries, specification of the address does not suffice for performing the payment.

Customers tend to use different address fields to store values like IBAN or Account Number or use the Remit-To Code field as a way to store the IBAN or other Bank Detail values.

Some customers use the Supplier Information object (SIM record) for maintaining bank details data.

It is usually required to either select the bank detail record based on the data extracted from the document if there are multiple bank connections specified for the supplier (typically through the Remit-Tos) or to simply validate that the extracted data match the master data information.

These requirements can be supported using all variations of the data described above; however, the logic is implemented as part of the onboarding project.

### VAT and Amounts

**In short:** Amounts and VAT are checked for consistency, and against the calculation Invoicing will perform, so that discrepancies are caught before the invoice reaches Invoicing.

The standard schema has a number of fields that capture amounts and VAT-related information from the document both at the header and line item levels.

A set of validation checks ensures reliable data extraction from documents of various structures. Users are warned, and automation is blocked in case discrepancies are detected between the extracted amounts.

There is also a set of calculations that ensure the data structure satisfies the requirements of Invoicing regardless of the document layout.

Amounts are rounded the way Invoicing rounds them: each line’s tax, the charges and their tax, and the tax of a document without line items are rounded half-up to 2 decimals; unit prices keep up to 6 decimals. Tax rates are not rounded. On line level taxation queues, a line with a tax code uses the tax code’s rate (Tax Code Rate); without a tax code, the rate computed from the document is used.

The checks that compare the header with the sum of the lines run only when the document has line items; without line items, the totals are checked against each other. On credit notes, the checks compare the amounts with the sign they are handed over with (see Credit Notes).

The AP Base default schemas do not contain fields for extraction of the gross amounts (except **Gross Total**). It is for the benefit of the AI training and automation to keep the number of the extracted fields at minimum. From the experience the net amounts are (almost) always present on the documents.

#### Coupa Total calculation check

Invoicing does its own calculations using the invoice data it receives (sums of lines, taxes, etc.). Because of the rounding and other issues on the documents the backward calculation performed by Invoicing might not always yield the correct result matching the Gross Total present on the document. To avoid invoices with incorrect amounts being handed over to Invoicing, a check that mimics the Invoicing calculation logic (each line’s net amount and tax rounded, then added) notifies the reviewer about the discrepancies and blocks automation. When it fires, **Coupa Total (calculated)** is shown next to the Gross Total.

### Purchase Order (PO) related logic

**In short:** PO numbers on the document — one for the whole invoice or one per line — are matched to PO lines. Missing, closed or mismatched POs are flagged, and a PO can be selected when the document carries none.

#### PO number present on the document

There are fields in the standard schema capturing PO number(s) from the documents covering the structure of the PO information seen on the various AP documents. Single PO number as well as multiple line specific PO numbers are supported both by the extraction schema and for the business logic.

There are multiple possible scenarios that can occur when the PO number is extracted from the document, and these situations are handled in the following way:

1. PO does not exist

   1. There is a warning message and automation is blocked.
2. PO is closed

   1. An error is shown and the document cannot be confirmed.
3. PO is for a different Supplier or Customer

   1. There is a warning message and automation is blocked.
4. PO line is closed

   1. An error is shown and the document cannot be confirmed.

#### PO number not present on the document

Some customers might be working with the POs, but the PO numbers are never communicated to the suppliers and thus never present on the incoming invoices. To support this scenario, a so-called “Blanket PO“ selection is available. POs in status “issued“ for the supplier and entity matched on the document are offered for the reviewer to select. The selection is only available when there is no PO number extracted from the document.

#### Common logic

The extracted or selected PO number is used in combination with the line item description and the supplier part number to look up the PO line in the master data.

Multiple values from the matched PO line are stored on the document and used for validations and when the invoice is handed over to Invoicing.

PO-backed invoices in Invoicing have the matched PO line linked.

If there is any PO number present on the document, the document is switched to the PO-backed workflow and a PO line match on all invoice lines is enforced before confirmation of the document. Combination of the PO backed and non PO backed invoice lines is not supported in the standard business logic.

In general, the information from the PO (Customer, Supplier) takes priority on the invoice in Invoicing.

### Contracts

**In short:** A contract number on the document links the invoice to the active contract, whose supplier, customer and default billing take priority.

If a contract number is present on the document, it is extracted and stored in a dedicated **Contract** section. The extracted number is then used to look up the contract in the master data. If an active contract is found (published, used for buying, and valid today; amendments and master contracts are not used) and the document has no PO, the invoice is contract-backed: the contract is passed to Invoicing and linked with the invoice and its lines. The supplier from the matched contract takes priority and is used as the Supplier on the invoice; the same happens for the Chart of Accounts of the contract's default billing (if there is one). This functionality is similar to the behavior of PO-backed invoices, where Supplier and Chart of Accounts from the PO also take priority. A contract-backed invoice is also submitted in Invoicing directly (if the other submission conditions are met, including a tax code on every line on line level taxation queues), creating a contract-backed invoice where all lines use the default billing specified in the contract.

### Service Period

**In short:** Service dates — given as dates or as a period such as "Q4 2025" — are captured for the invoice and its lines and checked against the PO line's service period.

The set of Service Period fields capture the timeframe during which the invoiced services were delivered. Extraction of the service period range from the document can be complicated as the information can appear on documents in two general ways:

- As a pair of dates (start and end)

  - This case is natively supported in the AP Base.
- As a generic time range (such as a month or a quarter identification “Q4 2025“ or year or month name specification. In cases where only a broad period is provided, the system automatically calculates the precise start and end dates of that period.

  - In this case interpretation of the generic specification of the service period is necessary (translating various text representations into a pair of dates).
  - Reasoning fields can solve this part of the logic, and the functionality is preconfigured in the AP Base. Reasoning fields are licensed separately; their usage has to be discussed with your Coupa account team before the feature is enabled.

Service period data can be extracted at both the header and item levels. The extraction logic is consistent across both levels. For PO-backed invoices, the extracted service periods are matched against those from the corresponding purchase order lines.

A business rule validation is applied to ensure correctness and alignment between the invoice and purchase order: the invoice item service period should fall entirely within the order item service period (i.e., the start date must not be earlier, and the end date must not be later). If any of these validations fail, a warning is displayed to the user and automation is blocked.

Finally, the service period dates are passed to Invoicing: the header dates (**Service Period Start (final)**, **Service Period End (final)**) as the invoice's period start and end date, and every line's dates as the line's period start and end date and as its start and end date. Invoicing keeps a line's start and end date only where the instance has invoice-line custom fields of these names. Invoicing's own convention for service dates on invoice lines is the line custom fields `service_start_date` and `service_end_date`, which the customer creates in Invoicing; the AP Base does not fill these fields yet. For UBL, CII and KSeF e-invoices the header service period is read from the invoice period the e-invoice states.

### Tax Coding logic

**In short:** On line level taxation queues, each line's tax code is matched from the tax rate and the country of the customer's tax registration, and a tax code on every line is required for a PO-backed invoice to be submitted. Header level taxation queues use no tax codes.

Tax codes are kept in sync with Coupa for purposes of the matching. They are used on the line level taxation queues (the country queues and the Line level taxation template). Tax codes are not mandatory during review, but they are part of the submission condition for PO-backed invoices (see [Dynamic submission in Invoicing](configuration-documentation.md#dynamic-submission-in-invoicing) chapter above): there must be a tax code linked to every invoice line in Invoicing for such an invoice to be submitted. The header level taxation queues (AP Documents - US and the Header level taxation template) have no tax codes: the tax is handed over as one header amount.

The tax code is matched based on the tax percentage extracted or calculated on the invoice line and on the country of the customer's tax registration matched on the invoice header (Bill-To Tax Registration); if there is no tax code for that country, the country of the Chart of Accounts' address is used. A tax code the reviewer chose before for the same supplier, Chart of Accounts and line description is selected first (see Memorisation mechanism above).

If there are no tax codes available for these countries and the percentage, all active tax codes for the given percentage are offered as a fallback.

#### Withholding Tax

There is no logic related to the Withholding Tax part of the AP Base. It can however be added as a custom feature. There is a lot of variability in how customers work with withholding taxes (the withholding tax is also sometimes not mentioned on the document which requires a custom solution).

### Account Coding related logic

**In short:** Not part of the baseline. Billing segments can be offered and remembered per supplier and line description as a customer extension.

> **Note:** The Account Coding is not part of the standard AP Base logic, but can be implemented as a custom feature if required.

In the standard logic, the Coupa Lookup Values, where the billing string segments are usually stored, are kept in sync with Coupa. The structure of the billing string is then reflected in the fields of the extraction schema. The segments of billing string are offered to the user for selection and the selection is “remembered“ for the particular supplier and invoice line description combination (see Memorisation mechanism concept above). In this way, the items on other invoices from the same supplier with the same description can be coded automatically.

Please note that, because of differences in the billing string structure, the configuration of this part of the logic has to be customized for each customer if it is required in the workflow.

If all items on the document are fully coded, the document can be submitted in Invoicing directly.

### Unit of Measure (UOM) and Invoice Line Type logic

**In short:** On PO-backed invoices the unit of measure and the line type follow the PO line; the lines of any other document are amount lines.

On PO-backed documents, the PO is followed. For UOM and Invoice Line Type as well, the values are taken from the matched PO lines. If an amount-based PO line is matched on the invoice line, the invoice line in Invoicing is also created as amount-based, with the Item Net Total as the price of the item and the quantity left empty in the export.

If there is a quantity-based PO line, a quantity-based invoice line is created in Invoicing, with the Unit Price as the price along with the quantity. The UOM on the created invoice line will be the same as on the PO line.

The lines of a document that is not PO backed (a Non-PO or a contract-backed invoice or credit note) are created in Invoicing as amount lines: the line's net total is the price, without a quantity or unit of measure, and on a credit note Invoicing treats an amount line as a price adjustment. On a PO-backed document a line without its PO line stays a quantity line (UOM EA), so the reviewer can still pair it with a PO line; a credit-note line linked to its original line takes the original line's type and unit of measure. If UOM recognition logic is required, it can be implemented, but it is usually very challenging because of the discrepancies between the supplier’s and customer’s understanding of the UOMs.

A negative line on an invoice (for example returned deposits) is handed over with the sign on the quantity and its unit price unsigned, as on credit notes, so that the invoice total in Invoicing equals the document's. A captured quantity or unit price of 0 counts as 0.

> **Warning:** It is strongly recommended to review the precision setting of the units of measure. If a UOM has 0 decimal precision and the quantity extracted from the document is not a whole number, Invoicing will cut the decimal part of the quantity it receives, which will lead to incorrect total amount of the invoice.

### Credit Notes

**In short:** Credit notes are recognised, their amounts get the sign Invoicing is set up for, and they are linked to the original invoice found in the invoice history. A linked credit note is submitted like an invoice; otherwise it is handed over as a draft.

The standard schema contains field Document Type and there are two types supported: Invoice and Credit Note. The respective document type is created in Invoicing based on the value. When the Credit Note document type is detected by the AI, the credit note fields are shown on the review screen: the Original Invoice Number and Original Invoice Date as printed, and **Original Invoice**.

#### Signs

Coupa can be configured to enforce either negative or positive amounts on the Credit Notes. The **Credit notes amounts** setting in the schema gives every credit-note amount handed over to Invoicing its sign — negative (default) or positive — whatever the document prints. The standard configuration is set up for negatives; it can be changed upon request.

A credit note may print its lines all positive, all negative, or mixed. When all lines carry the same sign, every line is a credit. When the signs are mixed, the lines with the sign of the header total are credits and get the setting's sign; the other lines are charged back and get the opposite one. A line counts as negative when its total, unit price or quantity is. A credit note whose charged-back lines outweigh its credits is an error, as its total would have the wrong sign.

#### Original invoice

Coupa links a credit note to the invoice it credits by the original invoice number and date and the supplier, and each credit line to the original line. The original invoice is looked up in the invoice history and shown in **Original Invoice**: first among the invoices on the credit note's PO, then among those of the same supplier and Chart of Accounts — by number and date, number and total, number, or total. When none or several fit, the reviewer selects it from the offered invoices. The matched invoice’s number and date are used on the credit note, also when the printed ones differ (an info message says so).

On PO-backed credit notes, each line is matched with an original line on the same PO line (shown in **Original Line**); a credit note without line items is matched with the original line its one line credits. The original line's description, unit of measure and type are used on the credit line.

#### How the lines are credited

| Credit line | Quantity | Price | Adjustment type in Invoicing |
|---|---|---|---|
| Fewer units at the original price (quantity credit) | −quantity | original price | quantity |
| The original units at a lower price (price credit) | original quantity | −price | price |
| No original line, or a line charged back | −quantity (charged back: +) | price | other |
| Amount line | – | −net amount | set by Coupa |

With the positive setting, the signs mirror this table. Coupa counts a quantity credit against the PO line, and releases the goods receipt only for linked lines.

#### Checks and submission

Warnings (automation is blocked): no original invoice matched; the credit note's total exceeds the original's; on a PO-backed original, a line without a PO line or without an original line; a credit note without lines whose original has several lines; the credit note's PO is not one of the original's, or it has none though the original is PO-backed; the original has another supplier. Errors: the credit note's total sign, and an original line on another PO line (Invoicing would refuse the credit note).

A credit note is submitted for approval under the same conditions as an invoice, once its original invoice is matched and, if the original is PO-backed, every line has its original line. Otherwise it is handed over as a draft, for AP to complete in Invoicing. Linking the lines is not enforced, as not every credit note can be paired line by line.

## Handover to Invoicing

**In short:** A confirmed document becomes a draft invoice in Invoicing with the original document attached; it is submitted when the submission logic evaluates it as ready.

When a document is confirmed, its data is mapped to the Coupa invoice (the reviewer’s **Notes** are passed as the supplier note, the **Delivery Number** as the delivery number, the service period as the invoice's period, and for an e-invoice the supplier's address as the Invoice From and Ship From address, see below) and handed over in five steps:

1. Create the draft invoice.
2. Attach the original document as the invoice image.
3. Add a link to the source document and its review history.
4. Attach the supplementary files: the email the document arrived with and, for an e-invoice, the source XML and related files.
5. Submit the invoice, when **Submit For Approval?** is Yes (see Dynamic submission in Invoicing).

Steps 2 to 5 run only when the draft was created. If the draft cannot be created, the document is moved to the Failed Export status and no invoice exists in Invoicing; if a later step fails or Invoicing returns warnings, the invoice exists in Invoicing, the document is Exported and the messages are shown on it. The individual API calls are described in [AP Base Technical Architecture](technical-architecture.md).

**Supplier addresses from e-invoices.** The supplier's address in an e-invoice is handed over as the invoice's Invoice From address (every e-invoice format except CFDI; for KSeF only for Polish suppliers) and, for the UBL formats and CII France, as its Ship From address, as Coupa's own e-invoice mappings do. It carries the parts Coupa reads (street, city, postal code, the state for the United Arab Emirates, country code), and Invoicing uses the supplier address with exactly these parts or adds one to the supplier. An address is sent only when it has a street, a city, a postal code and an ISO 3166-1 country code, which Invoicing requires; for Romania, Serbia and the United Arab Emirates Coupa's placeholders stand in for a missing street or postal code. PDF documents send neither address.

[AP Base Technical Architecture](technical-architecture.md)

[AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md)

[AP Base Standard Extraction Schema (header level taxation)](standard-extraction-schema-header-level-taxation.md)

[AP Base E-invoicing](e-invoicing.md)

[AP Base Country Extraction Schemas](country-extraction-schemas.md)

[AP Base E-invoicing Mapping Specifications](e-invoicing-mapping-specifications.md)
