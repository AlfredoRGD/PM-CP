import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router';
import { ROUTES } from '../../shared/ui/routes';
import type { PlanRequest } from '../application/ports';
import { useChangePlanPort } from '../ui/ports';

export type { PlanRequest };

/** "Calcular plan" from any operation screen: builds the plan and opens it for review (REQ-UI-041). */
export function useRequestPlan() {
  const port = useChangePlanPort();
  const client = useQueryClient();
  const navigate = useNavigate();
  return useMutation({
    mutationFn: (request: PlanRequest) => port.request(request),
    onSuccess: (plan) => {
      client.setQueryData(['plan', plan.id], plan);
      void navigate(`${ROUTES.plans}?plan=${encodeURIComponent(plan.id)}`);
    },
  });
}
