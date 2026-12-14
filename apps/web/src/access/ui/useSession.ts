import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useSessionPort } from './ports';

const SESSION_KEY = ['session'] as const;

export function useSession() {
  const port = useSessionPort();
  return useQuery({ queryKey: SESSION_KEY, queryFn: () => port.current() });
}

export function useSignIn() {
  const port = useSessionPort();
  const client = useQueryClient();
  return useMutation({
    mutationFn: () => port.signIn(),
    onSuccess: (session) => client.setQueryData(SESSION_KEY, session),
  });
}

export function useSignOut() {
  const port = useSessionPort();
  const client = useQueryClient();
  return useMutation({
    mutationFn: () => port.signOut(),
    onSuccess: () => {
      client.clear();
      client.setQueryData(SESSION_KEY, null);
    },
  });
}
