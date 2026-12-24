---
kind: topic
tags: [topic/inventory]
---

# Photos and files

[inventory.uploads](../code/inventory.uploads.md) looks at the content of a file, never at its name.

- JPEG, PNG, WebP and PDF are accepted. Pictures are made again, which removes hidden data and the GPS position.
- Files get a random name on disk. The original name is only shown.
- An attachment needs a sign-in and is served in a sandbox.
- Files are removed only after the database change has gone through (`delete_files_after_commit`), so a failed change loses nothing.
- At most 12 for each item.

Table: [Table Attachment](../code/Table%20Attachment.md). Related: [Security in layers](Security%20in%20layers.md), [Packs](Packs.md).
