import test from 'node:test';
import assert from 'node:assert/strict';
import { catalog, checkCatalogPrice, validateChallenge, replayOnce, request, main } from '../examples/javascript/client.mjs';

test('reject price drift even within the spending limit', () => {
  checkCatalogPrice('0.000001', '1');
  for (const price of [null, '1e-2', '0.0100001', '0.00']) assert.throws(()=>checkCatalogPrice(price,'0'));
  for (const row of catalog.services) {
    const units = Math.round(Number(row.referencePriceUsd)*1e6);
    checkCatalogPrice(row.referencePriceUsd, String(units));
    for (const diff of [-1,1]) assert.throws(()=>checkCatalogPrice(row.referencePriceUsd,String(units+diff)));
  }
});

const endpoint = 'https://api.qtrade.top/okx/url-drain-risk';
const encode = value => Buffer.from(JSON.stringify(value)).toString('base64');
const challenge = () => ({ x402Version: 2, resource: { url: endpoint }, accepts: [{
  scheme: 'exact', network: catalog.payment.network, asset: catalog.payment.asset,
  payTo: catalog.payment.payTo, amount: '20000',
}] });

test('validate expected quote, case insensitive addresses, exact atomic limit', () => {
  const value = challenge();
  value.accepts[0].payTo = value.accepts[0].payTo.toUpperCase();
  assert.equal(validateChallenge(encode(value), endpoint, 20000n).amount, '20000');
});

test('reject changed recipient, token, network, amount, version, options and resource', () => {
  for (const [key, bad] of [['network','eip155:1'], ['scheme','upto'], ['asset','0x'+'00'.repeat(20)],
    ['payTo','0x'+'11'.repeat(20)], ['amount','20001'], ['amount','0'], ['amount','-1'], ['amount','1.0']]) {
    const value = challenge(); value.accepts[0][key] = bad;
    assert.throws(() => validateChallenge(encode(value), endpoint, 20000n));
  }
  for (const value of [{ ...challenge(), x402Version: 1 }, { ...challenge(), accepts: [] },
    { ...challenge(), resource: { url: 'https://example.com/stolen' } },
    { ...challenge(), accepts: [...challenge().accepts, ...challenge().accepts] }])
    assert.throws(() => validateChallenge(encode(value), endpoint, 20000n));
});

test('same request and raw header replayed once; response loss never retried', async () => {
  const calls = [], body = { url: 'https://example.com' };
  const signer = raw => { assert.equal(raw,'unchanged-raw-header'); return { 'PAYMENT-SIGNATURE':'fixture-only' }; };
  const sender = async (url, data, headers) => {
    calls.push({ url, data, headers }); throw new Error('offline simulated response loss');
  };
  await assert.rejects(replayOnce(endpoint, body, 'unchanged-raw-header', signer, sender));
  assert.deepEqual(calls, [{url:endpoint, data:body, headers:{'PAYMENT-SIGNATURE':'fixture-only'}}]);
});

test('default preview never attaches a payment header or accesses a wallet', async () => {
  const oldFetch = globalThis.fetch, oldLog = console.log, calls = [];
  globalThis.fetch = async (url, init) => {
    calls.push({url, init});
    return calls.length === 1 ? new Response(JSON.stringify({exampleBody:{url:'https://example.com'}})) :
      new Response('{"error":"payment_required"}',{status:402,headers:{'PAYMENT-REQUIRED':encode(challenge())}});
  };
  console.log = () => {};
  try {
    await main(['url-drain-risk']);
    assert.equal(calls.length, 2);
    assert.equal(calls[1].init.headers['PAYMENT-SIGNATURE'], undefined);
    assert.equal(calls[1].init.body, '{"url":"https://example.com"}');
  } finally { globalThis.fetch = oldFetch; console.log = oldLog; }
});

test('HTTP 400 is an error without a signed replay', async () => {
  const oldFetch = globalThis.fetch, oldLog = console.log; let calls = 0;
  globalThis.fetch = async () => ++calls === 1 ? new Response('{"exampleBody":{"url":"https://example.com"}}') :
    new Response('{"error":"validation_error"}',{status:400});
  console.log = () => {};
  try { await assert.rejects(main(['url-drain-risk'])); assert.equal(calls, 2); }
  finally { globalThis.fetch = oldFetch; console.log = oldLog; }
});

test('HTTP request forbids redirects with an authorization', async () => {
  const oldFetch = globalThis.fetch;
  globalThis.fetch = async (url, init) => {
    assert.equal(init.redirect, 'error');
    assert.equal(init.headers['PAYMENT-SIGNATURE'], 'fixture-only');
    return new Response('{"ok":true}');
  };
  try { assert.equal((await request(endpoint, {}, {'PAYMENT-SIGNATURE':'fixture-only'})).status, 200); }
  finally { globalThis.fetch = oldFetch; }
});

test('43 unique routes are HTTPS REST and have documented sample bodies', () => {
  assert.equal(catalog.services.length, 43);
  assert.equal(new Set(catalog.services.map(s => s.id)).size, 43);
  for (const s of catalog.services) {
    assert.ok(s.endpoint.startsWith('https://api.qtrade.top/okx/'));
    assert.equal(s.method, 'POST');
    assert.ok(s.exampleBody && !('jsonrpc' in s.exampleBody));
  }
});
