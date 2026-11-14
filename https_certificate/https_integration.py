
import inspect
import ssl
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .certificate_manager import HTTPSCertificateManager
from .certificate_web import CertificateWeb


_installation_server = None


def get_server_directory():
    """Identify the application directory calling this integration."""

    caller_file = Path(inspect.stack()[2].filename).resolve()
    return caller_file.parent


def start_certificate_install_server(port=8080):
    """
    Start one plain-HTTP listener for initial Root CA installation.
    It serves only the installation page and public CA downloads.
    """

    global _installation_server

    if _installation_server is not None:
        return _installation_server

    manager_dir = Path(__file__).resolve().parent.parent
    certificate_web = CertificateWeb(manager_dir=manager_dir)

    class InstallHandler(BaseHTTPRequestHandler):

        def do_GET(self):
            if not certificate_web.handle_request(self):
                self.send_error(404, "Not found")

    try:
        _installation_server = ThreadingHTTPServer(
            ("0.0.0.0", port),
            InstallHandler
        )
    except OSError as exc:
        print(
            f"Warning: HTTP certificate setup service "
            f"could not start on port {port}: {exc}"
        )
        return None

    thread = threading.Thread(
        target=_installation_server.serve_forever,
        daemon=True,
        name="CertificateInstallServer"
    )
    thread.start()

    print(
        f"Certificate installation page: "
        f"http://<this-PC-IP>:{port}/install"
    )

    return _installation_server


def enable_https(server_name, names=None, manager=None):
    """Prepare HTTPS options for FastAPI/Uvicorn."""

    manager = manager or HTTPSCertificateManager()
    output_dir = get_server_directory() / "certs"

    cert_file, key_file = manager.create_certificate(
        server_name,
        names,
        output_dir=output_dir
    )

    start_certificate_install_server()

    return {
        "ssl_certfile": str(cert_file),
        "ssl_keyfile": str(key_file),
    }


def enable_httpserver_https(
    http_server,
    server_name,
    names=None,
    manager=None
):
    """Enable HTTPS and the separate HTTP certificate installation service."""

    manager = manager or HTTPSCertificateManager()
    output_dir = get_server_directory() / "certs"

    cert_file, key_file = manager.create_certificate(
        server_name,
        names,
        output_dir=output_dir
    )

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2

    context.load_cert_chain(
        certfile=str(cert_file),
        keyfile=str(key_file)
    )

    http_server.socket = context.wrap_socket(
        http_server.socket,
        server_side=True
    )

    # Preserve the application's existing GET routes.
    manager_dir = Path(__file__).resolve().parent.parent
    certificate_web = CertificateWeb(manager_dir=manager_dir)

    original_handler = http_server.RequestHandlerClass
    original_do_get = original_handler.do_GET

    def integrated_do_get(handler):
        if certificate_web.handle_request(handler):
            return
        return original_do_get(handler)

    integrated_handler = type(
        "HTTPSCertificateRequestHandler",
        (original_handler,),
        {"do_GET": integrated_do_get}
    )

    http_server.RequestHandlerClass = integrated_handler

    # Start the separate initial-installation entry point.
    start_certificate_install_server()

    return cert_file, key_file
