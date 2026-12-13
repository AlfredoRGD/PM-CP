import type { RouteObject } from 'react-router';
import { ConnectionsPage } from '../access/ui/ConnectionsPage';
import { LoginPage } from '../access/ui/LoginPage';
import { RequireSession } from '../access/ui/RequireSession';
import { PlansPage } from '../change-plan/ui/PlansPage';
import { DeliveryPage } from '../delivery/ui/DeliveryPage';
import { CoherencePage } from '../jira-link/ui/CoherencePage';
import { DictionaryPage } from '../jira-link/ui/DictionaryPage';
import { FieldMapPage } from '../jira-link/ui/FieldMapPage';
import { MatchingPage } from '../jira-link/ui/MatchingPage';
import { HomePage } from '../portfolio/ui/HomePage';
import { AppShell } from '../shared/ui/AppShell';
import { ROUTES } from '../shared/ui/routes';
import { CapacityPage } from '../sprint/ui/CapacityPage';
import { ComposeSprintPage } from '../sprint/ui/ComposeSprintPage';
import { GenerateSprintPage } from '../sprint/ui/GenerateSprintPage';
import { NewTasksPage } from '../sprint/ui/NewTasksPage';

export const routes: RouteObject[] = [
  { path: ROUTES.login, element: <LoginPage /> },
  {
    element: (
      <RequireSession>
        <AppShell />
      </RequireSession>
    ),
    children: [
      { path: ROUTES.home, element: <HomePage /> },
      { path: ROUTES.connections, element: <ConnectionsPage /> },
      { path: ROUTES.matching, element: <MatchingPage /> },
      { path: ROUTES.stateCoherence, element: <CoherencePage /> },
      { path: ROUTES.stateDictionary, element: <DictionaryPage /> },
      { path: ROUTES.fieldMap, element: <FieldMapPage /> },
      { path: ROUTES.sprintGenerate, element: <GenerateSprintPage /> },
      { path: ROUTES.capacity, element: <CapacityPage /> },
      { path: ROUTES.sprintCompose, element: <ComposeSprintPage /> },
      { path: ROUTES.newTasks, element: <NewTasksPage /> },
      { path: ROUTES.delivery, element: <DeliveryPage /> },
      { path: ROUTES.plans, element: <PlansPage /> },
    ],
  },
];
