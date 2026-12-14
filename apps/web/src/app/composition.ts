import type { AppMode } from '../shared/ui/AppMode';
import { createDemoServices, scenarioFromUrl } from './demoServices';
import { createHttpServices } from './httpServices';
import type { Services } from './services';

/**
 * With an API URL every port talks to the local API and the demo notice is off; nothing falls
 * back to example data (REQ-API-005). Without it the console runs on demo adapters.
 */
export function chooseServices(
  apiUrl: string | undefined,
  search: string,
  options: { fetchFn?: typeof fetch; simulator?: boolean } = {},
): { services: Services; mode: AppMode } {
  if (apiUrl !== undefined && apiUrl !== '') {
    return {
      services: createHttpServices(apiUrl, options.fetchFn),
      mode: { demo: false, simulator: options.simulator ?? false },
    };
  }
  const scenario = scenarioFromUrl(search);
  return {
    services: createDemoServices(scenario),
    mode: { demo: true, scenario: scenario.scenario, unknownScenario: scenario.unknownScenario },
  };
}
