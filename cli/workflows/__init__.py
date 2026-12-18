"""Validate GitHub workflow semantics that the schema and actionlint cannot.

`check-jsonschema` validates the workflow schema and `actionlint` checks
expressions, the job graph, runner labels and shell snippets. Neither checks the
repository invariants here, because they are local policy rather than GitHub
syntax:

1. Every job that runs steps sets `timeout-minutes`.
2. Every `actions/checkout` step sets `persist-credentials: false`.
3. Every workflow declares top-level `permissions`.
4. Remote action references are not pinned to the moving `main` or `master`.
5. Every local reference exists, and a local reusable workflow declares
   `workflow_call`.
"""
