"""Project list (REQ-API-009), in the shape of the console's portfolio port."""

from collections.abc import Callable
from dataclasses import asdict
from http import HTTPStatus
from typing import Any

from adopm_core.projects import Project, ProjectReader, ProjectsUnavailableError
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from adopm_api.sessions import SessionStore, bearer_token


def _camel(project: Project) -> dict[str, Any]:
    raw = asdict(project)
    jira = raw["jira"]
    return {
        "id": raw["id"],
        "name": raw["name"],
        "description": raw["description"],
        "organization": raw["organization"],
        "currentSprint": raw["current_sprint"],
        "capacityHours": raw["capacity_hours"],
        "estimatedHours": raw["estimated_hours"],
        "jira": {"name": jira["name"], "unpairedItems": jira["unpaired_items"]} if jira else None,
    }


def projects_router(
    store: SessionStore, reader_for: Callable[[str | None], ProjectReader]
) -> APIRouter:
    """`reader_for` builds a reader from the read token the session got at sign-in."""
    router = APIRouter()

    @router.get("/portfolio/projects")
    def list_projects(request: Request) -> Any:
        session = bearer_token(request.headers.get("authorization", "")) or ""
        try:
            reader = reader_for(store.source_token(session))
            return [_camel(project) for project in reader.list_projects()]
        except ProjectsUnavailableError:
            return JSONResponse({"error": "projects_unavailable"}, HTTPStatus.BAD_GATEWAY)

    return router
