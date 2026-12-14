import { Field, Select } from '@fluentui/react-components';
import { PROJECT_LABEL, type ProjectKey } from '../application/ports';

export function ProjectSelect({
  value,
  onChange,
}: {
  value: ProjectKey;
  onChange: (p: ProjectKey) => void;
}) {
  return (
    <Field label="Proyecto">
      <Select value={value} onChange={(_, d) => onChange(d.value as ProjectKey)}>
        {(Object.keys(PROJECT_LABEL) as ProjectKey[]).map((k) => (
          <option key={k} value={k}>
            {PROJECT_LABEL[k]}
          </option>
        ))}
      </Select>
    </Field>
  );
}

export const PROJECT_NAME: Record<ProjectKey, string> = {
  'cs-level': 'CS Level',
  operations: 'Operations',
  i2: 'I2',
  airlines: 'Airlines',
};
