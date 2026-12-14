/** Query values the console sends; arrays repeat the key (?carryStates=A&carryStates=B). */
export type Query = Readonly<Record<string, string | number | readonly (string | number)[]>>;

export interface HttpClient {
  get<T>(path: string, query?: Query): Promise<T>;
  send<T>(method: 'POST' | 'PUT' | 'DELETE', path: string, body?: unknown): Promise<T>;
  /** The session token the API gave at sign-in; sent as a bearer on every call (REQ-API-013). */
  setSessionToken(token: string | null): void;
  /** Listeners run when the API answers 401: the session has expired. Returns unsubscribe. */
  onUnauthorized(listener: () => void): () => void;
}

const UNAUTHORIZED = 401;
const NO_CONTENT = 204;
const NOT_IMPLEMENTED = 501;

/** A failure the API answered, as opposed to one where it did not answer at all. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
  }
}

async function failure(response: Response): Promise<ApiError> {
  if (response.status !== NOT_IMPLEMENTED) {
    return new ApiError(response.status, `La API local respondió ${response.status}.`);
  }
  const body: { operation?: string } = await response.json().catch(() => ({}));
  const which = body.operation === undefined ? '' : ` (${body.operation})`;
  return new ApiError(response.status, `La API local aún no implementa esta operación${which}.`);
}

function search(query: Query): string {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    for (const v of Array.isArray(value) ? value : [value]) params.append(key, String(v));
  }
  const text = params.toString();
  return text === '' ? '' : `?${text}`;
}

/** Local API client. Any failure is thrown so the screen shows it; nothing falls back to demo data. */
export function createHttpClient(baseUrl: string, fetchFn: typeof fetch = fetch): HttpClient {
  const listeners = new Set<() => void>();
  let sessionToken: string | null = null;
  const call = async <T>(path: string, init: RequestInit): Promise<T> => {
    let response: Response;
    const headers = new Headers(init.headers);
    if (sessionToken !== null) headers.set('Authorization', `Bearer ${sessionToken}`);
    try {
      response = await fetchFn(`${baseUrl}${path}`, { ...init, headers });
    } catch {
      throw new Error('La API local no responde.');
    }
    if (response.status === UNAUTHORIZED) listeners.forEach((listener) => listener());
    if (!response.ok) throw await failure(response);
    return (response.status === NO_CONTENT ? undefined : await response.json()) as T;
  };
  return {
    setSessionToken: (token) => {
      sessionToken = token;
    },
    get: (path, query = {}) => call(`${path}${search(query)}`, { method: 'GET' }),
    send: (method, path, body) =>
      call(path, {
        method,
        headers: { 'Content-Type': 'application/json' },
        ...(body === undefined ? {} : { body: JSON.stringify(body) }),
      }),
    onUnauthorized: (listener) => {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
  };
}

export const segment = encodeURIComponent;
