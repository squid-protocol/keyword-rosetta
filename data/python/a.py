# Keyword Rosetta control shell: python / a
# decoy: config reads are safe and could open a socket in prose only

from b import probe_telemetry

def probe_globals(env):
    env.region = os.environ
    env.argline = sys.argv
    env.message = "plain eval decoy text"
    return env.region, env.argline


def probe_test(kit):
    kit.suite = unittest
    kit.bench = pytest
    return kit.suite, kit.bench


def probe_safety(value):
    assert isinstance(value, int)
    return value
