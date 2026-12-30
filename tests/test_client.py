"""Offline contract checks; no wallets, remote services, or real payments."""
import base64
import copy
import importlib.util
import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('qtrade_client', Path(__file__).resolve().parents[1] / 'examples/python/client.py')
client = importlib.util.module_from_spec(spec)
spec.loader.exec_module(client)
ENDPOINT = 'https://api.qtrade.top/okx/url-drain-risk'


def challenge():
    p = client.CATALOG['payment']
    return {'x402Version': 2, 'resource': {'url': ENDPOINT}, 'accepts': [{
        'scheme': 'exact', 'network': p['network'], 'asset': p['asset'],
        'payTo': p['payTo'], 'amount': '20000'}]}


def encode(value):
    return base64.b64encode(json.dumps(value).encode()).decode()


class PaymentContract(unittest.TestCase):
    def test_valid_quote_and_case_insensitive_address(self):
        value = challenge()
        value['accepts'][0]['payTo'] = value['accepts'][0]['payTo'].upper()
        self.assertEqual(client.validate_challenge(encode(value), ENDPOINT, 20000)['amount'], '20000')

    def test_reject_changed_terms_before_signing(self):
        for key, bad in [('network', 'eip155:1'), ('scheme', 'upto'),
                         ('asset', '0x' + '00' * 20), ('payTo', '0x' + '11' * 20),
                         ('amount', '20001'), ('amount', '0'), ('amount', '-1'), ('amount', '1.0')]:
            with self.subTest(key=key, bad=bad):
                value = challenge()
                value['accepts'][0][key] = bad
                with self.assertRaises(ValueError):
                    client.validate_challenge(encode(value), ENDPOINT, 20000)
        for value in [dict(challenge(), x402Version=1), dict(challenge(), accepts=[]),
                      dict(challenge(), resource={'url':'https://example.com/stolen'}),
                      dict(challenge(), accepts=challenge()['accepts'] * 2)]:
            with self.assertRaises(ValueError):
                client.validate_challenge(encode(value), ENDPOINT, 20000)

    def test_exact_replay_once_and_no_retry_on_failure(self):
        calls = []
        body = {'url':'https://example.com'}
        def sign(raw):
            self.assertEqual(raw, 'unchanged-raw-header')
            return {'PAYMENT-SIGNATURE':'fixture-only'}
        def sender(url, data, headers):
            calls.append((url, copy.deepcopy(data), headers))
            raise TimeoutError('offline simulated response loss')
        with self.assertRaises(TimeoutError):
            client.replay_once(ENDPOINT, body, 'unchanged-raw-header', sign, sender)
        self.assertEqual(calls, [(ENDPOINT, body, {'PAYMENT-SIGNATURE':'fixture-only'})])

    def test_default_preview_never_signs(self):
        responses = [(200, {}, {'exampleBody':{'url':'https://example.com'}}),
                     (402, {'PAYMENT-REQUIRED':encode(challenge())}, {'error':'payment_required'})]
        with patch.object(client, 'request', side_effect=responses), patch.object(client, 'sign_payment') as signer, \
             patch('sys.argv', ['client.py', 'url-drain-risk']), patch('sys.stdout', new=io.StringIO()):
            client.main()
            signer.assert_not_called()

    def test_bad_input_response_never_signs(self):
        responses = [(200, {}, {'exampleBody':{'url':'https://example.com'}}),
                     (400, {}, {'error':'validation_error'})]
        with patch.object(client, 'request', side_effect=responses), patch.object(client, 'sign_payment') as signer, \
             patch('sys.argv', ['client.py', 'url-drain-risk']), patch('sys.stdout', new=io.StringIO()):
            with self.assertRaises(RuntimeError):
                client.main()
            signer.assert_not_called()

    def test_cli_output_wrapper_and_no_shell(self):
        for result in [{'header_name':'PAYMENT-SIGNATURE','authorization_header':'fixture-only'},
                       {'data':{'header_name':'PAYMENT-SIGNATURE','authorization_header':'fixture-only'}}]:
            with patch.object(client.subprocess, 'run') as run:
                run.return_value.returncode = 0
                run.return_value.stdout = json.dumps(result)
                self.assertEqual(client.sign_payment('raw'), {'PAYMENT-SIGNATURE':'fixture-only'})
                self.assertEqual(run.call_args.args[0][-3:], ['raw', '--selected-index', '0'])
                self.assertNotIn('shell', run.call_args.kwargs)

    def test_redirect_does_not_forward_authorization(self):
        self.assertIsNone(client.NoRedirect().redirect_request(None, None, 302, '', {}, 'https://example.com'))

    def test_catalog_has_43_unique_rest_routes_and_examples(self):
        services = client.CATALOG['services']
        self.assertEqual(len(services), 43)
        self.assertEqual(len({s['id'] for s in services}), 43)
        for s in services:
            self.assertTrue(s['endpoint'].startswith('https://api.qtrade.top/okx/'))
            self.assertEqual(s['method'], 'POST')
            self.assertIsInstance(s['exampleBody'], dict)
            self.assertNotIn('jsonrpc', s['exampleBody'])


class LocalPriceTest(unittest.TestCase):
    def test_exact_price(self):
        client.check_catalog_price('0.000001', '1')
        for price in [None, '1e-2', '0.0100001', '0.00']:
            with self.assertRaises(ValueError):
                client.check_catalog_price(price, '0')
        for row in client.CATALOG['services']:
            price = row['referencePriceUsd']
            units = round(float(price)*1000000)
            client.check_catalog_price(price, str(units))
            for diff in [-1, 1]:
                with self.assertRaises(ValueError):
                    client.check_catalog_price(price, str(units+diff))


if __name__ == '__main__':
    unittest.main()
