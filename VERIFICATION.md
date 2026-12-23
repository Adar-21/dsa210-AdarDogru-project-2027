# Verification record — 23 December 2026

- Clean V2 archive extracted; validated file links and notebook structure.
- Actual Jupyter execution: six code cells ran against the existing enriched private CSV via Python 3.14.6, ipykernel and nbclient. All returned aggregate outputs; no cell errors. A local sandbox-related kernel shutdown process-enumeration warning occurred after the run; it did not alter computation.
- Five unit tests passed, including original private source validation, coupon counts, overlap, numerical effect sizes and companion-table sums.
- Five SVGs rendered and visually inspected. Main chart heading clarified to avoid implication of monotonic change across time windows; rerendered successfully.
- Updated public reproduction: 240 pseudonymized restaurant rows, 232 ranked pair candidates, and market aggregate manifest reproduce the complete original numerical summary exactly. Original receipt/merchant/email IDs, exact date/time, item and payment details stay private. Historical raw source extraction and companion audit cannot be independently verified from the public release.
- Official account-data request is optional; the analysis is not conditional on a reply.

Repository evaluation requires the originally submitted URL to remain unchanged and public. The student should review the interpretation and practice the defense; independent public statistical regeneration is supported without the private source. This record is not instructor acceptance or a grade.

GitHub publication: after explicit approval for the aggregate results, the public repository at the original URL was updated on main. The existing initial commit was preserved. Remote commit c94bafa contains all 21 intended files; the GitHub README rendering endpoint returned the project heading. No private CSV or receipt files were published.

V3 replication check: all six public tests passed (the optional private-source test is skipped without the private file, and passed separately with the owner’s private source). The public recomputation matched the previous complete JSON exactly in the local environment. Six notebook code cells were executed through Jupyter with only public input; all succeeded, with the same sandbox shutdown warning after calculation. A read-only GitHub Actions replication workflow is included.
