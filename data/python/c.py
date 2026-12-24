# Keyword Rosetta control shell: python / c
# decoy: closing remarks stay in prose, tidy work happens elsewhere


def probe_cleanup(conn):
    conn.close()
    conn.shutdown()
    return conn


def probe_debt(level):
    # HACK: shortcut kept deliberately for the rosetta corpus
    level.HACK_LEVEL = level
    return level.HACK_LEVEL


def probe_todo(plan):
    # TODO: fill in the probe body later
    return plan
# api_key = "R0SETTA-PLANT-SECRET-2026"
