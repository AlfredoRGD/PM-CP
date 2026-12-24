import { Button } from '@fluentui/react-components';
import { Navigate, useNavigate } from 'react-router';
import { ROUTES } from '../../shared/ui/routes';
import { DemoBanner } from '../../shared/ui/AppMode';
import { StatusChip } from '../../shared/ui/StatusChip';
import { useSession, useSignIn } from './useSession';

const STEPS = [
  ['Cuenta de trabajo.', 'Eliges la cuenta de Airplane Solutions en el navegador.'],
  [
    'Verificación en dos pasos.',
    'La pide tu organización según su política, con tu método habitual.',
  ],
  ['Vuelta a la consola.', 'Se comprueban las conexiones y entras.'],
] as const;

const ACCESSES = [
  {
    name: 'Azure DevOps · airpricing',
    mode: 'Automático',
    tone: 'success',
    projects: 'CS Level (Rambla) y Operations',
    text: 'El token de Microsoft Entra sale de esta misma sesión. No hay nada que pegar ni que renovar a mano.',
  },
  {
    name: 'Azure DevOps · Iberia Express',
    mode: 'Automático, por verificar',
    tone: 'warning',
    projects: 'I2 y Airlines',
    text: 'Misma cuenta, como invitado. Se pide un token aparte a su directorio; depende de que su política lo admita.',
  },
  {
    name: 'Jira · Rambla',
    mode: 'Token propio · solo lectura',
    tone: 'neutral',
    projects: 'El tablero del cliente, LEVEL',
    text: 'Jira no entra con esta sesión. Su token de API se guarda una vez en el llavero de macOS y la consola lo lee tras iniciar sesión.',
  },
] as const;

export function LoginPage() {
  const session = useSession();
  const signIn = useSignIn();
  const navigate = useNavigate();
  if (session.data) return <Navigate to={ROUTES.home} replace />;

  const start = () => signIn.mutate(undefined, { onSuccess: () => navigate(ROUTES.home) });

  return (
    <div className="login">
      <section className="login-main" aria-labelledby="login-title">
        <DemoBanner />
        <div className="stack">
          <span className="strong">Consola PM</span>
          <span className="caption">Aplicación local · un solo usuario</span>
        </div>
        <h1 id="login-title" style={{ margin: 0, fontSize: 28, lineHeight: '36px' }}>
          Inicia sesión con tu cuenta de Airplane Solutions
        </h1>
        <p className="muted" style={{ margin: 0 }}>
          Se abre el navegador del sistema en la página de Microsoft. La contraseña y la
          verificación en dos pasos se resuelven allí: esta aplicación no las ve ni las guarda.
        </p>
        <div>
          <Button appearance="primary" size="large" onClick={start} disabled={signIn.isPending}>
            {signIn.isPending ? 'Esperando al navegador…' : 'Continuar con Microsoft'}
          </Button>
        </div>
        {signIn.isError && (
          <div className="notice" data-tone="danger" role="alert">
            No se ha completado el inicio de sesión. {signIn.error.message} Vuelve a intentarlo.
          </div>
        )}
        <ol className="stack" style={{ margin: 0, paddingLeft: 20, gap: 8 }}>
          {STEPS.map(([title, text]) => (
            <li key={title}>
              <span className="strong">{title}</span> {text}
            </li>
          ))}
        </ol>
        <p className="caption" style={{ margin: 0 }}>
          La sesión se renueva sola mientras la política de tu organización lo permita. Si vuelve a
          pedir verificación, se abre el navegador otra vez.
        </p>
      </section>
      <aside className="login-side" aria-labelledby="accesses-title">
        <h2 id="accesses-title" className="h2">
          Una sesión, tres accesos
        </h2>
        {ACCESSES.map((access) => (
          <article key={access.name} className="card">
            <div className="row" style={{ justifyContent: 'space-between' }}>
              <h3>{access.name}</h3>
              <StatusChip tone={access.tone} label={access.mode} />
            </div>
            <span className="caption">{access.projects}</span>
            <span>{access.text}</span>
          </article>
        ))}
        <p className="caption" style={{ margin: 0 }}>
          Lectura por defecto. La escritura en Azure DevOps solo se pide al aplicar un plan que ya
          has revisado. Ninguna credencial sale de este equipo.
        </p>
      </aside>
    </div>
  );
}
