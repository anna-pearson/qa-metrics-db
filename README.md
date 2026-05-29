# QA Metrics Dashboard Database

A PostgreSQL database modeling test execution data from a real [Playwright test suite](https://github.com/anna-pearson/playwright-test-suite) (342 tests, 6 spec files, 4 browser projects). Includes 80,000+ test result rows, defect tracking, flaky test analysis, and 15 analytical SQL queries that answer business questions a QA engineer or engineering manager would ask.

## Entity-Relationship Diagram

```mermaid
erDiagram
    browsers {
        int id PK
        varchar name UK
        varchar engine
        varchar device
    }

    test_suites {
        int id PK
        varchar file_name UK
        text description
        timestamp created_at
    }

    test_cases {
        int id PK
        int suite_id FK
        varchar title
        varchar describe_path
        varchar category
        varchar[] tags
        boolean is_active
        timestamp created_at
    }

    test_runs {
        int id PK
        int run_number
        varchar branch
        char commit_sha
        varchar commit_message
        int commit_size
        varchar trigger_type
        timestamp started_at
        timestamp finished_at
        varchar overall_status
        int total_tests
        int worker_count
    }

    ci_jobs {
        int id PK
        int run_id FK
        varchar job_name
        varchar job_type
        varchar status
        timestamp started_at
        timestamp finished_at
    }

    test_results {
        int id PK
        int run_id FK
        int test_case_id FK
        int browser_id FK
        varchar status
        int duration_ms
        int retry_count
        text error_message
        varchar skip_reason
        timestamp executed_at
    }

    defects {
        int id PK
        varchar defect_key UK
        varchar title
        varchar severity
        varchar priority
        varchar status
        varchar component
        varchar found_in
        varchar reporter
        timestamp created_at
        timestamp resolved_at
    }

    defect_test_links {
        int defect_id PK,FK
        int test_case_id PK,FK
        int first_seen_run FK
    }

    flaky_snapshots {
        int id PK
        int test_case_id FK
        date snapshot_date
        int total_runs
        int pass_count
        int fail_count
        int flaky_count
        numeric flakiness_score
    }

    test_suites ||--o{ test_cases : contains
    test_cases ||--o{ test_results : produces
    test_runs ||--o{ test_results : includes
    browsers ||--o{ test_results : "run on"
    test_runs ||--o{ ci_jobs : triggers
    defects ||--o{ defect_test_links : linked
    test_cases ||--o{ defect_test_links : linked
    test_runs ||--o{ defect_test_links : "first seen"
    test_cases ||--o{ flaky_snapshots : tracked
```

## Quick Start

```bash
# Start PostgreSQL
docker compose up -d

# Connect
psql -h localhost -U qa_engineer -d qa_metrics
# Password: metrics123

# Run a query
psql -h localhost -U qa_engineer -d qa_metrics -f sql/queries/01-pass-rate-trend.sql
```

## Schema Overview

| Table | Rows | Description |
|-------|------|-------------|
| `browsers` | 5 | Browser/project configs (api, chromium, firefox, webkit, mobile) |
| `test_suites` | 6 | Test spec files (api, dj-player, security, mobile, network, sauce-demo) |
| `test_cases` | 342 | Individual test definitions with titles, categories, tags |
| `test_runs` | 180 | CI pipeline executions over 6 months |
| `ci_jobs` | 549 | Individual CI jobs (Playwright, k6 load, Docker, flaky detection) |
| `test_results` | 80,467 | Per-test/per-browser/per-run outcomes |
| `defects` | 35 | Bug reports with severity, priority, resolution tracking |
| `defect_test_links` | 77 | Many-to-many: which tests caught which defects |
| `flaky_snapshots` | 1,050 | Daily flakiness scores for monitored tests |

## Analytical Queries

Each query lives in `sql/queries/` with a header comment explaining the business question and SQL features used.

| # | File | Business Question | SQL Features |
|---|------|-------------------|-------------|
| 01 | `01-pass-rate-trend.sql` | What is our daily pass rate over the last 30 days? | CTE, DATE_TRUNC, FILTER, window function (7-day moving average) |
| 02 | `02-flakiest-tests.sql` | Which tests are the most unreliable? | CTE, CASE, conditional aggregation, HAVING |
| 03 | `03-mttr-by-severity.sql` | How long does it take to fix bugs by severity? | AVG + EXTRACT(epoch), CASE ordering, FILTER |
| 04 | `04-failure-density-by-category.sql` | Which test categories have the highest failure rate? | CTE, conditional aggregation, ROUND |
| 05 | `05-execution-time-by-browser.sql` | How does execution time compare across browsers? | Window function (rolling AVG with PARTITION BY), PERCENTILE_CONT |
| 06 | `06-defect-escape-rate.sql` | What percentage of bugs escape to production? | CASE bucketing, COUNT + FILTER, SUM OVER |
| 07 | `07-slowest-describe-blocks.sql` | Which test groups are slowest? | PERCENTILE_CONT (P95), SUM, GROUP BY |
| 08 | `08-commit-size-vs-failures.sql` | Do larger commits cause more test failures? | CTE, NTILE quartiles, correlation analysis |
| 09 | `09-top-skip-reasons.sql` | Why are tests being skipped? | COALESCE, COUNT DISTINCT, STRING_AGG |
| 10 | `10-rolling-flakiness-score.sql` | How does flakiness change over time per test? | Window function (ROWS BETWEEN), DATE filtering |
| 11 | `11-coverage-gap-analysis.sql` | Which areas need more test coverage? | LEFT JOIN, COALESCE, ratio calculation |
| 12 | `12-ci-pipeline-efficiency.sql` | What's the CI run duration trend and failure rate? | CTE, DATE_TRUNC, window function |
| 13 | `13-test-suite-growth.sql` | How has the test suite grown over time? | Cumulative SUM window function, STRING_AGG |
| 14 | `14-browser-specific-failures.sql` | Which tests fail only on specific browsers? | Subquery, ARRAY_AGG, HAVING, FILTER |
| 15 | `15-flaky-resolution-time.sql` | How long does it take to fix a flaky test? | LAG window function, date arithmetic, state detection |

## Seed Data

The seed data is generated by `scripts/generate_seed.py` and models the real test suite at [playwright-test-suite](https://github.com/anna-pearson/playwright-test-suite):

- **Test case titles** are extracted from the actual spec files, not randomized
- **Browser exclusions** mirror the real `playwright.config.ts` (API tests run only in the `api` project, mobile tests only in `mobile`, etc.)
- **Result distribution** matches real-world patterns (~92% pass, ~3% fail, ~3% skip, ~2% flaky)
- **Duration ranges** are category-specific (API: 5-50ms, E2E: 200-2000ms, Performance: 1-5s)
- **Skip reasons** use the actual reasons from the suite ("Volume controls are hidden on mobile", "Paint Timing API is Chromium-only")

### Regenerating Seed Data

```bash
pip install -r scripts/requirements.txt
python scripts/generate_seed.py
# Restart PostgreSQL to reload
docker compose down -v && docker compose up -d
```

## Built With

- PostgreSQL 16
- Python 3
- Docker
