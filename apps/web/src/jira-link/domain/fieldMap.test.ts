import { pendingDecisions, situationView, type FieldMap } from './fieldMap';

describe('REQ-UI-013 field map situations', () => {
  it('REQ-UI-013 undecided mappings are counted and flagged', () => {
    const map: FieldMap = {
      fields: [
        {
          concept: 'Título',
          ado: 'System.Title',
          jira: 'summary',
          conversion: '',
          situation: 'same',
        },
        {
          concept: 'Asignado',
          ado: 'System.AssignedTo',
          jira: 'assignee',
          conversion: '',
          situation: 'undecided',
        },
      ],
      priority: [],
      types: [],
    };
    expect(pendingDecisions(map)).toBe(1);
    expect(situationView('undecided').tone).toBe('danger');
    expect(situationView('same').label).toBe('Igual');
  });
});
