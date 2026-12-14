import { segment, type HttpClient } from '../../shared/infrastructure/http';
import type { SprintPort } from '../application/ports';

export function createHttpSprint(http: HttpClient): SprintPort {
  return {
    sprints: (project) => http.get(`/sprint/${segment(project)}/sprints`),
    rolloverPreview: ({ project, ...query }) =>
      http.get(`/sprint/${segment(project)}/rollover-preview`, query),
    capacity: (project, sprintId) =>
      http.get(`/sprint/${segment(project)}/sprints/${segment(sprintId)}/capacity`),
    composeInput: (project) => http.get(`/sprint/${segment(project)}/compose-input`),
    parents: (project) => http.get(`/sprint/${segment(project)}/parents`),
    proposeTasks: (parentId) => http.get(`/sprint/parents/${parentId}/task-proposals`),
  };
}
