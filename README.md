# HTTPS Certificate Manager

A reusable Python module for managing HTTPS certificates for local network servers.

## Features

- One computer-level Root CA shared by multiple servers.
- Individual certificates and private keys for each server.
- Automatic certificate creation and reuse.
- Server certificate validation.
- Windows and Android Root CA downloads.
- iOS configuration profile generation.
- Root CA installation webpage.
- FastAPI/Uvicorn HTTPS integration.
- Python HTTPServer HTTPS integration.
- Certificate replacement with backup and rollback.

## Architecture

One Root CA per computer, managed by mkcert.

Runtime Root CA storage:

`%LOCALAPPDATA%\HTTPS-Certificate-Manager\ca`

Each server has its own certificate and private key:

- `certs/cert.pem`
- `certs/key.pem`

The Root CA private key must never be distributed or uploaded to GitHub.

## Requirements

- Python 3.10 or newer.
- mkcert installed and available in PATH.
- cryptography Python package.

## Installation

Run:

```powershell
python -m pip install -r requirements.txt
```

Install mkcert separately and ensure it is available in PATH.

## Package Usage

Import the package:

```python
from https_certificate import (
    HTTPSCertificateManager,
    enable_https,
    enable_httpserver_https,
)
```

## FastAPI / Uvicorn

```python
from https_certificate import enable_https

ssl_options = enable_https("MyServer")
```

Pass `ssl_options` to Uvicorn.

## HTTPServer

```python
from https_certificate import enable_httpserver_https

enable_httpserver_https(http_server, "MyServer")
```

## Root CA Installation

Installation webpage:

`http://<computer-ip>:8080/install`

Clients can download the public Root CA certificate or iOS configuration profile.

Always verify the Root CA SHA-256 fingerprint through an independent trusted channel.

## Security

- Never distribute the Root CA private key.
- Never upload private keys to GitHub.
- Protect the computer's mkcert CA directory.
- Verify Root CA fingerprints independently.
- Use trusted networks for initial certificate installation.

## License

License to be determined.