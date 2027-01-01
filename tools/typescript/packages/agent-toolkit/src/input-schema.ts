import { z } from 'zod';

// MCP requires an object at the root. Keep branch-specific required fields intact.
export function exportInputSchema(input: unknown) {
  const schema = z.toJSONSchema(input as z.ZodType, { io: 'input', target: 'draft-7' });
  if (schema.type === 'object') return schema;
  if (schema.anyOf?.length && schema.anyOf.every(branch => typeof branch === 'object' && branch.type === 'object')) {
    return { ...schema, type: 'object' as const };
  }
  throw new Error('Tool inputs must be objects');
}
