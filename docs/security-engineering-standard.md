# Security Engineering Standard

This document defines the security engineering requirements for software developed
and maintained by Ailura Collective. It covers application code, dependencies,
interfaces, data, infrastructure, and development workflows.

These requirements apply to Ailura-maintained projects. Merely adopting other artifacts
from `ailuracollective/standards` does not make this security standard mandatory for a
repository; a project outside Ailura's maintained scope is subject to it only through
explicit project-level adoption.

This standard concerns how software is designed, built, tested, deployed, and operated.
It is not a vulnerability-disclosure policy. Each repository may maintain its own
security contact, disclosure process, or security documentation in whatever location
fits its needs.

## Normative language

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are to be
interpreted as normative requirements:

- **MUST / MUST NOT**: an absolute requirement or prohibition.
- **SHOULD / SHOULD NOT**: a recommendation that may be departed from only when the
  reason and compensating measures are understood.
- **MAY**: an optional practice.

Requirements apply proportionately to the system's risk, data sensitivity, exposure,
and operational impact. A narrower implementation is not an exemption from a
requirement that applies to its actual threat surface.

## 1. Security principles

- Security MUST be considered throughout design, implementation, review, deployment,
  and operation, not added only before release.
- Systems SHOULD identify their assets, trust boundaries, entry points, and material
  threats before implementing security-sensitive features.
- Security controls MUST be appropriate to the impact and likelihood of the threats
  they address.
- Access MUST be denied by default; permissions MUST be granted explicitly and limited
  to the resources and actions required.
- Security-sensitive behavior MUST fail safely. An error, timeout, missing
  configuration, or unavailable security dependency MUST NOT silently disable a
  required control.
- Security assumptions and material residual risks SHOULD be documented where
  maintainers can find them.

## 2. Identity and access control

- Authentication and authorization MUST be enforced as separate decisions.
- Protected operations MUST verify the caller's identity and permission for the
  specific resource and action.
- Authorization MUST be checked server-side or at another trusted enforcement
  boundary; client-side checks are not sufficient.
- Privileged access MUST follow least privilege and SHOULD be time-bound where
  practical.
- Service identities MUST be distinct where their permissions or responsibilities
  differ; shared human credentials MUST NOT be used for automation.
- Passwords MUST be stored using a maintained, purpose-built password hashing
  algorithm with a unique salt and appropriate work parameters. Reversible encryption
  and general-purpose fast hashes MUST NOT be used for password storage.
- Session identifiers and authentication tokens MUST be generated using
  cryptographically secure randomness, protected in transit, and invalidated when
  expired, revoked, or no longer needed.
- Multi-factor authentication SHOULD protect privileged and sensitive accounts.

## 3. Input and output security

- All data crossing a trust boundary MUST be treated as untrusted, including data from
  internal services, databases, files, queues, environment variables, and third-party
  APIs.
- Inputs MUST be validated against explicit type, format, size, range, and business
  constraints before use.
- Validation MUST be performed at the boundary where data enters a trusted component;
  downstream components MUST preserve their own invariants rather than assume every
  caller validated the data.
- Database queries MUST use parameterized interfaces or safe query builders. Untrusted
  data MUST NOT be concatenated into executable query text.
- Output MUST be encoded for its destination context (for example HTML, attributes,
  JavaScript, URLs, shell commands, or logs) to prevent injection.
- Applications MUST avoid invoking shells with untrusted input. Where process
  invocation is necessary, arguments MUST be passed separately and validated against
  an allowlist.
- File uploads and file processing MUST enforce type, size, storage, and path
  restrictions; user-controlled names MUST NOT determine trusted filesystem paths.
- APIs MUST enforce request size and resource limits appropriate to their exposure and
  MUST return errors that do not disclose secrets or internal implementation details.

## 4. Secrets and cryptography

- Secrets MUST NOT be committed to source control, embedded in distributable artifacts,
  or exposed in client-side code.
- Secrets MUST be provided through an approved secret-management mechanism or
  protected runtime configuration, with access restricted to the workloads that need
  them.
- Secrets MUST be rotatable; suspected exposure MUST trigger revocation or rotation
  and an impact assessment.
- Cryptographic operations MUST use maintained, widely reviewed libraries and
  protocols. Custom cryptographic algorithms or protocols MUST NOT be implemented.
- Deprecated, broken, or inappropriate algorithms and protocol versions MUST NOT be
  used for new functionality.
- Sensitive data MUST be protected in transit using authenticated encryption
  protocols configured with currently supported versions and secure settings.
- Encryption at rest SHOULD be used when storage compromise would expose sensitive
  data; key material MUST be separated from the data it protects and access-controlled.
- Random values used for security purposes MUST come from a cryptographically secure
  random generator.

## 5. Data protection

- Systems MUST collect and process only the data necessary for a defined purpose.
- Sensitive data MUST be classified and handled according to its sensitivity and
  applicable legal or contractual requirements.
