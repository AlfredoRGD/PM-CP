"""Azure DevOps simulator: base server with a health route (SPEC-SIM-1, REQ-SIM-001)."""

from tools.sim.common import SimServer, health


def create_ado_server() -> SimServer:
    server = SimServer()
    server.route("GET", r"/health", health)
    return server
