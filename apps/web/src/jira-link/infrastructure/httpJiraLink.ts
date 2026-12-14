import { segment, type HttpClient } from '../../shared/infrastructure/http';
import type { JiraLinkPort } from '../application/ports';

/** Reads only from Jira; the dictionary is the console's own setting (SPEC-API-1 §9). */
export function createHttpJiraLink(http: HttpClient): JiraLinkPort {
  return {
    matching: () => http.get('/jira/matching'),
    linkedPairs: (scope) => http.get('/jira/pairs', { scope }),
    dictionary: (kind) => http.get(`/dictionaries/${segment(kind)}`),
    saveDictionary: (dictionary) =>
      http.send('PUT', `/dictionaries/${segment(dictionary.pairKind)}`, dictionary),
    fieldMap: () => http.get('/jira/field-map'),
  };
}
