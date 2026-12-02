# Davy: claim-drafts -> claim-kit chain health

**FAIL** as of `d76fb38744`: claim-drafts -> claim-kit chain: FAIL in declarations - ValueError: claim-drafts read 4 undeclared path(s), e.g. jobs/fr-originals/fr-originals-cache/blobs/4d/4d0656a416bb08d9edfa8b5b4ee94bec7275d3aa242b29b3c7e908b893a19cca.pdf, jobs/fr-originals/fr-originals-cache/blobs/65/65409311cad3e59624ed6

| Check | Result | Detail |
|---|---|---|
| population | PASS | census 15003 ids, 3801 decided (contract cf4f05a1b1dc) |
| drafts | PASS | exact coverage and statuses passed |
| dossiers | PASS | summary counts and index membership/statuses match the decided population (fingerprints not re-read) |
| identity_case | PASS | no undeclared letter-case variants across 3801 ids |
| declarations | FAIL | ValueError: claim-drafts read 4 undeclared path(s), e.g. jobs/fr-originals/fr-originals-cache/blobs/4d/4d0656a416bb08d9edfa8b5b4ee94bec7275d3aa242b29b3c7e908b893a19cca.pdf, jobs/fr-originals/fr-originals-cache/blobs/65/65409311cad3e59624ed65a2b4b29f9507167a8ae7607530d170eee5b742902a.pdf, jobs/fr-originals/fr-originals-cache/blobs/86/86fee1e4cc85e2ff5d1c7ca1675b7962d6fc8dec2259315fd766ce42ef48dbc8. |
| unit_tests | PASS | claim-drafts and claim-kit unit tests pass |
