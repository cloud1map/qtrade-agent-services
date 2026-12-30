// Node.js 22+. No npm dependencies; payment is opt-in and interactively confirmed.
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createInterface } from 'node:readline/promises';
import { pathToFileURL } from 'node:url';

export const catalog = JSON.parse(readFileSync(new URL('../../catalog.json', import.meta.url), 'utf8'));
export const decodeHeader = raw => JSON.parse(Buffer.from(raw, 'base64url').toString('utf8'));

export async function request(url, body, headers = {}) {
  const response = await fetch(url, {
    method: body === undefined ? 'GET' : 'POST', redirect: 'error',
    headers: { Accept: 'application/json', 'Content-Type': 'application/json',
      'User-Agent': 'qtrade-agent-services-javascript/1.0', ...headers },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal: AbortSignal.timeout(20000),
  });
  const text = await response.text();
  let payload;
  try { payload = JSON.parse(text); } catch { payload = { message: text.slice(0, 2000) }; }
  return { status: response.status, headers: response.headers, body: payload };
}

export function checkCatalogPrice(price, amount) {
  if (typeof price !== 'string' || !/^(0|[1-9][0-9]*)\.[0-9]{1,6}$/.test(price))
    throw new Error('Invalid local catalog price');
  const [whole, fraction] = price.split('.');
  const expected = BigInt(whole + fraction.padEnd(6, '0'));
  if (expected <= 0n || String(amount) !== String(expected))
    throw new Error('Quote differs from the local catalog price. Stop and review the terms.');
}

export function validateChallenge(raw, endpoint, maxAtomic, policy = catalog.payment) {
  const challenge = decodeHeader(raw);
  if (challenge.x402Version !== 2 || challenge.resource?.url !== endpoint)
    throw new Error('Unexpected payment version or resource URL');
  if (!Array.isArray(challenge.accepts) || challenge.accepts.length !== 1)
    throw new Error('Expected one payment option; review changed payment terms manually');
  const option = challenge.accepts[0];
  if (option.scheme !== 'exact' || option.network !== policy.network)
    throw new Error('Unexpected payment scheme or network');
  for (const key of ['asset', 'payTo'])
    if (String(option[key] ?? '').toLowerCase() !== policy[key].toLowerCase())
      throw new Error('Unexpected payment ' + key);
  if (!/^[0-9]+$/.test(String(option.amount)) || BigInt(option.amount) <= 0n || BigInt(option.amount) > maxAtomic)
    throw new Error('Payment amount exceeds the explicit limit or is invalid');
  return option;
}

function signPayment(raw) {
  let output;
  try {
    output = JSON.parse(execFileSync('onchainos', ['payment', 'pay', '--payload', raw,
      '--selected-index', '0'], { encoding: 'utf8', timeout: 90000, windowsHide: true }));
  } catch {
    throw new Error('Payment CLI failed. Check wallet login/balance with the official CLI; do not blindly retry.');
  }
  if (output.ok === false) throw new Error('Payment CLI rejected the request');
  output = output.data ?? output;
  if (output.header_name?.toLowerCase() !== 'payment-signature' || !output.authorization_header)
    throw new Error('Unsupported CLI output; update onchainos using official instructions');
  return { 'PAYMENT-SIGNATURE': output.authorization_header };
}

export async function replayOnce(endpoint, body, raw, signer = signPayment, sender = request) {
  // No automatic retries: response loss leaves settlement uncertain.
  return sender(endpoint, body, signer(raw));
}

function showResponse({ status, headers, body }) {
  console.log('HTTP', status);
  console.log(JSON.stringify(body, null, 2));
  if (headers.get('PAYMENT-RESPONSE')) {
    console.log('Settlement response (not independent proof of chain finality):');
    console.log(JSON.stringify(decodeHeader(headers.get('PAYMENT-RESPONSE')), null, 2));
  }
}

export async function main(args) {
  if (args.includes('--help') || args.includes('-h')) {
    console.log('node examples/javascript/client.mjs [service-id] [--list] [--docs] [--input FILE] [--pay --max-atomic LIMIT]');
    return;
  }
  const options = { service: 'url-drain-risk' };
  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    if (['--pay', '--docs', '--list'].includes(arg)) options[arg.slice(2)] = true;
    else if (['--input', '--max-atomic'].includes(arg) && args[i + 1] && !args[i + 1].startsWith('--'))
      options[arg.slice(2)] = args[++i];
    else if (arg.startsWith('--')) throw new Error('Unknown or incomplete option: ' + arg);
    else options.service = arg;
  }
  if (options.list) {
    for (const s of catalog.services) console.log(s.id, s.referencePriceUsd, s.name);
    return;
  }
  const service = catalog.services.find(s => s.id === options.service);
  if (!service) throw new Error('Unknown service; use --list');
  if (options.pay && (!/^[0-9]+$/.test(options['max-atomic'] ?? '') || BigInt(options['max-atomic']) <= 0n))
    throw new Error('--pay requires a positive --max-atomic limit');
  const docs = await request(service.docsUrl);
  if (docs.status !== 200 || !docs.body.exampleBody) throw new Error('Could not read documentation; no payment attempted');
  if (options.docs) { showResponse(docs); return; }
  const body = options.input ? JSON.parse(readFileSync(options.input, 'utf8').replace(/^\uFEFF/, '')) : docs.body.exampleBody;
  if (!body || typeof body !== 'object' || Array.isArray(body) || 'jsonrpc' in body)
    throw new Error('Provide a top-level REST JSON object, not a JSON-RPC envelope');
  const initial = await request(service.endpoint, body);
  showResponse(initial);
  if (initial.status !== 402) {
    if (initial.status >= 400) throw new Error('Request failed; inspect the HTTP response. No payment attempted.');
    return;
  }
  const raw = initial.headers.get('PAYMENT-REQUIRED');
  if (!raw) throw new Error('Missing PAYMENT-REQUIRED header; no payment attempted');
  const option = validateChallenge(raw, service.endpoint, BigInt(options['max-atomic'] ?? '30000'));
  checkCatalogPrice(service.referencePriceUsd, option.amount);
  console.log('Payment terms:', JSON.stringify(option));
  if (!options.pay) {
    console.log('Preview only. No wallet access, signing, or payment. Use --pay --max-atomic LIMIT to continue interactively.');
    return;
  }
  console.log('Endpoint:', service.endpoint, '\nRequest:', JSON.stringify(body));
  console.log(`OKX Agent Payments Protocol: ${(Number(option.amount) / 1000000).toFixed(6)} USD₮0 (${option.amount} atomic), X Layer; recipient ${option.payTo}`);
  if (!process.stdin.isTTY) { console.log('Cancelled: interactive confirmation required.'); return; }
  const reader = createInterface({ input: process.stdin, output: process.stdout });
  let answer;
  try { answer = await reader.question('Type PAY to authorize this one request: '); } finally { reader.close(); }
  if (answer !== 'PAY') { console.log('Cancelled. No payment attempted.'); return; }
  const paid = await replayOnce(service.endpoint, body, raw);
  showResponse(paid);
  if (paid.status !== 200)
    throw new Error('Paid replay failed. Check settlement before obtaining a new quote; no automatic retry.');
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2)).catch(error => { console.error('Error:', error.message); process.exitCode = 1; });
}
