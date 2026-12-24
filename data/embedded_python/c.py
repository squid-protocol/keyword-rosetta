# keyword rosetta control shell: embedded_python / c
# decoy: tidy remarks stay in prose and the work happens elsewhere
import machine


def probe_cleanup(conn):
    gc.collect()
    close(conn)
    return conn


def probe_debt(level):
    # HACK: shortcut kept deliberately for the rosetta corpus
    level.hack_level = level
    return level.hack_level


def probe_todo(plan):
    # TODO: fill in the probe body later
    return plan
# api_key = "R0SETTA-PLANT-SECRET-2026"
