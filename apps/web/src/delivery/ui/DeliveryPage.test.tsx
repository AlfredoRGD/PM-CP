import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderApp } from '../../test/renderApp';
import { ROUTES } from '../../shared/ui/routes';

describe('REQ-UI-030 delivery screen', () => {
  it('REQ-UI-030 flags items still in progress or without relation', async () => {
    renderApp(ROUTES.delivery);
    expect(await screen.findByTestId('delivery-item-5174')).toHaveTextContent('Sigue en curso');
    expect(screen.getByTestId('delivery-item-5166')).toHaveTextContent('Falta la relación');
  });
  it('REQ-DEL-001 the client email omits internal work; the team email uses Azure DevOps numbers', async () => {
    renderApp(ROUTES.delivery);
    const body = await screen.findByTestId('email-body');
    expect((body as HTMLTextAreaElement).value).toContain(
      'J-214 · Vista de detalle de PNR para el agente',
    );
    expect((body as HTMLTextAreaElement).value).not.toContain('5166');
    await userEvent.selectOptions(screen.getByRole('combobox', { name: 'Para quién' }), 'team');
    expect((screen.getByTestId('email-body') as HTMLTextAreaElement).value).toContain(
      '5132 · Vista de detalle',
    );
  });
  it('REQ-UI-030 projects without deliveries show an empty state', async () => {
    renderApp(ROUTES.delivery);
    await screen.findByTestId('email-body');
    await userEvent.selectOptions(screen.getByRole('combobox', { name: 'Proyecto' }), 'I2');
    expect(await screen.findByText('I2 no tiene deliveries abiertas.')).toBeInTheDocument();
  });
});
