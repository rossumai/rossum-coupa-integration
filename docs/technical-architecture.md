---
title: "AP Base Technical Architecture"
---

**Audience:** implementers, partners and customers' technical teams. For the business logic, see [AP Base Configuration Documentation](configuration-documentation.md).

This page describes how the Document Intelligence module connects to Coupa in the baseline: the platform components it uses, the document flows from each ingestion channel, the extraction engines, how the master data is kept in sync with Coupa, and the API calls that create and submit the invoice. The configuration needed on both sides to set the connection up is covered in the Integration Setup section (internal).

## Components

The module connects to Coupa through the Coupa Core API. Technically, the connection is composed of several components of the extensible platform:

- **Coupa Master Data Import extension** - Configurable job extension that regularly replicates master data from Coupa using API calls with filtering and field listing.
- **Coupa Export Pipeline** - Set of Coupa API calls that export the extracted, validated, and enriched data to Coupa to create the document (invoice/credit note) in Invoicing.
- **Master Data Hub** - Platform component that hosts the master data replicated from Coupa and allows for configurable queries to the data based on the document context.
- **Formula Fields** - Platform feature that allows for data transformations directly in the definition of the extraction schema. The Coupa-related transformation and calculation logic is implemented using this technology.
- **Rules &amp; Actions** - Platform feature that allows for configurable actions (such as validations, user UI messages, etc.). The Coupa-related data validation and user interaction logic is implemented using this technology.
- **Coupa E-Invoicing extension** - Reads the structured e-invoices uploaded to the E-invoicing Inbox (Peppol BIS 3.0 and other UBL profiles such as XRechnung, RO-CIUS, SRBDT, EHF 3.0, OIOUBL and PINT AE, UN/CEFACT CII such as XRechnung, ZUGFeRD and Factur-X, and the national formats KSeF, FatturaPA and CFDI) and maps them into the extraction schema; the Inbox then routes each e-invoice to its country queue. A companion extension reports the document's Document Intelligence status back onto the Coupa record.
- **Extraction Engine** - Two Coupa-specific extraction engines, deployed with the baseline: one for line level taxation and one for header level taxation. Every AP queue and the E-invoicing Inbox is bound to one of them. They provide pretrained extraction for the Coupa field set and learn from the values reviewers confirm.

## Document flows

All supported channels end in the same queues: from there every document goes through the same business logic and the same export pipeline to Invoicing. The channels differ in how a document enters a queue and whether its status is reported back to an Invoicing record.

The baseline has these queues:

- **E-invoicing Inbox** (workspace **Inbox**) - receives the e-invoices and routes each one to its country queue.
- The country queues **AP Documents - BE**, **- PL**, **- FR**, **- DE**, **- IT**, **- MX**, **- RO**, **- RS**, **- NO**, **- DK** and **- AE** (workspaces **Belgium**, **Poland**, **France**, **Germany**, **Italy**, **Mexico**, **Romania**, **Serbia**, **Norway**, **Denmark** and **United Arab Emirates**) - line level taxation with tax codes; each one also receives its country's e-invoices from the Inbox.
- **AP Documents - US** (workspace **United States**) - header level taxation without tax codes; no e-invoice format is set up for it.
- **Line level taxation template** and **Header level taxation template** (workspace **Queue Templates**) - the templates to copy when you add a queue.

| Channel | Entry point | Target queue | Status reported to an Invoicing record |
|---|---|---|---|
| Email to a Document Intelligence address | The email inbox of the queue - every AP queue and the E-invoicing Inbox has its own inbox address. This is the recommended channel. | The queue the address belongs to | No |
| Document Intelligence API | Upload through the Document Intelligence API | The queue named in the upload | No |
| Email to the Coupa Inbox email address (`invoices@<instance>`) | Invoicing receives the email in the Coupa Inbox; Document Intelligence pulls the attachments through the inbound-invoices API (poller integration, see below) | The queue mapped to the Coupa Inbox | Yes — the Coupa Inbox entry shows the status and links to the created draft invoice |
| Invoicing native e-invoice integration (Sovos Clearance Retrieval, Buyer SFTP) | Invoicing stores the e-invoice as an *Enrichable Document* (Invoices → Enrichable Documents); a scheduled job in Invoicing uploads it to the E-invoicing Inbox through the Document Intelligence API | E-invoicing Inbox, then routed to the country queue (AP Documents - BE, PL, FR, DE, IT, MX, RO, RS, NO, DK or AE) | Yes |
| Certified marketplace partner | The partner uploads through the Document Intelligence API | By default the E-invoicing Inbox, then routed to the country queue. Where that is beneficial, a partner can be set up to deliver to another queue, or to several queues. See [AP Base E-invoicing](e-invoicing.md) | No — the document has no `upload_id` |

Not supported by Document Intelligence: the Coupa Supplier Portal (CSP), Supplier Actionable Notifications (SAN), cXML and the Invoicing REST API. Invoices arriving through these channels follow the standard Invoicing module path.

