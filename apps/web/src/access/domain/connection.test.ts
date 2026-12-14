import { allUsable, connectionStatusView, isUsable, type Connection } from './connection';

const base: Connection = {
  id: 'c',
  system: 'Azure DevOps',
  scope: 'Organización x',
  projects: [],
  accessMethod: '',
  accessDetail: '',
  permission: '',
  permissionDetail: '',
  status: 'connected',
  renewable: false,
};

describe('REQ-UI-006 connection status', () => {
  it('REQ-UI-006 shows an expired token as such, with danger tone', () => {
    expect(connectionStatusView('expired')).toEqual({ tone: 'danger', label: 'Token caducado' });
  });
  it('REQ-UI-006 only connected connections are usable', () => {
    expect(isUsable(base)).toBe(true);
    expect(isUsable({ ...base, status: 'unverified' })).toBe(false);
    expect(allUsable([base, { ...base, status: 'offline' }])).toBe(false);
    expect(allUsable([base])).toBe(true);
  });
});
