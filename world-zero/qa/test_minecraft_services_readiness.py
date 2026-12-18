"""Use only synthetic public transport diagnostics; no network in unit tests."""
import json
import subprocess
import unittest
from unittest.mock import patch
from minecraft_services_readiness import classify_log, metadata, URL, MARK

class Readiness(unittest.TestCase):
    def test_scoped_actual_log_causes(self):
        def result(cause):
            return classify_log(f'[test] Failed to request yggdrasil public key\nRead {URL}\nCaused by: {cause}\n[next] log'.encode())['errorEvents']
        self.assertEqual(result('java.net.UnknownHostException: api.minecraftservices.com'),['name_resolution'])
        self.assertEqual(result('javax.net.ssl.SSLHandshakeException: PKIX path building failed'),['tls_validation'])
        self.assertEqual(result('java.net.SocketTimeoutException: Read timed out'),['transport_timeout'])
        self.assertEqual(classify_log(b'[unrelated] UnknownHostException: api.minecraftservices.com')['errorEvents'],[])

    @patch.dict('os.environ',{},clear=True)
    @patch('minecraft_services_readiness.subprocess.run')
    def test_public_payload_and_http_failure(self,run):
        key={'publicKey':'x'*110}
        body=json.dumps({'profilePropertyKeys':[key],'playerCertificateKeys':[key]}).encode()
        run.return_value=subprocess.CompletedProcess([],0,body+MARK+b'200 0 1 application/json',b'')
        self.assertTrue(metadata()['passed'])
        self.assertEqual(run.call_args.args[0][-1],URL)
        self.assertNotIn('--insecure',run.call_args.args[0])
        run.return_value=subprocess.CompletedProcess([],60,MARK+b'000 20 1 ',b'')
        self.assertEqual(metadata()['category'],'tls_validation')

    @patch.dict('os.environ',{'HTTPS_PROXY':'http://user:secret@localhost:1234'},clear=True)
    @patch('minecraft_services_readiness.subprocess.run')
    def test_never_send_proxy_credentials(self,run):
        with self.assertRaisesRegex(ValueError,'proxy credentials'):metadata()
        run.assert_not_called()

if __name__=='__main__':
    unittest.main()
