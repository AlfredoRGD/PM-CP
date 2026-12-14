import { unless, type Contract } from '../../shared/application/contract';
import type { ProjectKey, SprintPort } from './ports';

const PROJECT: ProjectKey = 'operations';

/** REQ-API-001: what any SprintPort adapter must guarantee. */
export const SPRINT_CONTRACT: Contract<SprintPort> = {
  'sprints and open states come from the project': async (port) => {
    const s = await port.sprints(PROJECT);
    return [
      ...unless(s.current.id !== s.next.id, 'current and next sprint are the same'),
      ...unless(s.current.workingDays > 0 && s.next.workingDays > 0, 'a sprint has no days'),
      ...s.openStates.filter((x) => !s.states.includes(x)).map((x) => `${x} is not a state`),
    ];
  },
  'carrying no state moves nothing': async (port) => {
    const s = await port.sprints(PROJECT);
    const preview = await port.rolloverPreview({
      project: PROJECT,
      mode: 'rollover',
      sourceSprintId: s.current.id,
      carryStates: [],
      exceptions: [],
    });
    return preview.byType.filter((r) => r.move !== 0).map((r) => `${r.type} moves ${r.move}`);
  },
  'capacity figures are non-negative': async (port) => {
    const s = await port.sprints(PROJECT);
    const team = await port.capacity(PROJECT, s.next.id);
    return [
      ...unless(team.sprint.id === s.next.id, 'capacity for another sprint'),
      ...team.people
        .filter((p) => p.daysOff < 0 || p.hoursPerDay < 0 || p.assignedHours < 0)
        .map((p) => `${p.person} has negative figures`),
    ];
  },
  'composition candidates have unique ids and non-negative estimates': async (port) => {
    const { candidates } = await port.composeInput(PROJECT);
    return [
      ...unless(new Set(candidates.map((c) => c.id)).size === candidates.length, 'duplicate ids'),
      ...candidates.filter((c) => c.estimateHours < 0).map((c) => `${c.id} negative estimate`),
    ];
  },
};
