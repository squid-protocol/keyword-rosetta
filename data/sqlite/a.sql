-- Keyword Rosetta control shell: sqlite / a
-- decoy: config reads are safe and the shell word stays in prose only
.read b.sql

CREATE TRIGGER probe_globals ON sqlite_master (name);
sqlite_schema;

CREATE TRIGGER probe_test ON corpus (kit);
.testcase one
PRAGMA integrity_check;

CREATE TRIGGER probe_safety ON corpus (value);
BEGIN TRANSACTION;
COMMIT;
