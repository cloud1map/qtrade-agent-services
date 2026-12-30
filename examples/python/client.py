"""QTrade REST examples. Standard library only; no payment unless --pay and confirmation."""
import argparse
import base64
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = json.loads((ROOT / 'catalog.json').read_text(encoding='utf-8'))


def decode_header(raw):
    return json.loads(base64.urlsafe_b64decode(raw + '=' * (-len(raw) % 4)))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Never forward a payment authorization to a different URL.


def request(url, body=None, headers=None):
    data = None if body is None else json.dumps(body).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={
        'Accept': 'application/json', 'Content-Type': 'application/json',
        'User-Agent': 'qtrade-agent-services-python/1.0', **(headers or {})
    })
    try:
        response = urllib.request.build_opener(NoRedirect).open(req, timeout=20)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        text = response.read().decode('utf-8')
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            payload = {'message': text[:2000]}
        return response.code, response.headers, payload


def validate_challenge(raw, endpoint, max_atomic, policy=None):
    policy = policy or CATALOG['payment']
    challenge = decode_header(raw)
    if challenge.get('x402Version') != 2 or challenge.get('resource', {}).get('url') != endpoint:
        raise ValueError('Unexpected payment version or resource URL')
    accepts = challenge.get('accepts', [])
    if len(accepts) != 1:
        raise ValueError('Expected one payment option; review changed payment terms manually')
    option = accepts[0]
    if option.get('scheme') != 'exact' or option.get('network') != policy['network']:
        raise ValueError('Unexpected payment scheme or network')
    for key in ['asset', 'payTo']:
        if str(option.get(key, '')).lower() != policy[key].lower():
            raise ValueError('Unexpected payment ' + key)
    amount = str(option.get('amount', ''))
    if not re.fullmatch(r'[0-9]+', amount) or not 0 < int(amount) <= max_atomic:
        raise ValueError('Payment amount exceeds the explicit limit or is invalid')
    return option


def sign_payment(raw):
    # Official CLI manages authentication and keys; no secrets in this repository.
    result = subprocess.run(['onchainos', 'payment', 'pay', '--payload', raw,
                             '--selected-index', '0'], capture_output=True,
                            text=True, encoding='utf-8', timeout=90)
    if result.returncode:
        raise RuntimeError('Payment CLI failed. Check wallet login/balance with the official CLI; do not blindly retry.')
    output = json.loads(result.stdout)
    if output.get('ok') is False:
        raise RuntimeError('Payment CLI rejected the request')
    output = output.get('data', output)
    if output.get('header_name', '').lower() != 'payment-signature' or not output.get('authorization_header'):
        raise RuntimeError('Unsupported CLI output; update onchainos using official instructions')
    return {'PAYMENT-SIGNATURE': output['authorization_header']}


def replay_once(endpoint, body, raw, signer=sign_payment, sender=request):
    # No automatic retries: a lost response does not establish whether settlement occurred.
    return sender(endpoint, body, signer(raw))


def show_response(status, headers, body):
    print('HTTP', status)
    print(json.dumps(body, ensure_ascii=False, indent=2))
    if headers.get('PAYMENT-RESPONSE'):
        print('Settlement response (not independent proof of chain finality):')
        print(json.dumps(decode_header(headers['PAYMENT-RESPONSE']), ensure_ascii=False, indent=2))


def check_catalog_price(price, amount):
    if not isinstance(price, str) or not re.fullmatch(r'(0|[1-9][0-9]*)\.[0-9]{1,6}', price):
        raise ValueError('Invalid local catalog price')
    whole, fraction = price.split('.')
    expected = int(whole + fraction.ljust(6, '0'))
    if expected <= 0 or str(amount) != str(expected):
        raise ValueError('Quote differs from the local catalog price. Stop and review the terms.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('service', nargs='?', default='url-drain-risk')
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--docs', action='store_true')
    parser.add_argument('--input', type=Path, help='UTF-8 JSON object file; omit to use the documented example')
    parser.add_argument('--pay', action='store_true', help='Allow a payment only after interactive confirmation')
    parser.add_argument('--max-atomic', type=int, help='Required with --pay: spending ceiling in token base units (6 decimals)')
    args = parser.parse_args()
    if args.list:
        for item in CATALOG['services']:
            print(item['id'], item['referencePriceUsd'], item['name'])
        return
    service = next((s for s in CATALOG['services'] if s['id'] == args.service), None)
    if service is None:
        parser.error('Unknown service; use --list')
    if args.pay and (args.max_atomic is None or args.max_atomic <= 0):
        parser.error('--pay requires a positive --max-atomic limit')
    status, headers, docs = request(service['docsUrl'])
    if status != 200 or not isinstance(docs.get('exampleBody'), dict):
        raise RuntimeError('Could not read service documentation; no payment attempted')
    if args.docs:
        show_response(status, headers, docs)
        return
    body = json.loads(args.input.read_text(encoding='utf-8-sig')) if args.input else docs['exampleBody']
    if not isinstance(body, dict) or 'jsonrpc' in body:
        parser.error('Provide a top-level REST JSON object, not a JSON-RPC envelope')
    status, headers, result = request(service['endpoint'], body)
    show_response(status, headers, result)
    if status != 402:
        if status >= 400:
            raise RuntimeError('Request failed; inspect the HTTP response. No payment attempted.')
        return
    raw = headers.get('PAYMENT-REQUIRED')
    if not raw:
        raise RuntimeError('Missing PAYMENT-REQUIRED header; no payment attempted')
    option = validate_challenge(raw, service['endpoint'], args.max_atomic or 30000)
    check_catalog_price(service.get('referencePriceUsd'), option['amount'])
    print('Payment terms:', json.dumps(option, ensure_ascii=False))
    if not args.pay:
        print('Preview only. No wallet access, signing, or payment. Use --pay --max-atomic LIMIT to continue interactively.')
        return
    print('Endpoint:', service['endpoint'])
    print('Request:', json.dumps(body, ensure_ascii=False))
    print(f"OKX Agent Payments Protocol: {int(option['amount']) / 1000000:.6f} USD₮0 ({option['amount']} atomic), X Layer; recipient {option['payTo']}")
    if not sys.stdin.isatty() or input('Type PAY to authorize this one request: ') != 'PAY':
        print('Cancelled. No payment attempted.')
        return
    paid_status, paid_headers, paid_body = replay_once(service['endpoint'], body, raw)
    show_response(paid_status, paid_headers, paid_body)
    if paid_status != 200:
        raise RuntimeError('Paid replay failed. Check settlement before obtaining a new quote; no automatic retry.')


if __name__ == '__main__':
    # Windows redirected output can otherwise use GBK, which cannot render USD₮0.
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print('Error:', error, file=sys.stderr)
        sys.exit(1)
