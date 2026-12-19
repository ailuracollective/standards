# Publishing

How to deliver built artifacts to consumers once a release exists. Publishing is a
separate decision from releasing: the version and the tag are already fixed.

## Rules

- Publish only artifacts built from the released tag, and check the tag first.
- Prefer OIDC: request `id-token: write` only in the publish job, exchange it for
  short-lived credentials, and keep no long-lived publish token.
- A target without OIDC is an exception to justify: scoped token, minimum permissions,
  rotation.
- Publish immutably: never overwrite a version already published. Yank or deprecate
  instead.
- Attach checksums and, where supported, provenance or signatures.
- Make it idempotent: retrying a partial publish must not duplicate or corrupt.
- Record what was published, where, and from which tag.
- Keep credentials out of logs and command lines.
- Publishing never changes the version, the tag or the source.

## Checklist

- [ ] The artifact came from the released tag.
- [ ] The registry accepted the exact version.
- [ ] Checksums or provenance are published next to it.
- [ ] The release notes link the published artifact.
