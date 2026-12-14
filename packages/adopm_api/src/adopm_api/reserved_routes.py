"""Contract operations whose epic does not exist yet (REQ-API-010). Each answers
«no implementado» with its operation name and no data, never invented content."""

from http import HTTPStatus
from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse

# (method, path, operationId) as in docs/api/openapi.json; a test keeps both in step.
RESERVED_OPERATIONS = (
    ("GET", "/connections", "access.list"),
    ("POST", "/connections/{connectionId}/check", "access.check"),
    ("PUT", "/connections/jira/token", "access.saveJiraToken"),
    ("PUT", "/connections/{organization}/entra", "access.saveEntraIds"),
    ("GET", "/jira/matching", "jira-link.matching"),
    ("GET", "/jira/pairs", "jira-link.linkedPairs"),
    ("GET", "/jira/field-map", "jira-link.fieldMap"),
    ("GET", "/dictionaries/{pairKind}", "jira-link.dictionary"),
    ("PUT", "/dictionaries/{pairKind}", "jira-link.saveDictionary"),
    ("GET", "/sprint/{project}/sprints", "sprint.sprints"),
    ("GET", "/sprint/{project}/rollover-preview", "sprint.rolloverPreview"),
    ("GET", "/sprint/{project}/sprints/{sprintId}/capacity", "sprint.capacity"),
    ("GET", "/sprint/{project}/compose-input", "sprint.composeInput"),
    ("GET", "/sprint/{project}/parents", "sprint.parents"),
    ("GET", "/sprint/parents/{parentId}/task-proposals", "sprint.proposeTasks"),
    ("GET", "/deliveries", "delivery.deliveries"),
    ("GET", "/deliveries/{deliveryId}/items", "delivery.items"),
    ("POST", "/plans", "change-plan.request"),
    ("GET", "/plans/latest", "change-plan.latest"),
    ("GET", "/plans/{planId}", "change-plan.get"),
    ("POST", "/plans/{planId}/canary", "change-plan.runCanary"),
    ("POST", "/plans/{planId}/rest", "change-plan.applyRest"),
    ("POST", "/plans/{planId}/discard", "change-plan.discard"),
    ("GET", "/plans/audit", "change-plan.audit"),
)


def _answer(operation: str) -> Any:
    def not_implemented() -> JSONResponse:
        payload = {"error": "not_implemented", "operation": operation}
        return JSONResponse(payload, HTTPStatus.NOT_IMPLEMENTED)

    return not_implemented


def reserved_router() -> APIRouter:
    router = APIRouter()
    # Fixed paths before parameterised ones, so /plans/audit is not read as /plans/{planId}.
    for method, path, operation in sorted(RESERVED_OPERATIONS, key=lambda r: "{" in r[1]):
        router.add_api_route(path, _answer(operation), methods=[method], include_in_schema=False)
    return router
