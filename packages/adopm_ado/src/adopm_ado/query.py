"""WIQL query builder for the supported subset (SPEC-STORE-1, REQ-STO-008).

The subset is the one the simulator accepts (REQ-SIM-003): `[Field] = 'value'` conditions joined
by AND on iteration, state, type and assignee. Supuesto: one value per filter (no IN lists),
because the subset has equality only; a value with a quote is rejected, not escaped, so a value
can never add a condition."""

from collections.abc import Mapping

FIELDS = {
    "iteration": "System.IterationPath",
    "state": "System.State",
    "type": "System.WorkItemType",
    "assignee": "System.AssignedTo",
}
SELECT = "SELECT [System.Id] FROM WorkItems WHERE "


class QueryRejectedError(ValueError):
    """The filter is outside the supported subset; nothing was sent."""


def build_query(filters: Mapping[str, str]) -> str:
    unknown = sorted(set(filters) - set(FIELDS))
    if unknown or not filters:
        raise QueryRejectedError(f"filters outside {sorted(FIELDS)}: {unknown or 'none given'}")
    conditions = []
    for name, field in FIELDS.items():
        if name in filters:
            if "'" in filters[name]:
                raise QueryRejectedError(f"the value of {name} may not contain a quote")
            conditions.append(f"[{field}] = '{filters[name]}'")
    return SELECT + " AND ".join(conditions)
