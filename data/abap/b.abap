* Keyword Rosetta control shell: abap / b
* decoy: nothing risky lives here and the TRY keyword stays in prose
INCLUDE c.

FORM probe_bypass CHANGING cv_shape.
  UNASSIGNED.
  UNASSIGNED.
ENDFORM.

FORM probe_telemetry CHANGING cv_msg.
  CALL FUNCTION 'BAL_LOG_MSG_ADD'.
  CALL FUNCTION 'BAL_LOG_EXCEPTION_ADD'.
ENDFORM.

FORM probe_state CHANGING cv_items.
  MOVE 1 TO cv_items.
  lv_note = 'PLAIN TRUNCATE DECOY TEXT'.
ENDFORM.
