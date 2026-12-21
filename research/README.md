# Review protocol and synthesis
 
How the evidence map in the [main README](../README.md) was built, what it supports and what it does not. Full list: [SOURCES.md](SOURCES.md). Checked 21 December 2026.
 
**Status:** structured review with systematic elements. It is **not** a PRISMA-compliant systematic literature review.
 
## 1. Research questions
 
- **RQ1.** How is the Forward Deployed Engineer (FDE) role defined?
- **RQ2.** Which parts of the work are covered well, and which thinly?
- **RQ3.** How independent and how actionable is the evidence?
 
## 2. Source identification
 
- A starting list of 24 curated sources. Its original search process was not recorded.
- 25 sources added through web searches on 21 December 2026 and links from a [community list](https://github.com/krisdiallo/awesome-forward-deployed-engineering).
- Search themes: FDE agent papers, job-posting and SSRN studies, vendor announcements, practitioner essays, consultancy and analyst commentary, Gartner's 2026 forecast.
- No academic database (Scopus, Web of Science, ACM, IEEE) was searched systematically.
 
```mermaid
flowchart TD
  A[Starting list: 24] --> C[Coded corpus: 49]
  B[Added from searches and links: 25] --> C
  C --> D[Month confirmed: 36]
  C --> E[Month not confirmed: 13]
```
 
Screened and excluded records were not counted, so no PRISMA flow diagram is given.
 
## 3. Eligibility
 
| Include | Exclude |
|---|---|
| Published 2025 or later | SEO, salary and interview guides |
| Academic, official, practitioner or news sources about FDE work | Wikis and general AI engineering material |
 
Some entries without a confirmed date are kept where content points to 2025 or later.
 
## 4. Coding
 
- **Six dimensions**, each 0 (absent), 1 (mentioned) or 2 (central).
- **Actionability (1 to 5):** how directly a reader could apply the source.
- **Independence (1 to 5):** how far it stands apart from a party selling FDE services.
- **One coder, no agreement check.** Scores rest on titles and summaries, not full-text extraction.
- **Access:** 5 opened, 34 search text only, 10 linked only.
 
## 5. Synthesis
 
### RQ1. Definition
 
- One SSRN paper (R8) proposes three defining properties: product ownership, two-way knowledge flow and a loop from field work back to the product.
- A second (R9) separates the role from four adjacent roles.
- Gartner (A4) warns that some providers apply the label to ordinary implementation or consulting work.
 
### RQ2. Coverage
 
| Dimension | Central | Mentioned | Absent |
|---|---|---|---|
| Role definition | 12 | 30 | 7 |
| Customer discovery | 6 | 15 | 28 |
| Technical build | 8 | 8 | 33 |
| Evaluation | 7 | 6 | 36 |
| Business and organisation | 28 | 14 | 7 |
| Skills and hiring | 9 | 4 | 36 |
 
Mean score by source type:
 
| Type | n | Role | Discovery | Build | Evaluation | Business | Skills |
|---|---|---|---|---|---|---|---|
| Research | 9 | 0.6 | 0.8 | 1.4 | 1.4 | 0.4 | 0.3 |
| Official | 8 | 1.1 | 0.5 | 0.1 | 0.1 | 1.8 | 0.5 |
| Use case | 4 | 1.5 | 1.2 | 1.2 | 0.8 | 0.8 | 1.0 |
| Framework | 8 | 1.5 | 1.1 | 0.5 | 0.1 | 1.5 | 0.5 |
| Analysis | 20 | 1.1 | 0.1 | 0.1 | 0.1 | 1.9 | 0.3 |
 
### RQ3. Strength of evidence
 
| Quadrant (split at 3) | Count | Sources |
|---|---|---|
| Actionable and independent | 1 | A1 |
| Independent, less actionable | 15 | See the matrix |
| Actionable, less independent | 10 | O1, U1, U2, U3, F1, F2, F4, F5, F6, F7 |
| Low or middling on both | 23 | See the matrix |
 
## 6. Limitations
 
- The corpus is a convenience sample, so counts and dates do not measure the field.
- Research entries are preprints or SSRN postings; peer review was not confirmed.
- Several news items repeat one announcement or forecast and are not independent.
- Vendor outcome figures and analyst forecasts have not been verified.
- Quadrant placement near the midpoint can change with a small scoring difference.
 
## 7. To make this a full systematic review
 
1. Register a protocol before searching.
2. Run fixed search strings in named databases and record every hit.
3. Have two people screen and code independently, then report agreement.
4. Appraise quality from full texts and publish a PRISMA flow diagram.
 