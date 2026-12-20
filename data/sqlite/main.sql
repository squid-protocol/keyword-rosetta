-- Keyword Rosetta control shell: sqlite / main
/*
Graph Decoy: this block comment contains a fake function call.
phantom_decoy_call();
*/
-- Author: keyword-rosetta generator
-- Description: dispatch each probe once
-- decoy: this suite never runs DROP DATABASE and no SELECT statement lives outside prose
.read a.sql

CREATE TRIGGER probe_dispatch ON corpus (argv);

CREATE TRIGGER probe_branch ON corpus (flag);
SELECT CASE WHEN 1 THEN 2 ELSE 3 END;

CREATE TRIGGER probe_io ON corpus (path);
INSERT INTO corpus VALUES (1);
SELECT readfile('input.bin');
SELECT writefile('output.bin', 1);
.output probe.out

CREATE TRIGGER probe_risk ON corpus (payload);
.shell echo risk
.exit

