from pathlib import Path
import runpy
from tempfile import TemporaryDirectory, gettempdir
from unittest import TestCase
from unittest.mock import patch

from app.server import server


class ServerCommandTests(TestCase):
    def setUp(self):
        script = Path(__file__).resolve().parents[1] / "bin" / "server"
        self.command = runpy.run_path(str(script))["server"]

    def test_client_data_option(self):
        option = next(p for p in self.command.params if "--clients-data-dir" in p.opts)
        self.assertEqual(option.default(), gettempdir())
        self.assertTrue(option.type.exists)
        self.assertFalse(option.type.file_okay)
        self.assertTrue(option.type.writable)

    @patch("socket.create_server")
    def test_custom_directory_is_used_for_registration(self, create_server):
        with TemporaryDirectory(prefix="client data ") as directory:
            with patch.object(server, "listen_and_serve", autospec=True) as listen:
                self.command.callback(port=9123, debug=False, clients_data_dir=directory)
                listen.assert_called_once()
                instance = listen.call_args[0][0]
                instance.register_client("example")
            create_server.assert_called_once_with(("", 9123))
            data = Path(directory) / "clients_data.txt"
            self.assertEqual(data.read_text().splitlines(), ["example"])
