# Scanner Spec

## Requirement

The scanner MUST report a mature repo only when doctrine, RFC, spec, and topology traceability are present.

ID: REQ-scanner-001
Source: RFC 0001 §Design
Scope: v1-mandatory

### Scenario: mature traceability
- **WHEN** a repo has authored doctrine, RFCs, specs, topology, and local skills
- **THEN** the scanner may report `MATURE`
