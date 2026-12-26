import json
import shutil
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

import pytest
from jinja2 import Template

ROLE = Path(__file__).resolve().parents[1] / "03-ansible/roles/service_state"
SCRIPT = ROLE / "files/update_nginx_uptime.sh"


def test_invalid_pid_preserves_state(tmp_path):
    state = tmp_path / "state.json"
    state.write_text('{"title":"demo","uptime":10}')
    pid = tmp_path / "pid"
    pid.write_text("bad")
    result = subprocess.run(["sh", str(SCRIPT), str(state), str(pid)])
    assert result.returncode != 0
    assert json.loads(state.read_text())["uptime"] == 10


def test_nginx_and_uptime(tmp_path):
    if not shutil.which("nginx") or not shutil.which("jq"):
        pytest.skip("nginx and jq required")
    state = tmp_path / "state.json"
    state.write_text('{"title":"demo","uptime":999}')
    pid = tmp_path / "nginx.pid"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    server = Template((ROLE / "templates/nginx.conf.j2").read_text()).render(
        service_port=port, service_json_path=state
    )
    config = tmp_path / "nginx.conf"
    config.write_text(
        f"pid {pid}; error_log {tmp_path}/error.log; events {{}} "
        f"http {{ access_log off; client_body_temp_path {tmp_path}/body; "
        f"proxy_temp_path {tmp_path}/proxy; fastcgi_temp_path {tmp_path}/fastcgi; "
        f"uwsgi_temp_path {tmp_path}/uwsgi; scgi_temp_path {tmp_path}/scgi; "
        f"{server} }}\n"
    )
    process = subprocess.Popen(["nginx", "-p", str(tmp_path), "-c", str(config),
                                "-g", "daemon off;"])
    try:
        for _ in range(50):
            if pid.exists():
                break
            if process.poll() is not None:
                pytest.fail("nginx failed to start")
            time.sleep(0.1)
        assert pid.exists()
        subprocess.run(["sh", str(SCRIPT), str(state), str(pid)], check=True)
        assert json.loads(state.read_text()) == {"title": "demo", "uptime": 0}
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"http://127.0.0.1:{port}/service_data") as response:
            assert response.headers.get_content_type() == "application/json"
            assert json.load(response) == {"title": "demo", "uptime": 0}
    finally:
        process.terminate()
        process.wait(timeout=10)
