"""REQ-API-009: the core models a project in the shape of the portfolio port and exposes a
read port that fails explicitly instead of answering an empty list."""

import dataclasses

from adopm_core.projects import JiraCounterpart, Project, ProjectReader, ProjectsUnavailableError


def make_project(jira: JiraCounterpart | None = None) -> Project:
    return Project(
        id="proj-1",
        name="Proyecto 1 (ejemplo)",
        description="Proyecto ficticio",
        organization="org-a-ejemplo",
        current_sprint="Sprint 1 (ejemplo)",
        capacity_hours=40,
        estimated_hours=32,
        jira=jira,
    )


def test_REQ_API_009_project_carries_the_portfolio_port_fields() -> None:
    names = [f.name for f in dataclasses.fields(Project)]
    assert names == [
        "id",
        "name",
        "description",
        "organization",
        "current_sprint",
        "capacity_hours",
        "estimated_hours",
        "jira",
    ]


def test_REQ_API_009_project_is_immutable_and_jira_is_optional() -> None:
    project = make_project()
    assert project.jira is None
    assert hash(project) == hash(make_project())


def test_REQ_API_009_jira_counterpart_has_name_and_unpaired_items() -> None:
    project = make_project(JiraCounterpart(name="Rambla (ejemplo)", unpaired_items=2))
    assert project.jira == JiraCounterpart(name="Rambla (ejemplo)", unpaired_items=2)


def test_REQ_API_009_reader_port_is_satisfied_structurally() -> None:
    class Fake:
        def list_projects(self) -> tuple[Project, ...]:
            return (make_project(),)

    reader: ProjectReader = Fake()
    assert reader.list_projects() == (make_project(),)


def test_REQ_API_009_unavailable_error_is_explicit() -> None:
    assert issubclass(ProjectsUnavailableError, Exception)
    assert not issubclass(ProjectsUnavailableError, LookupError)
