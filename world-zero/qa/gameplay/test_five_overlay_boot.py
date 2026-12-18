"""Safety guards for the exact, zero-player overlay boot."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from check_five_overlay_boot import SEALED, sealed_config


class SealedBootTests(unittest.TestCase):
    def test_keep_authentication_and_move_only_to_an_ephemeral_local_port(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'server.properties'
            path.write_text(''.join(f'{k}={v}\n' for k,v in SEALED.items())+'server-port=25565\n')
            with patch('check_five_overlay_boot.local_port', return_value=33001):
                sealed_config(path)
            values = dict(line.split('=', 1) for line in path.read_text().splitlines())
            self.assertEqual(values, SEALED|{'server-port':'33001'})

    def test_refuse_each_changed_security_setting(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'server.properties'
            for key in SEALED:
                with self.subTest(key=key):
                    unsafe = SEALED|{key:'unexpected'}
                    original = ''.join(f'{k}={v}\n' for k,v in unsafe.items())
                    path.write_text(original)
                    with self.assertRaisesRegex(ValueError, 'unsafe fixture'):
                        sealed_config(path)
                    self.assertEqual(path.read_text(), original)


if __name__ == '__main__':
    unittest.main()
