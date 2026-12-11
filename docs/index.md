---
title: "Document Intelligence Documentation"
---

## Document Intelligence in Coupa

Document Intelligence is the invoice intake, validation and enrichment module of Coupa. In simple terms, it covers the Accounts Payable part of the Invoice-to-Pay process. Typical users of the Document Intelligence module are AP teams (managers and AP users). It takes in incoming invoices and credit notes — PDFs, scans and structured e-invoices — reads their content, checks it against master data, completes what the document does not state, and hands the invoice over to Invoicing ready for the rest of the process. The result is less manual data entry, more invoices processed without anyone touching them and higher data quality across the AP process.

- **Intake** — invoices arriving by email, through the API and through the supported e-invoicing channels are collected in one place. The supported channels are listed under [Ingestion channels](index.md#ingestion-channels) below.
- **Validation** — business rules check amounts and taxes, purchase order and contract references, and duplicates before an invoice moves on, and show the reviewer exactly what does not reconcile.
- **Enrichment** — the supplier, the customer entity (Chart of Accounts), purchase order lines, tax codes and payment terms are matched from the master data, and selections a reviewer makes are remembered for the next document from the same context.
- **Automation** — documents that pass every check are handed over to Invoicing without review and, where the submission conditions are met, submitted; only the exceptions are left for a person to resolve.

## Ingestion channels

Invoices reach Coupa through several channels. Not all of them pass through Document Intelligence; documents arriving through an unsupported channel follow the standard Invoicing module path.

| Channel | Supported by Document Intelligence |
|---|---|
| Email — sent directly to a Document Intelligence address (recommended), or to the existing Coupa Inbox email address | Yes |
| Document Intelligence API (upload) | Yes |
| Invoicing REST API | No |
| Coupa Supplier Portal (CSP) | No |
| Supplier Actionable Notifications (SAN) | No |
| cXML | No |
| E-invoices retrieved or received by Invoicing (government portals and Peppol for selected countries, SFTP) | Yes |
| E-invoices delivered by certified marketplace partners | Yes |

> **Note:** **Email:** always ask suppliers to send invoices by email **directly to Document Intelligence**, to the email address of the Document Intelligence queue. Keep the Coupa Inbox email address only for suppliers who already send to it directly; never forward invoices to it from your own mailbox.

The document flows behind each channel are described in [AP Base Technical Architecture](technical-architecture.md) and, for e-invoices, in [AP Base E-invoicing](e-invoicing.md).

## The AP Base

The AP Base is the standard, preconfigured setup of Document Intelligence for the accounts payable process in Coupa. It is deployed to the customer's environment and it covers:

- **Non-PO, PO-backed and Contract-backed** invoice workflows, including tax coding (line level taxation) and dynamic submission;
- **PDF and scanned documents**, with extraction schemas for line level and header level taxation. The **Queue Templates** workspace holds one queue of each kind to copy for new queues, and the **AP Documents - US** queue (**9. United States**) processes US documents with header level taxation — PDF and other documents received by email or upload;
- **E-invoices**, read directly from the structured XML, received in the E-invoicing Inbox and routed to one queue per country — Belgium, Germany, France, Poland, Italy, Mexico and Romania. The country queues process PDF documents of their market too.

The business logic is described in [AP Base Configuration Documentation](configuration-documentation.md) and its subpages; how the module connects to the rest of Coupa is described in [AP Base Technical Architecture](technical-architecture.md).

## Tailored to each customer

Every customer's Coupa setup and AP process are different, so the AP Base is the starting point rather than the finished solution. During the implementation, led by Coupa Professional Services or a certified partner, the business process and the Coupa configuration are analyzed and the AP Base is extended where needed. Typical extensions include:

- **Account coding** — populating the billing segments from the document context, historical data or customer-provided defaults, so that more invoices can be submitted without manual coding.
- **Bank details (Remit-To)** — selecting the correct Remit-To record and verifying payment details against the document, so that discrepancies between the master data and the document are caught before payment.
- **Custom fields** — capturing and passing on values for custom fields the customer has added in Coupa, for example to meet requirements of the downstream accounting system.

## Documentation pages

- [AP Base Configuration Documentation](configuration-documentation.md)

  - [AP Base Technical Architecture](technical-architecture.md)
  - [AP Base Standard Extraction Schema (line level taxation)](standard-extraction-schema-line-level-taxation.md)
  - [AP Base Standard Extraction Schema (header level taxation)](standard-extraction-schema-header-level-taxation.md)
  - [AP Base E-invoicing](e-invoicing.md)

    - [AP Base E-invoicing Inbox Schema](e-invoicing-inbox-schema.md)
  - [AP Base Country Extraction Schemas](country-extraction-schemas.md)

    - [AP Base Belgium (BE) Extraction Schema](belgium-be-extraction-schema.md)
    - [AP Base Germany (DE) Extraction Schema](germany-de-extraction-schema.md)
    - [AP Base France (FR) Extraction Schema](france-fr-extraction-schema.md)
    - [AP Base Poland (PL) Extraction Schema](poland-pl-extraction-schema.md)
    - [AP Base Italy (IT) Extraction Schema](italy-it-extraction-schema.md)
    - [AP Base Mexico (MX) Extraction Schema](mexico-mx-extraction-schema.md)
    - AP Base Romania (RO) Extraction Schema
  - [AP Base E-invoicing Mapping Specifications](e-invoicing-mapping-specifications.md)

    - [Poland — KSeF FA (3)](poland-ksef-fa-3.md)
    - [France — Peppol BIS 3.0 and CII](france-peppol-bis-3-0-and-cii.md)
    - [Belgium — Peppol BIS 3.0](belgium-peppol-bis-3-0.md)
    - [Germany — X-Rechnung and ZUGFeRD](germany-x-rechnung-and-zugferd.md)
    - [Italy — FatturaPA 1.2](italy-fatturapa-1-2.md)
    - [Mexico — CFDI 4.0](mexico-cfdi-4-0.md)
    - Romania — RO-CIUS (e-Factura)
- The Integration Setup section (internal) — how a customer's Coupa instance is connected to Document Intelligence and the AP Base is deployed; for Coupa Support, Coupa Professional Services and certified partners, not published with this documentation.
