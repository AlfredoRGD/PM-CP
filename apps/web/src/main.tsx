import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { createBrowserRouter } from 'react-router';
import { App } from './app/App';
import { createDemoServices, scenarioFromUrl } from './app/demoServices';
import { routes } from './app/routes';
import './shared/ui/tokens.css';
import './shared/ui/app.css';

// Composition root. Until the local API exists (backend epics), the console runs on demo adapters.
const scenario = scenarioFromUrl(window.location.search);
const services = createDemoServices(scenario);
const router = createBrowserRouter(routes);
const root = document.getElementById('root');
if (root === null) throw new Error('Missing #root element');

createRoot(root).render(
  <StrictMode>
    <App
      services={services}
      mode={{ demo: true, scenario: scenario.scenario, unknownScenario: scenario.unknownScenario }}
      router={router}
    />
  </StrictMode>,
);
