import { rejects, unless, type Contract } from '../../shared/application/contract';
import type { ConnectionsPort, SessionPort } from './ports';

const PROBE_VALUE = 'contract-probe-value-0001';

/** REQ-API-001: what any SessionPort adapter must guarantee. */
export const SESSION_CONTRACT: Contract<SessionPort> = {
  'signing in opens the session and signing out closes it': async (port) => {
    const opened = await port.signIn();
    const afterSignIn = await port.current();
    await port.signOut();
    const afterSignOut = await port.current();
    return [
      ...unless(afterSignIn?.displayName === opened.displayName, 'not the signed-in session'),
      ...unless(afterSignOut === null, 'current() is not null after signing out'),
    ];
  },
};

/** REQ-API-001: what any ConnectionsPort adapter must guarantee. */
export const CONNECTIONS_CONTRACT: Contract<ConnectionsPort> = {
  'connections have unique ids and Jira is read-only': async (port) => {
    const list = await port.list();
    return [
      ...unless(new Set(list.map((c) => c.id)).size === list.length, 'duplicate ids'),
      ...list
        .filter((c) => c.system === 'Jira')
        .flatMap((c) => unless(c.permission === 'Solo lectura', `${c.id} is not read-only`)),
    ];
  },
  'checking returns the same connection and an unknown one is refused': async (port) => {
    const [first] = await port.list();
    if (first === undefined) return ['no connections'];
    const checked = await port.check(first.id);
    return [
      ...unless(checked.id === first.id, 'check() returned another connection'),
      ...unless(await rejects(() => port.check('no-such-connection')), 'unknown id accepted'),
    ];
  },
  'saving secrets returns only when they were saved': async (port) => {
    const receipts = [
      await port.saveJiraToken(PROBE_VALUE),
      await port.saveEntraIds('airpricing', { tenantId: PROBE_VALUE, clientId: PROBE_VALUE }),
    ];
    const everything = JSON.stringify([receipts, await port.list()]);
    return [
      ...receipts.flatMap((r) =>
        unless(
          Object.keys(r).join() === 'savedAt' && !Number.isNaN(Date.parse(r.savedAt)),
          'receipt is not just savedAt',
        ),
      ),
      ...unless(!everything.includes(PROBE_VALUE), 'a saved secret is returned back'),
    ];
  },
};
