# Climate Policy Database licence and attribution

SPDX-License-Identifier: CC-BY-4.0

## Scope and source

This notice accompanies `cpdb_slim.csv`, the teaching subset of **Climate Policy
Database, version v.2025**, and its provenance file `source.json`.

Data creators:

- NewClimate Institute
- Wageningen University and Research
- PBL Netherlands Environmental Assessment Agency

Recommended citation supplied by the dataset publisher:

> NewClimate Institute, Wageningen University and Research & PBL Netherlands
> Environmental Assessment Agency. (2025). Climate Policy Database.
> DOI: 10.5281/zenodo.19682932

- [This release and its licence metadata](https://zenodo.org/records/19682932)
- [Persistent DOI](https://doi.org/10.5281/zenodo.19682932)
- [Climate Policy Database website](https://climatepolicydatabase.org/)

The release was published on 2026-04-21. Its source file is
`ClimatePolicyDatabase_v2025.csv`, with the publisher's checksum
`md5:e64ffc22b4bdb188c5c07465a943f400`.

## Licence and redistribution

The source release is licensed under **Creative Commons Attribution 4.0
International (CC BY 4.0)**. Copying and redistribution, including in a public
GitHub repository, and adaptation are permitted, including commercially.

- [Licence summary](https://creativecommons.org/licenses/by/4.0/)
- [Full legal code](https://creativecommons.org/licenses/by/4.0/legalcode)

When redistributing, credit the creators, retain the source and licence links
and supplied notices, and identify modifications. Do not imply endorsement or
impose additional legal or technological restrictions that prevent uses
permitted by the licence. The licence includes applicable sui generis database
rights; it does not grant unrelated third-party rights.

## Changes made for this repository

`../../scripts/fetch_cpdb.py` keeps **10 of the original 28 columns**, preserves all
**6,727 rows**, normalizes `decision_date` to nullable integer years, and writes
the result as a new CSV. Missing or non-numeric decision years are represented
as missing values. No policy text was added from external sources.

`source.json` is repository-generated provenance, not an additional dataset
download. It records the source release, creators, licence and retained columns.
The source licence is preserved; no additional restrictions are imposed on
reuse of this subset or its accompanying provenance.

The data are provided without warranties, subject to the disclaimers in CC BY
4.0. Counts of entries are not measures of policy ambition or completeness.

The release licence, source checksum and subset transformation were checked
on **2026-11-27**. This notice summarizes the requirements; the linked legal
code governs. Update the release-specific details when refreshing the dataset.
