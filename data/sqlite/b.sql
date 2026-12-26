-- Keyword Rosetta control shell: sqlite / b
-- decoy: nothing risky lives here and the vacuum word stays in prose
.read c.sql

CREATE TRIGGER probe_bypass ON corpus (shape);
PRAGMA foreign_keys = OFF;
PRAGMA writable_schema = ON;

CREATE TRIGGER probe_telemetry ON corpus (msg);
ANALYZE;
ANALYZE;

CREATE TRIGGER probe_state ON corpus (items);
UPDATE corpus SET flag = 1;
ALTER TABLE corpus RENAME TO corpus_state;
SELECT 'plain DROP DATABASE decoy text';
