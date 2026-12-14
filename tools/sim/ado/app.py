"""Azure DevOps simulator: base server, health route and the feature routes (SPEC-SIM-1)."""

from tools.sim.ado import create, items, iterations, metadata, pullrequests, query, update
from tools.sim.ado.state import AdoState
from tools.sim.common import SimServer, health
from tools.sim.tokens.registry import TokenRegistry, token_guard


def create_ado_server(tokens: TokenRegistry | None = None) -> SimServer:
    """With a token registry, every request needs a token and changes need a write token."""
    server = SimServer()
    if tokens:
        server.set_guard(token_guard(tokens))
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
