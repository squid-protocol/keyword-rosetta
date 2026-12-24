# keyword rosetta control shell: embedded_python / main
/*
Graph Decoy: this block comment contains a fake function call.
phantom_decoy_call();
*/
# decoy: this suite never calls machine.reset and no while loop runs outside prose

__author__: str = ""
__author__ = "keyword-rosetta generator"

import machine
import a


def entry(argv):
    """Dispatch each probe once."""
    probe_branch(argv)
    probe_io(argv)
    probe_risk(argv)
    return 0


def probe_branch(flag):
    if flag:
        flag.marker = 1
    elif flag == 0:
        flag.marker = 2
    else:
        flag.marker = 3
    return flag.marker


def probe_io(route):
    route.reader = Pin
    route.bus = I2C
    route.port = UART
    return route


def probe_risk(payload):
    machine.reset()
    machine.deepsleep()
    return payload

