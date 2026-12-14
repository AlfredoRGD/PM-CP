import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { createBrowserRouter } from 'react-router';
import { App } from './app/App';
import { chooseServices } from './app/composition';
import { routes } from './app/routes';
import './shared/ui/tokens.css';
import './shared/ui/app.css';

// Composition root: VITE_API_URL selects the local API; without it, demo adapters.
const { services, mode } = chooseServices(import.meta.env.VITE_API_URL, window.location.search, {
  simulator: import.meta.env.VITE_SIMULATOR === '1',
});
const router = createBrowserRouter(routes);
const root = document.getElementById('root');
if (root === null) throw new Error('Missing #root element');

createRoot(root).render(
  <StrictMode>
    <App services={services} mode={mode} router={router} />
  </StrictMode>,
);