Besides the channels, Document Intelligence and Invoicing are connected in three ways, all through the Coupa Core API:

- **Master data** is replicated from Coupa into the Master Data Hub (see *Data replication* below).
- **Invoices**: the export pipeline of the AP queue hands every confirmed document over to Invoicing as an invoice or credit note (see *Export pipeline* below).
- **Status**: for documents from the Invoicing native integration, the status is reported back onto the e-invoice's Enrichable Document in Invoicing.

### Coupa Inbox (poller integration)

> **Note:** Sending invoices by email directly to a Document Intelligence address is always the recommended channel. Keep the Coupa Inbox only for suppliers who already send their invoices to it directly - never forward invoices to the Coupa Inbox from your own mailbox.

Customers who already receive supplier invoices at their Coupa Inbox email address (`invoices@<instance>`) can keep that address: Document Intelligence pulls the documents from the Coupa Inbox instead of receiving them by email directly. This requires a dedicated **poller integration**, configured in addition to the AP Base:

- **Entitlement and inbox selection in Coupa.** Only instances with the *Document Intelligence for AP – Plus* or *Universal* entitlement are polled. The Coupa Inboxes to pull from are selected in Coupa under **Setup → Invoicing → Document Intelligence Advanced Setup**, section **Invoice Inbox Settings**: **Only extract invoices from these inboxes** is *None*, *Selected* (then pick the inboxes) or *All*; with *None*, nothing is pulled. **Allow file types to be extracted** restricts which file types are sent for extraction; other files go straight to *Ready For Manual Entry*. **Warning:** when no file type is selected, no invoice is extracted. The setup page is visible only when Document Intelligence is enabled and the user has the matching permission.
- **Poller on the Document Intelligence side.** The poller lists entries in *Ready For Extraction*, downloads the attachment, imports it into the queue mapped to the Coupa Inbox, and only then claims the entry (*Extraction Started*). It runs either as a scheduled extension deployed per customer (every 10 minutes) or as a platform job that polls every entitled instance every 5 minutes without customer-specific configuration.
- **Handover.** When the export creates the draft invoice with a reference to the inbox entry (`inbound_invoice_id`), the entry moves to *Invoice Created* with a link to the draft. A document that will not become an invoice is handed back to *Ready For Manual Entry* with a reason. The Coupa Inbox also shows the extraction status, header data, a link to the document in Document Intelligence, split children and *Duplicate Detected*.

Direct email to a Document Intelligence address keeps working alongside the poller (hybrid mode).

The e-invoice flow - mapping, routing to the country queues and status synchronisation - is described in detail in [AP Base E-invoicing](e-invoicing.md). Setting up the Invoicing side of the native integration (entitlement, upload endpoint, scheduled job) is covered in the Integration Setup section (internal).

## Extraction engine

Every AP queue and the E-invoicing Inbox is bound to a Coupa-specific extraction engine that is deployed together with the configuration - one engine for the line level taxation model and one for header level. The engines provide pretrained extraction for the Coupa field set, including fields that the generic engines do not offer (charges, service periods, contract number, credit note references, and the purchase order number on line items).

The line level engine (**AP Documents - line level taxation**) serves the **Line level taxation template**, the E-invoicing Inbox and the country queues AP Documents - BE, PL, FR, DE, IT, MX, RO, RS, NO, DK and AE; all of them are its training queues. The header level engine (**AP Documents - header level taxation**) serves the **Header level taxation template** and **AP Documents - US**, both of them its training queues: the US queue trains the header level engine as the country queues train the line level engine. The engines are learning-enabled, so corrections made by reviewers on a training queue improve extraction for that organization over time. Fields that are populated from an e-invoice mapping are not predicted, so their extraction confidence never blocks automation.

> **Note:** Using an engine and training it are configured separately. A queue is bound to the engine on the queue itself, but it only contributes to training once it is listed in the engine's training queues.

> **Note:** On an engine-bound queue the schema and the engine must agree: every extracted field needs a matching engine field, and the schema field must not carry `rir_field_names`. Adding a new extracted field therefore means creating the engine field first, then the schema field.

## Data replication

A key concept of the baseline is the use of master data. The objects are replicated from Coupa via API and used in the logic and validation.

Each replication is a scheduled **Coupa Master Data Import** job extension (installed from the Store) - one per dataset. Each job can also be started manually, which is how the datasets are seeded right after a deployment.

The AP Base logic replicates and uses data from the following Coupa objects:

