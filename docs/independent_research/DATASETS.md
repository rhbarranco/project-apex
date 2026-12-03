# Free bulk data and point in time suitability

Checked December 2, 2026 against the primary sources linked below. “Documented” means official access documentation was inspected; it does not mean a full archive was downloaded or its records validated. Only the two small samples identified as downloaded were acquired. All suggested paths avoid paid queries and authentication except ALFRED’s API, which is explicitly excluded from this task.

## Recommended acquisition order

1. Preserve macro vintages with Philadelphia Fed RTDSM and FRED-MD archives.
2. Add SEC filings and accession-level fundamentals; prioritize Form 4 for the existing insider work, using filing availability rather than transaction date.
3. Add a narrowly scoped GDELT stream and government regulatory records with explicit availability timestamps.
4. Solve historical security identifiers, delistings, corporate actions, and tradable prices before stock-level strategy claims. None of the sources below alone supplies that complete panel.

These are proposed priorities based on Apex’s observed gaps. They are not implemented ingestion pipelines.

## Financial data

### SEC financial statement data sets

**Access:** documented, free quarterly ZIP downloads containing tab-delimited submission, number, tag, and presentation tables. The SEC describes the values as filed, with extracted information beginning in the XBRL era. **Route:** [official download directory](https://www.sec.gov/dera/data/financial-statement-data-sets.html), [table definitions](https://www.sec.gov/dera/data/fsds.pdf).

**Point-in-time design:** retain accession `adsh`, CIK, tag, units, period, duration, and `accepted`. Join numeric facts to submissions before filtering by decision time. Keep amendments as new observations; never overwrite the earlier fact. Period end is not publication time. SEC acceptance, public dissemination, and the quarterly bulk file’s own availability are different timestamps. A historical reconstruction assumes the underlying filing could have been parsed then; an actual bulk-only system cannot claim earlier access than the bulk publication. Normalize time zones and apply a documented dissemination/processing delay.

**Status:** source schema inspected; archive ingestion not implemented. Do not mix quarterly and year-to-date amounts or incompatible dimensions.

### SEC submissions and company facts bulk archives

**Access:** documented unauthenticated APIs with nightly bulk ZIPs. The official API guide links `submissions.zip` and `companyfacts.zip`; use those links rather than per-company requests for broad coverage. [SEC API guide](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).

**Point-in-time design:** archive raw bytes, preserve accession-level facts, and join to historical filing timestamps. The “frames” endpoint selects facts that fit calendar periods and is not a historical-as-of selector. Current ticker/name metadata does not establish historical security membership. A nightly downloaded aggregate is a current snapshot, even when it contains earlier filings.

**Status:** documentation verified; no SEC API or bulk download executed. Large archives need an explicit storage budget and streaming processing.

### SEC insider and ownership filings

**Access:** free EDGAR indexes, daily filing archives, and filing documents provide a credential-free route to Forms 3/4/5 and 13F research. Indexes cover 1994Q3 onward. Automated requests require a declared user agent; SEC currently states a maximum of 10 requests/second. Proposed implementation should use at most 2 requests/second with caching and backoff. [EDGAR access and archive documentation](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data).

**Point-in-time design:** distinguish trade date, reporting period, filing acceptance, and public availability. Preserve corrections and amendments. Map securities and officer roles using only evidence known then. A 13F report describes an earlier position; it does not reveal the position on the quarter-end date in real time.

**Status:** documented alternative to metered insider endpoints; parser and historical price join remain planned. A compliant identifying contact would be needed for a later SEC downloader; none was invented or sent here.

### Kenneth French research factors and portfolios

**Access:** public ZIP/CSV downloads; daily three-factor data were downloaded, hashed, and parsed. The actual file has four numerical columns: Mkt−RF, SMB, HML, and RF. The library documents changes to CRSP processing, including its 2025 move from FIZ to CIZ inputs. [Data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html).

**Point-in-time design:** current files can revise historical values and methodology. They are research portfolio returns, not executable individual-stock prices or a historical publication ledger. Lagging rows does not fix vintage or publication-availability leakage. Use the sample for engine throughput and methodological diagnostics; do not certify a live strategy from it.

**Status:** downloaded 178,326 bytes; 17,084 pre-1990 source rows parsed, 17,064 after warm-up. Free access does not itself establish an unrestricted redistribution license.

### CFTC Commitments of Traders

**Access:** documented annual compressed text and Excel archives. Legacy futures-only history extends to 1986; other report families have different coverage. CFTC notes that before September 30, 1992, only mid-month and month-end observations are available and some mid-month data were not originally published. [Historical compressed archives](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm).

**Point-in-time design:** use actual release dates, not position dates or a universal assumed lag. Preserve delayed releases and later corrections. Exclude retrospectively compiled unpublished rows from tradable-as-of tests. Treat report-family, contract-unit, and methodology changes explicitly.

**Status:** documented only; useful proposed positioning inputs after availability reconstruction, not a ready-made PIT panel.

## Economic data

### Philadelphia Fed real time data set

**Access:** public Excel workbooks containing observation periods in rows and historical vintages in columns. Monthly real-output vintages start in November 1965. [RTDSM overview](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/real-time-data-set-for-macroeconomists), [real-output download page](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/routput).

**Status:** downloaded 701,567 bytes; normalized 142,807 numeric cells and 734 vintage columns; performed 288 historical as-of queries. This is the implemented vintage example, not a macro prediction experiment.

**Point-in-time design:** select the eligible vintage at each decision date. The prototype delays each monthly vintage to the first day of the next month. This is a conservative convention, not a measured release timestamp. The provider’s notes explain changing national-account concepts, rebasing, reconstructed deep-history sources, and revision caveats. Compute growth within a compatible vintage and check variable-specific notes before use. [Provider methodology](https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/data-files/documentation/gen_doc_NIPA.pdf).

### FRED-MD and FRED-QD vintage archives

**Access:** public monthly/quarterly CSV files and historical ZIP archives. The official page currently lists FRED-MD archives for 1999-08–2014-12 and 2015-01–2025-12, and FRED-QD for 2018-05–2025-12. Current-vintage series histories must not be mistaken for vintage histories. [Official databases and downloads](https://www.stlouisfed.org/research/economists/mccracken/fred-databases).

**Point-in-time design:** ingest archive members separately, retain missing-value patterns and transformation codes, and record vintage availability. Earlier historical vintages can be reconstructed products rather than files published on those dates; inspect the accompanying methodology. Avoid full-sample imputation, standardization, PCA, or feature filtering. Fit each transformation within the training window.

**Status:** archive links documented, not downloaded. Strong next candidate for multivariate macro interaction research. Archive size labels were observed on the source page, not independently measured.

### ALFRED

**Access:** historical-vintage services exist, but the FRED web-service API requires a registered API key. That conflicts with this session’s no-credentials constraint. [Official API-key requirements](https://fred.stlouisfed.org/docs/api/api_key.html).

**Status:** excluded from implemented acquisition. Do not silently fall back to a current FRED series and label it point in time. Public manual downloads, if later used, need their own availability and provenance verification.

## Historical events

### GDELT

**Access:** free raw ZIP/TSV event archives and GKG data. GDELT 1.0 files before April 2013 are organized by event date; later daily files are organized by when an event was found in news. GDELT 2.0 documents 15-minute updates and a mentions table. [Raw data and archive behavior](https://gdeltproject.org/data.html), [2.0 documentation](https://blog.gdeltproject.org/gdelt-2-0-our-global-world-in-realtime/).

**Point-in-time design:** use first observation/mention and file availability, not only event date. Preserve original download shards, deduplicate syndicated reports, and build aggregates from only mentions already seen. Later article edits, cumulative mentions, changes in source coverage, and machine-coded event errors can contaminate features. Country or company mapping needs its own dated evidence; organization names are not reliable stock identifiers.

**Status:** documented only. Start with a small date/country/topic slice. Full GKG archives are very large. Avoid cloud warehouse queries under the no-spend constraint; use bounded raw-file downloads. Historical archives are not automatically a contemporaneously observed news tape.

### GovInfo Federal Register

**Access:** public machine-readable bulk XML with schemas and resources. The inspected Federal Register bulk directory exposes year folders from 2000 onward. [Bulk Federal Register](https://www.govinfo.gov/bulkdata/FR).

**Point-in-time design:** keep publication date, public-inspection availability if independently evidenced, effective date, and later corrections separately. Do not assign a rule’s full final text to its earlier proposal date. Archive the text used by the model and its content hash. Classifying likely sector exposure is a separate hypothesis, not an observed market effect.

**Status:** documented only; good initial source for a legal/regulatory event database. No legal interpretation or impact classifier was implemented.

### GovInfo bill status and congressional bills

**Access:** public XML bulk directories by Congress, including bill-status folders from the 108th Congress in the inspected listing. [Bill status](https://www.govinfo.gov/bulkdata/BILLSTATUS), [bulk collections](https://www.govinfo.gov/bulkdata/).

**Point-in-time design:** a current bill-status file can contain the entire later action history. Reconstruct each action only when publicly known and retain contemporaneous text versions; enactment, future amendments, or later summaries must not appear at introduction. File modification time alone does not prove every historical field’s original availability.

**Status:** documented only; a historical knowledge-state reconstruction is needed before predictive use.

### Federal Reserve policy documents

**Access:** public historical statements, minutes, projections, transcripts, and staff materials by year. This is a document archive requiring collection work, not a verified single bulk table. [Official historical materials](https://www.federalreserve.gov/monetarypolicy/fomc_historical.htm).

**Point-in-time design:** meeting date and public release date are different. Statements, minutes, staff forecasts, and transcripts have different disclosure schedules. Treat later-released staff materials as later knowledge, regardless of the date discussed. Store release evidence per document.

**Status:** documented supplementary event source; no downloader or text model implemented.

## Storage and rights decisions

Suggested local layout is immutable raw bytes, normalized facts partitioned by source/vintage, and separate feature snapshots keyed to decision time. Every acquisition manifest should include source URL, retrieved time, original release evidence, byte count, SHA-256, parser version, and rights notes. Retry only transient failures; honor access restrictions and bound downloads.

Only the two sample downloads have measured sizes and hashes here. A complete free, survivorship-free, corporate-action-corrected global equity panel was not established. Government/public access and “free to download” do not constitute a universal license for redistribution of every underlying record or linked news article. Review each source’s applicable terms before distributing data or building a public product. No WRDS, paid connector, or credential-based service was accessed.
