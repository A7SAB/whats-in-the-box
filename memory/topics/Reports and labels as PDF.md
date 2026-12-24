---
kind: topic
tags: [topic/output]
---

# Reports and labels as PDF

A template becomes a PDF with WeasyPrint, and PDFium makes the pictures for the preview, so the preview is what will be printed.

- A finished document is kept for a day, the newest 6 for each person: [Table Document](../code/Table%20Document.md). Preview, print and email use the same file.
- The PDF engine may load the bundled fonts and nothing else.
- **PDFium can't do two things at once.** The lock `PDFIUM` in [documents.render](../code/documents.render.md) is there because several preview pages at once could stop a worker, until 1.6.1.
- **Labels** are 45 × 22 mm to 194 × 281 mm. Below that, phones can't read the code. The arithmetic is in [documents.paper](../code/documents.paper.md).
- **Shelf strips** have one height, from 14 mm with a code, and are as long as their text.
- Labels that are printed together share a type size where possible.
- **Reports** have the ticked details, for up to 1000 items. The report on who has what needs `holders.view`.

Code: [documents.services](../code/documents.services.md), [documents.reports](../code/documents.reports.md). Tests: [tests.test_documents](../code/tests.test_documents.md) measure the paper and read the codes back. See [QR labels and scanning](QR%20labels%20and%20scanning.md), [Email](Email.md).
