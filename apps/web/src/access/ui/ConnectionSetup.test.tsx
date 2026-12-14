import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderApp } from '../../test/renderApp';
import { ROUTES } from '../../shared/ui/routes';

const PASTED_VALUE = 'demo-not-a-real-token-123456';

describe('REQ-ACC-001 connection setup', () => {
  it('REQ-ACC-001 a saved Jira token is cleared, never shown again and not kept in the browser', async () => {
    const user = userEvent.setup();
    const { container, services } = renderApp(ROUTES.connections);
    const form = await screen.findByRole('form', { name: 'Token de Jira' });
    const field = within(form).getByLabelText('Token de API de Atlassian');
    expect(field).toHaveAttribute('type', 'password');
    await user.type(field, PASTED_VALUE);
    await user.click(within(form).getByRole('button', { name: 'Guardar token' }));

    expect(await within(form).findByRole('status')).toHaveTextContent(/^Guardado el /);
    expect(field).toHaveValue('');
    expect(container.innerHTML).not.toContain(PASTED_VALUE);
    const stored = [localStorage, sessionStorage].flatMap((s) =>
      Object.keys(s).map((k) => s.getItem(k) ?? ''),
    );
    expect(stored.join('')).not.toContain(PASTED_VALUE);
    expect(JSON.stringify(await services.connections.list())).not.toContain(PASTED_VALUE);
  });

  it('REQ-ACC-001 a token with spaces is refused before saving', async () => {
    const user = userEvent.setup();
    renderApp(ROUTES.connections);
    const form = await screen.findByRole('form', { name: 'Token de Jira' });
    await user.type(within(form).getByLabelText('Token de API de Atlassian'), 'two words');
    await user.click(within(form).getByRole('button', { name: 'Guardar token' }));
    expect(within(form).getByText(/no lleva espacios/)).toBeInTheDocument();
    expect(within(form).queryByRole('status')).not.toBeInTheDocument();
  });

  it('REQ-ACC-001 Entra identifiers are validated and saved', async () => {
    const user = userEvent.setup();
    renderApp(ROUTES.connections);
    const form = await screen.findByRole('form', { name: 'Microsoft Entra' });
    await user.click(within(form).getByRole('button', { name: 'Guardar identificadores' }));
    expect(within(form).getByText(/identificador de directorio/)).toBeInTheDocument();
    await user.type(
      within(form).getByLabelText('Id. del directorio (tenant)'),
      '0f8fad5b-d9cb-469f-a165-70867728950e',
    );
    await user.type(
      within(form).getByLabelText('Id. de la aplicación (cliente)'),
      '7c9e6679-7425-40de-944b-e07fc1f90ae7',
    );
    await user.click(within(form).getByRole('button', { name: 'Guardar identificadores' }));
    expect(await within(form).findByRole('status')).toHaveTextContent(/^Guardado el /);
  });
});
