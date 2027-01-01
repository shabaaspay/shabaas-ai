import test from 'node:test';
import assert from 'node:assert/strict';
import { z } from 'zod';
import { ShabaasAgentToolkit } from '../dist/index.js';

test('every toolkit input exports an object schema without calling payments', () => {
  const tools = new ShabaasAgentToolkit({ apiKey: 'offline-test' }).getTools();
  assert.ok(tools.length > 0);
  for (const tool of tools) {
    const input = z.toJSONSchema(tool.inputSchema, { io: 'input', target: 'draft-7' });
    assert.equal(input.type, 'object', tool.name);
    assert.ok(input.properties, tool.name);
  }
});
