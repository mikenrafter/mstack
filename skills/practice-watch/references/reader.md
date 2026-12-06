# Reader imports

Read this before replacing a Reader copy or writing a references ledger.

## Repairing a failed transcript import

A video document whose content is the "Youtube does not provide subtitles"
placeholder, or another explicit no-transcript notice, is a failed import,
not an unread item. Get the transcript from captions or `video-fallback`,
then replace the copy:

```sh
readwise reader-create-document --url <source> --markdown <transcript> \
  --title <title> --category video --tags <same tags> --notes <ledger>
```

Move the new document to the failed one's location with
`reader-move-documents --document-ids <new-id> --location <location>`, and
archive the failed one:

```sh
readwise reader-move-documents --document-ids <old-id> --location archive
```

The Reader CLI has no delete command, so archive is the closest available
removal. Record both document IDs in the digest.

## Enhanced transcripts

Reader's web app can enhance the transcript of a video it already has. The
CLI and public API expose no equivalent call, and the docs do not establish
that the control refetches a missing caption track. A placeholder document
still needs the captions or `video-fallback` route above, then a re-import.

## References ledger

For each item read, list every work or named idea it points to, with a link
and the timestamp or section where it appears: books, papers, films, people,
concepts and the author's own work. Group by kind and keep speaking order;
include passing references the owner might want to retrieve.

When the item has a Reader document, write the ledger as one top-level note
on it, in Markdown with links intact. It is a note, not a set of highlights:
do not create a highlight per reference. An item with no named references
gets no ledger; say so in one line rather than inventing entries.
