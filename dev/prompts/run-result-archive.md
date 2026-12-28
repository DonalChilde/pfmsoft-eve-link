# Archive `run` results

**Status:** Implemented and validated.

This prompt records the agreed feature direction and implementation.

## Goal

Add an opt-in archive to `eve-link run`. The archive is a zipped record of the
results of one invocation. It is separate from the command's normal output and
must also be saved when normal output goes to stdout.

## Agreed direction

- Select archiving with an explicit destination path.
- Archive the existing result envelopes, not just response data.
- Include successful, invalid, and failed request results together. Do not
  turn an error into a success or omit it from the record.
- Choose the result member format by the number of results actually archived:
  one result uses JSON; zero or multiple results use JSONL.
- On cancellation or a job-level error after some results, save available
  results in a clearly identified partial archive.
- Do not publish an archive for a job-level error or cancellation before the
  first result.
- Produce a standard ZIP archive with exactly two members:
  - `results.json` contains one complete UTF-8 JSON result envelope when
    exactly one result was archived.
  - Otherwise, `results.jsonl` contains one compact UTF-8 JSON envelope per
    line. An empty successful job has an empty `results.jsonl` member.
  - `manifest.json` identifies the result member, result count, and whether
    the archive is complete or partial. It also contains error counts.
- The existing `--overwrite` applies to both named output files.
- After writing both staged outputs, attempt to publish the archive first.
  Attempt to publish the normal output file even if archive publication fails.
  If archive publication fails during cancellation, report the failure and
  exit with status 1 rather than 130.
- If the normal output stream fails while results are being written, stop and
  do not publish the archive. This is different from a job-level error or
  cancellation, for which a partial archive may be published.
- If archive staging or serialization fails while results are arriving,
  continue consuming results and writing normal output. Report the archive
  failure and exit with status 1; do not publish the incomplete archive.
- If normal output file publication fails during cancellation, report the
  failure and exit with status 1 rather than 130.

Archiving does not otherwise change the normal result stream or its format.
An archived request failure remains a request failure.

## Current behavior

- [`run.py`](../../src/pfmsoft/eve_link/cli/request/run.py) selects input and
  output formats, creates the job, and reports its outcome.
- [`output.py`](../../src/pfmsoft/eve_link/cli/request/output.py) incrementally
  serializes `EsiResult` envelopes and drains accepted work after cancellation.
  Results arrive in completion order and include `input_index` for correlation.
- [`EsiResult`](../../src/pfmsoft/eve_link/models.py) contains a sanitized
  submitted request, a result, and optional warnings. Success data may still
  contain sensitive or private ESI data.
- Normal JSON output shape follows input shape. An array with one request
  produces an array. Archive shape instead follows actual result count.
- [`helpers.py`](../../src/pfmsoft/eve_link/cli/helpers.py) stages file output
  privately and publishes it atomically, rejects input aliases, and protects
  against overwriting unless requested.
- `--details` controls whether successful envelopes include timing and safe
  response headers. Request-level failures produce exit status 1. Cancellation
  produces status 130 and may emit completed or cancelled results.

## Approved manifest

Use this versioned manifest schema:

```json
{
  "version": 1,
  "status": "complete",
  "result_member": "results.json",
  "result_count": 1,
  "invalid_count": 0,
  "error_count": 0
}
```

`status` is `complete` or `partial`. `result_member` is the name of the
corresponding result member. `result_count` counts archived envelopes.
`invalid_count` counts envelopes with `result.status` equal to `invalid`;
`error_count` counts those with `result.status` equal to `error`, including
cancellation results. Their sum is the number of failed request results.
These counts do not include a job-level error without its own result envelope.

## Archive contract

- Add `--archive PATH` to `run` only. Require a file path; `-` is not stdout.
  For example:

  ```bash
  eve-link run --from requests.json --archive results.zip
  eve-link run --from requests.jsonl --to results.jsonl --archive results.zip
  ```

- Preserve envelope content and completion order across normal output and the
  archive. Archive encoding is independent of `--output-format` and `--indent`.
  `--details` applies equally to both because both consume the same results.
- A complete archive means the job finished consuming its input normally. It
  may contain request-level failures. A partial archive means cancellation or
  a job-level failure interrupted processing after at least one result. Do not
  invent records for requests that did not produce results.
- Reject an archive path that aliases the input or normal output, including
  symbolic or hard links. Check destinations before starting request
  execution and again at publication, following existing file-output safety
  practices.
- Create parent directories as needed. Stage the ZIP and any temporary result
  data privately, publish the ZIP atomically, and clean up staged files on
  failure. Do not write tokens, extra request headers, or diagnostic exception
  text into the manifest.
