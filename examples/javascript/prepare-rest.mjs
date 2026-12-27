// Offline only. Accept a decoded, unsigned tools/call for the exact catalog ID.
import {readFileSync} from 'node:fs';
const {services} = JSON.parse(readFileSync(new URL('../../catalog.json', import.meta.url), 'utf8'));
const routes = new Map([
  ['budget-plan','/okx/budget/plan'],['budget-audit','/okx/budget/audit'],
  ['gap-net','/okx/gap/net'],['gap-reference','/okx/gap/reference'],['quote-watch','/okx/quote/watch']]);
const object = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const only = (obj,keys) => object(obj) && Object.keys(obj).every(k=>keys.includes(k));

const stop = (error, missing=[]) => ({error,missing,autoRetry:false});
export function prepareRest(input) {
  if (!only(input,['jsonrpc','id','method','params']) || input.jsonrpc!=='2.0' ||
      input.method!=='tools/call' || !only(input.params,['name','arguments']))
    return stop('expected_unsigned_tools_call');
  const {name,arguments:body} = input.params;
  return prepareBody(name,body);
}

export function prepareBody(name,body) {
  if (!routes.has(name)) return stop('unsupported_tool');
  const row = services.find(s=>s.id===name);
  if (row?.endpoint!=='https://api.qtrade.top'+routes.get(name)) return stop('check_catalog');
  const keys = Object.keys(row.exampleBody);
  if (!only(body,keys)) return stop('check_argument_keys');
  const missing = keys.filter(k=>!Object.hasOwn(body,k) || body[k]==null || (typeof body[k]==='string' && !body[k].trim()));
  if (missing.length) return stop('missing_fields',missing);
  return {url:row.endpoint,method:'POST',body,autoRetry:false};
}
