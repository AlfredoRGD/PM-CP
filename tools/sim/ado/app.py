"""Azure DevOps simulator: base server, health route and the feature routes (SPEC-SIM-1)."""

from tools.sim.ado import create, items, iterations, metadata, pullrequests, query, update
from tools.sim.ado.state import AdoState
from tools.sim.common import SimServer, health


def create_ado_server() -> SimServer:
    server = SimServer()
    state = AdoState()
    server.route("GET", r"/health", health)
    metadata.register(server, state)
    query.register(server, state)
    items.register(server, state)
    iterations.register(server, state)
    pullrequests.register(server, state)
    update.register(server, state)
    create.register(server, state)
    return server