| Coupa object name (API endpoint) \* | AP Base default dataset name \*\* | Schedule | Comment |
|---|---|---|---|
| Account Types (/account_types) | `account_types_test` | Every 2 hours | Account type object in Coupa holds information about entities and it is often referred to as Chart of Accounts. Used in the Customer Matching logic. |
| Addresses (/addresses) | `addresses_test` | Every 2 hours | Used for the Ship-To address matching. |
| Lookup Values (/lookup_values) | `lookup_values_test` | Every 2 hours | The object stores values that are used in the billing segments, but can also store values of the custom fields. The object is not directly used in the AP Base logic, but it is replicated as a preparation for custom solutions. |
| Payment Terms (/payment_terms) | `payment_terms_test` | Daily | Used in the Payment Term and early payment discount matching logic. |
| Purchase Orders (/purchase_orders) | `purchase_orders_test` | Every 15 minutes | Used in the PO matching logic. |
| Purchase Order Lines (/purchase_order_lines) | `purchase_order_lines_test` | Every 15 minutes | Used in the PO line matching logic and for the blanket PO selection. |
| Suppliers (/suppliers) | `suppliers_test` | Every 2 hours | Used in the Supplier matching logic. |
| Suppliers (/suppliers) | `suppliers_remit_to_addresses_test` | Every 2 hours | The suppliers' remit-to addresses. Not directly used in the logic, replicated for purposes of the custom Remit-To matching implementation. |
| Tax Codes (/tax_codes) | `tax_codes_test` | Every 2 hours | Used in the Tax Code matching logic. |
| Tax Registrations (/tax_registrations) | `tax_registrations_test` | Every 2 hours | Used in the customer Tax Registration matching logic. |
| Unit of Measure (/uoms) | `uoms_test` | Daily | Not directly used in the AP Base logic (the unit of measure handed over to Invoicing is taken from the matched PO line), but it is replicated as a preparation for custom solutions. |
| Contracts (/contracts) | `contracts_test` | Every 2 hours | Used for the Contract backed invoice workflow. |
| Invoices (/invoices) | `invoices_test` | Every 15 minutes | The invoice history: header, lines, status and payment data. Used to find a credit note's original invoice and its original lines. |

\**There are by default no filters and the AP Base logic replicates full data for the listed datasets. The fields (attributes) of the objects are limited to optimize the replication. All replications are differential (only data created or updated since the last replication is pulled).*

\*\**All datasets are created with the suffix* `_test`*, because the AP Base is typically deployed against the Coupa test instance first, before it is integrated with production.*

The first replication of the invoice history covers all invoices of the Coupa instance and can take about an hour on a large instance; until it has finished, credit notes can't be matched with their original invoices.

## Export pipeline

The module connects to Coupa through the Coupa API. The export of a confirmed document runs as a chain of pipeline stages, each stage making its own Coupa API call:

| Stage | Coupa API call | Purpose |
|---|---|---|
| 1. Create Draft | `POST api/invoices` | Creates the draft invoice from the mapped payload. |
| 2. Attach Image Scan | `PUT api/invoices/{id}/image_scan` | Attaches the original document as the invoice image. |
| 3. Attach Rossum URL | `POST api/invoices/{id}/attachments` | Attaches a link to the source document in Document Intelligence. |
| 4. Attach Supplementary Files | `POST api/invoices/{id}/attachments` | Attaches the email the document arrived with (as an `.eml` file) and, for an e-invoice, the source XML. |
| 5. Submit Document | `PUT api/invoices/{id}/submit` | Conditional. Submits the invoice for approval when the AP Base submission logic evaluates it as ready (**Submit For Approval?** is Yes). |

The five stages are instances of the **Export Pipeline - Request Processor** extension from the Store; they run the same code and differ only in their settings. Stages 2 to 4 run only when the first call created the draft invoice; stage 5 runs only when stage 3 attached the link as well. A failed draft therefore stops the chain rather than compounding it. Every stage requests its own token from the Coupa OAuth token endpoint, and all of them read the Coupa instance and the OAuth client from the `coupa_api_base_url` and `oauth_client_id` fields on the queue's schema, which keeps the queue as the single source of truth for the instance it exports to.

> **Note:** All five stages run on every AP queue. Whether the fifth stage actually submits a given document is decided by the AP Base submission logic — see *Dynamic submission in Invoicing* in [AP Base Configuration Documentation](configuration-documentation.md). The E-invoicing Inbox queue has no export pipeline at all, because documents leave it by routing rather than by export.

Before the first API call, the extracted, calculated, and enriched data is mapped to the Coupa API invoice payload.

The first API call creates the draft invoice in Invoicing. The second call attaches the original file. The third call attaches a link to the source document in Document Intelligence to the invoice in Invoicing, so users can easily open the document and its review history if needed. The fourth call attaches the email and, for an e-invoice, the XML. The last call is conditional and depends on the evaluation of the document data: if the document is evaluated as ready for submission, the invoice is submitted for approval in Invoicing.

After the last API call, the results of the API calls are evaluated and the status of the document in Document Intelligence is set accordingly. The high-level logic is as follows:

- If the creation of the draft (the first API call) fails, an error is shown on the document and it is moved to the Failed Export status. In this case no invoice was created in Invoicing at all.
- If any of the subsequent API calls fails, the document is moved to the Exported status (the invoice exists in Invoicing) and a warning on the document names each step that failed and what Coupa returned. All findings are combined into one message, so the full picture is visible wherever only one message is shown.

[AP Base Configuration Documentation](configuration-documentation.md)
