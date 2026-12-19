import os
import sys
import threading

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)


@pytest.fixture(scope="session")
def mocks():
    """Start the mock services in this process on port 8121 (so they don't clash with your own on 8021)."""
    os.environ["BASE_URL"] = "http://127.0.0.1:8121"
    import importlib
    from common import clients
    importlib.reload(clients)
    sys.path.insert(0, os.path.join(ROOT, "mocks"))
    import mock_services as m
    m.reset(seed=True)
    srv = m.ThreadingHTTPServer(("127.0.0.1", 8121), m.H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield clients
    srv.shutdown()