- Retention periods MUST be defined for sensitive and personal data; data MUST be
  deleted or irreversibly anonymized when no longer required, subject to legitimate
  retention obligations.
- Production data MUST NOT be copied into development, test, or demonstration
  environments unless necessary, authorized, and protected with equivalent controls.
  Synthetic or appropriately anonymized data SHOULD be preferred.
- Backups containing sensitive data MUST be access-controlled and protected in transit
  and at rest; restoration procedures SHOULD be tested.
- Data exports, caches, temporary files, and diagnostic artifacts MUST receive
  protections appropriate to the data they contain.

## 6. Dependencies and infrastructure

- Dependencies MUST come from identifiable, trusted sources and MUST be inventoried
  through the project's dependency manifests and lockfiles where supported.
- Dependency updates and security advisories MUST be reviewed; known exploitable
  vulnerabilities MUST be assessed and remediated according to their risk.
- Dependency update automation MUST be enabled in every repository with code
  (Dependabot by default), scheduled weekly, and MUST open a pull request for each
  update.
- Unmaintained or abandoned dependencies SHOULD NOT be introduced for security-critical
  functionality without a documented risk decision and maintenance plan.
- Runtime services, base images, build tools, and infrastructure components MUST be
  kept on supported versions and updated to address relevant security fixes.
- Production infrastructure MUST expose only required services and network paths.
- Security-sensitive configuration MUST be explicit, reviewed, and separated from
  environment-specific secret values.
- Infrastructure changes MUST be reviewable and traceable; manual changes to
  production SHOULD be minimized and recorded.

## 7. CI/CD and automation

- Automation MUST use least-privilege permissions, scoped to the job and operation
  that require them.
- Workflows that execute untrusted pull-request code MUST NOT receive secrets or
  write-capable credentials.
- Credentials MUST NOT be persisted or passed between jobs unless required; their
  lifetime and scope SHOULD be minimized.
- Actions, reusable workflows, and external build dependencies SHOULD be pinned to
  immutable revisions or otherwise protected against unexpected upstream changes.
- Release artifacts MUST be traceable to reviewed source revisions and their build
  process.
- Deployment workflows MUST separate validation from privileged deployment actions
  and MUST restrict who or what can trigger production changes.
- CI logs and artifacts MUST NOT expose secrets, private keys, tokens, or sensitive
  production data.

## 8. Logging and monitoring

- Security-relevant events SHOULD be logged with enough context to support detection
  and investigation, including authentication failures, authorization denials,
  privilege changes, and sensitive administrative actions.
- Logs MUST NOT contain passwords, access tokens, private keys, session identifiers,
  or unredacted sensitive personal data.
- Log access MUST be restricted, and retention MUST be proportionate to operational,
  security, and legal needs.
- Applications SHOULD alert on anomalous or repeated security-sensitive failures when
  reliable detection is practical.
- Logging failures MUST NOT cause sensitive data to be disclosed or required security
  controls to be bypassed.

## 9. Security testing and review

- Security-sensitive changes MUST receive review proportionate to their risk before
  release.
- Tests MUST cover security-relevant behavior, including access-control boundaries,
  validation failures, and error paths where applicable.
- Automated analysis SHOULD be used where it provides meaningful coverage, including
  static analysis, dependency vulnerability checks, secret scanning, and dynamic
  testing.
- Findings MUST be triaged; suppressions and exclusions MUST have a documented
  rationale and an owner or review condition.
- Security tests MUST NOT rely solely on the expected success path. Negative cases,
  boundary conditions, and attempts to bypass controls SHOULD be included.
- A release MUST NOT proceed with an unresolved critical security finding unless an
  explicitly authorized exception defines compensating controls and a remediation
  deadline.

## 10. Vulnerability management

- Security findings MUST be recorded, triaged, and tracked to remediation or an
  explicitly accepted risk.
- Severity assessment MUST consider exploitability, exposure, affected assets, and
  potential impact rather than relying on a score alone.
- Confirmed vulnerabilities MUST be addressed within timeframes appropriate to their
  severity and exposure.
- Fixes SHOULD include regression tests or other evidence that the vulnerable behavior
  is no longer possible.
- Security incidents involving exposed credentials or sensitive data MUST trigger
  containment, credential revocation or rotation where applicable, impact assessment,
  and recovery actions.
- Each repository MUST define or identify an appropriate vulnerability-disclosure
  channel. This central engineering standard does not prescribe the location or
  contents of a repository's disclosure policy.

## 11. Exceptions and compliance

- Exceptions to MUST requirements MUST be explicit, scoped, justified, and approved by
  an accountable maintainer or security owner.
- An exception MUST identify the affected system and requirement, the risk accepted,
  compensating controls, an owner, and an expiration or review date.
- Exceptions MUST be revisited when the system, threat model, or exposure changes and
  MUST NOT silently become permanent defaults.
- Compliance claims MUST be supported by evidence; the existence of this document
  alone does not demonstrate that a system satisfies its requirements.