- Normal output and the archive are separate publications, not a transaction.
  An error publishing either must be reported on stderr with a nonzero exit.
  Previously emitted stdout or an already published file cannot be rolled
  back. In particular, if normal output file publication fails after archive
  publication, the archive remains in place.
- Suppress archive success messages with `--quiet`, but never suppress errors.
  Keep all messages off stdout.

ZIP compression is not encryption. The archive can contain private response
data, submitted request parameters, and error details even when sensitive
headers and known tokens are sanitized. On POSIX, stage the archive and any
temporary result data with mode `0600`; the published archive retains that mode.
On other platforms, access depends on filesystem security settings. These
permissions do not protect extracted files. Document these limits and advise
users to apply any additional protection they need and dispose of data safely.

## Implementation approach

1. Add a CLI-owned archive writer and connect it to the existing result
   consumption path. Feed each result to normal output and the archive without
   executing requests twice, repeating warning messages, or accumulating an
   entire batch in memory. Keep the archive option scoped to `run`.
2. Determine the archive member name from the actual number of emitted
   results, including when input is stdin or a stream of unknown length.
   Consider privately staging the first result until a second result arrives;
   then stream the remaining JSONL records. Ensure the one-result path also
   works for a single-item array or JSONL input and for a partial batch.
3. Finalize the writer after result draining and job outcome classification.
   Publish partial archives after cancellation or a job-level error with
   results. Report output and archive failures explicitly; do not promise an
   archive whose bytes were not saved. Disable the archive writer after its
   staging or serialization failure and continue normal output. Keep normal
   output publication independent of archive publication failure.
4. Reuse or carefully extend the existing staging and destination checks for
   binary ZIP output. Verify the input, normal output, and archive cannot alias
   one another, including at publication. Do not change unrelated commands'
   behavior.
5. Update rendered CLI help, the CLI reference, and the CLI request guide.
   Explain archive contents, partial runs, data sensitivity, and overwrite
   behavior. Keep the project overview current if the implemented architecture
   changes.

### Archive failure handling

- Write each result to normal output first, then attempt to archive it.
- If archive staging or serialization fails, record the error, disable the
  archive writer, and continue consuming results and writing normal output.
  Do not publish the incomplete archive.
- Finalize a usable archive after the job ends. If finalization fails, report
  the error and continue with normal output publication.
- Attempt archive publication first. Attempt normal file publication even if
  archive publication fails.
- Report archive errors on stderr and exit with status 1, including during
  cancellation.
- Keep archive error handling separate from normal output error handling. If
  the normal output stream fails, stop processing and do not publish the archive.

## Verification plan

Add focused tests using existing CLI fixtures and mocked external services:

- Archive one successful result from stdout and compare the parsed envelope
  with normal output. Cover `--details` and stdout/stderr separation.
- Cover one-item array and one-line JSONL input, multiple results, an empty
  successful batch, and unknown-length stdin. Check member names, count,
  parsing, completion order, and correlation.
- Cover mixed successes, invalid records, HTTP or other request errors, and an
  all-failed batch. Check archived envelopes, manifest counts, and unchanged
  exit status.
- Cover cancellation and job-level failure after results, including a partial
  batch with one result. Check the manifest, available records, normal output,
  and exit status. Test failure before any result separately.
- Cover archive creation with file output and stdout, with archive disabled,
  and with different normal output formats and indentation.
- Cover existing destinations, `--overwrite`, input/output/archive path
  collisions and link aliases, publication-time collisions, inaccessible
  destinations, archive write/finalization failures, and temporary-file cleanup.
  Assert no network execution for destination errors detected in preflight.
- Verify archive publication is attempted first, normal file publication is
  still attempted if it fails, and an already published archive remains if
  normal file publication fails. Verify archive publication failure during
  cancellation is reported and exits 1. Verify a normal output stream failure
  during result writing does not publish an archive.
- Verify archive staging and serialization failures do not prevent remaining
  results reaching normal output or its file being published. Verify the
  failure is reported, exits 1, and does not publish a damaged archive.
  Verify normal file publication failure during cancellation exits 1.
- Check that known token values and unsafe headers are absent from archived
  envelopes and that private results are not exposed through permissive
  staging files. Do not assume response data itself is non-sensitive.
- Verify help text and documentation examples against the implementation.
  Run the smallest relevant pytest selection and Ruff checks, using the
  project environment without implicitly installing dependencies.

## Validation

- Request CLI and helper tests: 167 passed.
- Ruff and type checks passed for the changed Python files.
- The Zensical documentation build passed in strict mode.

