import { unless, type Contract } from '../../shared/application/contract';
import type { PairKind } from '../domain/dictionary';
import type { JiraLinkPort } from './ports';

// Typed against the port, so a new port operation must be listed here; anything else could write to Jira.
const PORT_OPERATIONS: Record<keyof JiraLinkPort, true> = {
  matching: true,
  linkedPairs: true,
  dictionary: true,
  saveDictionary: true,
  fieldMap: true,
};
const KIND: PairKind = 'bug-bug';

/** REQ-API-001: what any JiraLinkPort adapter must guarantee. Jira is read-only (Art. VII). */
export const JIRA_LINK_CONTRACT: Contract<JiraLinkPort> = {
  'the adapter offers no operation beyond the port': async (port) =>
    Object.keys(port)
      .filter((key) => !(key in PORT_OPERATIONS))
      .map((key) => `unexpected operation ${key}`),
  'each proposal pairs a Jira issue with one Azure DevOps item': async (port) => {
    const { proposals } = await port.matching();
    const keys = new Set(proposals.map((p) => p.jira.key));
    const ids = new Set(proposals.map((p) => p.ado.id));
    return [
      ...unless(keys.size === proposals.length, 'a Jira issue is proposed twice'),
      ...unless(ids.size === proposals.length, 'an Azure DevOps item is proposed twice'),
    ];
  },
  'current-sprint pairs are a subset of all open pairs': async (port) => {
    const all = new Set((await port.linkedPairs('all-open')).map((p) => p.adoId));
    const current = await port.linkedPairs('current-sprint');
    return current.filter((p) => !all.has(p.adoId)).map((p) => `${p.adoId} missing in all-open`);
  },
  'a saved dictionary is read back unchanged': async (port) => {
    const original = await port.dictionary(KIND);
    const saved = await port.saveDictionary(original);
    const read = await port.dictionary(KIND);
    return [
      ...unless(saved.pairKind === KIND, 'saved a different pair kind'),
      ...unless(JSON.stringify(read) === JSON.stringify(original), 'dictionary changed on save'),
    ];
  },
};
