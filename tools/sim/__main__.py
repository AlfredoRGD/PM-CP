"""One command starts the three simulators (SPEC-SIM-1, REQ-SIM-016): `pnpm sim`.

Azure DevOps, Jira and the token issuer listen on fixed local ports; an optional scenario name
loads one of the named scenarios into both servers."""

import argparse
import sys
import threading

from tools.sim.ado.app import create_ado_server
from tools.sim.common import SimServer
from tools.sim.jira.app import create_jira_server
from tools.sim.scenarios import SCENARIOS, use_scenario
from tools.sim.tokens.app import create_token_server
from tools.sim.tokens.registry import TokenRegistry

ADO_PORT = 8101
JIRA_PORT = 8102
TOKENS_PORT = 8103


def start_all(
    scenario: str | None = None, ports: tuple[int, int, int] = (ADO_PORT, JIRA_PORT, TOKENS_PORT)
) -> dict[str, tuple[SimServer, int]]:
    """Start the three servers; port 0 picks free ports. Returns name -> (server, port)."""
    registry = TokenRegistry()
    if scenario:
        with use_scenario(scenario):
            ado, jira = create_ado_server(registry), create_jira_server()
    else:
        ado, jira = create_ado_server(registry), create_jira_server()
    tokens = create_token_server(registry)
    return {
        "ado": (ado, ado.start(ports[0])),
        "jira": (jira, jira.start(ports[1])),
        "tokens": (tokens, tokens.start(ports[2])),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Start the Azure DevOps, Jira and token simulators"
    )
    parser.add_argument("--scenario", choices=sorted(SCENARIOS))
    servers = start_all(parser.parse_args().scenario)
    for name, (_, port) in servers.items():
        sys.stdout.write(f"{name}: http://127.0.0.1:{port}\n")
    threading.Event().wait()


if __name__ == "__main__":
    main()
