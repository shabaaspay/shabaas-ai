import test from 'node:test';
import assert from 'node:assert/strict';
import { exportInputSchema } from '../dist/input-schema.js';
import { ShabaasAgentToolkit } from '../dist/index.js';

test('every toolkit input exports an object schema without calling payments', () => {
  const tools = new ShabaasAgentToolkit({ apiKey: 'offline-test' }).getTools();
  assert.ok(tools.length > 0);
  for (const tool of tools) {
    const input = exportInputSchema(tool.inputSchema);
    assert.equal(input.type, 'object', tool.name);
    if (tool.name === 'create_payment_agreement') {
      assert.equal(input.anyOf.length, 2);
      assert.ok(input.anyOf.some(branch => branch.required.includes('pay_id')));
      assert.ok(input.anyOf.some(branch => ['bsb','account_number'].every(k => branch.required.includes(k))));
    } else assert.ok(input.properties, tool.name);
  }
});
