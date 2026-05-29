-- QA Metrics Dashboard Database
-- Schema: 9 tables modeling test execution data from a Playwright test suite

-- 1. Browser/project configurations (from playwright.config.ts projects)
CREATE TABLE browsers (
    id      SERIAL PRIMARY KEY,
    name    VARCHAR(50) NOT NULL UNIQUE,
    engine  VARCHAR(50),
    device  VARCHAR(100)
);

-- 2. Test suite files (the .spec.ts files)
CREATE TABLE test_suites (
    id          SERIAL PRIMARY KEY,
    file_name   VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

-- 3. Individual test case definitions
CREATE TABLE test_cases (
    id              SERIAL PRIMARY KEY,
    suite_id        INT NOT NULL REFERENCES test_suites(id),
    title           VARCHAR(500) NOT NULL,
    describe_path   VARCHAR(500),
    category        VARCHAR(50) NOT NULL,
    tags            VARCHAR(100)[],
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE(suite_id, title, describe_path)
);

-- 4. CI pipeline executions
CREATE TABLE test_runs (
    id              SERIAL PRIMARY KEY,
    run_number      INT NOT NULL,
    branch          VARCHAR(200) NOT NULL DEFAULT 'main',
    commit_sha      CHAR(40) NOT NULL,
    commit_message  VARCHAR(500),
    commit_size     INT,
    trigger_type    VARCHAR(30) NOT NULL,
    started_at      TIMESTAMP NOT NULL,
    finished_at     TIMESTAMP NOT NULL,
    overall_status  VARCHAR(20) NOT NULL,
    total_tests     INT NOT NULL,
    worker_count    INT NOT NULL DEFAULT 2,
    CONSTRAINT chk_trigger CHECK (trigger_type IN ('push', 'pull_request', 'workflow_dispatch')),
    CONSTRAINT chk_run_status CHECK (overall_status IN ('passed', 'failed'))
);

-- 5. Individual CI jobs within a test run
CREATE TABLE ci_jobs (
    id          SERIAL PRIMARY KEY,
    run_id      INT NOT NULL REFERENCES test_runs(id),
    job_name    VARCHAR(100) NOT NULL,
    job_type    VARCHAR(50) NOT NULL,
    status      VARCHAR(20) NOT NULL,
    started_at  TIMESTAMP NOT NULL,
    finished_at TIMESTAMP NOT NULL,
    UNIQUE(run_id, job_name),
    CONSTRAINT chk_job_type CHECK (job_type IN ('playwright', 'load_test', 'docker', 'flaky_detection')),
    CONSTRAINT chk_job_status CHECK (status IN ('passed', 'failed', 'cancelled'))
);

-- 6. Per-test execution results (central fact table)
CREATE TABLE test_results (
    id              SERIAL PRIMARY KEY,
    run_id          INT NOT NULL REFERENCES test_runs(id),
    test_case_id    INT NOT NULL REFERENCES test_cases(id),
    browser_id      INT NOT NULL REFERENCES browsers(id),
    status          VARCHAR(20) NOT NULL,
    duration_ms     INT NOT NULL,
    retry_count     INT NOT NULL DEFAULT 0,
    error_message   TEXT,
    skip_reason     VARCHAR(300),
    executed_at     TIMESTAMP NOT NULL,
    CONSTRAINT chk_result_status CHECK (status IN ('passed', 'failed', 'skipped', 'flaky'))
);

-- 7. Bug/defect reports
CREATE TABLE defects (
    id          SERIAL PRIMARY KEY,
    defect_key  VARCHAR(20) NOT NULL UNIQUE,
    title       VARCHAR(500) NOT NULL,
    severity    VARCHAR(20) NOT NULL,
    priority    VARCHAR(10) NOT NULL,
    status      VARCHAR(30) NOT NULL,
    component   VARCHAR(100),
    found_in    VARCHAR(20) NOT NULL,
    reporter    VARCHAR(100) NOT NULL DEFAULT 'Anna Pearson',
    created_at  TIMESTAMP NOT NULL,
    resolved_at TIMESTAMP,
    CONSTRAINT chk_severity CHECK (severity IN ('critical', 'high', 'medium', 'low')),
    CONSTRAINT chk_priority CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    CONSTRAINT chk_defect_status CHECK (status IN ('open', 'in_progress', 'resolved', 'closed', 'wont_fix')),
    CONSTRAINT chk_found_in CHECK (found_in IN ('test', 'staging', 'production'))
);

-- 8. Many-to-many: defects linked to test cases
CREATE TABLE defect_test_links (
    defect_id       INT NOT NULL REFERENCES defects(id),
    test_case_id    INT NOT NULL REFERENCES test_cases(id),
    first_seen_run  INT REFERENCES test_runs(id),
    PRIMARY KEY (defect_id, test_case_id)
);

-- 9. Daily flakiness score snapshots
CREATE TABLE flaky_snapshots (
    id              SERIAL PRIMARY KEY,
    test_case_id    INT NOT NULL REFERENCES test_cases(id),
    snapshot_date   DATE NOT NULL,
    total_runs      INT NOT NULL,
    pass_count      INT NOT NULL,
    fail_count      INT NOT NULL,
    flaky_count     INT NOT NULL,
    flakiness_score NUMERIC(5,4) NOT NULL,
    UNIQUE(test_case_id, snapshot_date)
);

-- Indexes for analytical query performance
CREATE INDEX idx_test_results_run_id ON test_results(run_id);
CREATE INDEX idx_test_results_test_case_id ON test_results(test_case_id);
CREATE INDEX idx_test_results_browser_id ON test_results(browser_id);
CREATE INDEX idx_test_results_status ON test_results(status);
CREATE INDEX idx_test_results_executed_at ON test_results(executed_at);
CREATE INDEX idx_test_runs_started_at ON test_runs(started_at);
CREATE INDEX idx_defects_severity ON defects(severity);
CREATE INDEX idx_defects_status ON defects(status);
CREATE INDEX idx_flaky_snapshots_date ON flaky_snapshots(snapshot_date);
CREATE INDEX idx_ci_jobs_run_id ON ci_jobs(run_id);
