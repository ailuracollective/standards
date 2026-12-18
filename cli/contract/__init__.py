"""Validate that issue and PR templates match the canonical contract.

This package checks:
1. Issue templates have the correct sections (matching contract.toml)
2. PR templates have the correct headings (matching contract.toml)
3. Labels named in templates exist in labels.yml when present
4. Taxonomy mappings are consistent
5. Complexity label policy and standard label entries match contract.toml when present
6. Every standard label description carries the `[Ailura] ` provenance prefix when present
7. Label families keep the canonical order, the frozen `type:*` and `priority:*`
   sets, and the `family:name` separator when present
8. Pull request template coverage: no template without a contract type, the default
   form aside, and the default form carries the required common headings
9. The gate inputs in policy.yml agree with the contract: title types, type labels,
   the approved label, the triage label, and the template paths
10. Every contract entry has a declared consumer in inventory.py, and every
    declaration still names an entry
"""
