import importlib.machinery
import importlib.util
import shutil
import socket
import subprocess
import urllib.request
import zipfile
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1] / "01-linux&tmux"
loader = importlib.machinery.SourceFileLoader("homework", str(SOURCE / "homework"))
spec = importlib.util.spec_from_loader(loader.name, loader)
homework = importlib.util.module_from_spec(spec)
loader.exec_module(homework)


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    shutil.copy(SOURCE / "server.py", tmp_path / "server.py")
    return tmp_path


@pytest.mark.parametrize("name", ["../outside", "A", "a;ls", "", "a" * 33])
def test_invalid_name(workspace, name):
    with pytest.raises(SystemExit) as error:
        homework.start_server(name, 8080)
    assert error.value.code == 1


def test_existing_directory_preserved(workspace):
    Path("other").mkdir()
    (Path("other") / "server.py").write_text("not managed")
    with pytest.raises(SystemExit) as error:
        homework.start_server("other", 8080)
    assert error.value.code == 1
    homework.stop_all()
    assert Path("other/server.py").read_text() == "not managed"


def test_external_port(workspace):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen()
        with pytest.raises(SystemExit) as error:
            homework.start_server("alpha", sock.getsockname()[1])
        assert error.value.code == 3
    assert not Path("alpha").exists()


def test_managed_port_and_archive(workspace, capsys, monkeypatch):
    monkeypatch.setattr(homework, "kill_server_process", lambda *args: None)
    for name, port in [("beta", 12345), ("alpha", 12346)]:
        Path(name).mkdir()
        (Path(name) / ".port").write_text(str(port))
        (Path(name) / ".window").write_text("@1")
        (Path(name) / "out.txt").write_text(name)
    with pytest.raises(SystemExit) as error:
        homework.start_server("gamma", 12345)
    assert error.value.code == 2
    homework.collect_all()
    assert capsys.readouterr().out == "=== server: alpha ===\n\nalpha\n\n=== server: beta ===\n\nbeta\n"
    homework.collect_all(zip_mode=True)
    with zipfile.ZipFile(next(Path(".").glob("out_*.zip"))) as archive:
        assert archive.namelist() == ["out_alpha.txt", "out_beta.txt"]
        assert archive.read("out_beta.txt") == b"beta"
    homework.stop_all()
    assert not Path("alpha").exists() and not Path("beta").exists()
    assert len(list(Path(".backup").glob("*.txt"))) == 2


def test_failed_tmux_cleans_up(workspace, monkeypatch):
    monkeypatch.setattr(homework, "tmux",
                        lambda *args: subprocess.CompletedProcess(args, 1, "", "failed"))
    with pytest.raises(SystemExit) as error:
        homework.start_server("alpha", 12346)
    assert error.value.code == 4
    assert not Path("alpha").exists()


def test_real_tmux(workspace, monkeypatch):
    if not shutil.which("tmux"):
        pytest.skip("tmux not installed")
    monkeypatch.setenv("TMUX_TMPDIR", str(workspace))
    monkeypatch.delenv("TMUX", raising=False)
    probe = homework.tmux("new-session", "-d", "-s", "probe", "sleep 30")
    if probe.returncode:
        pytest.skip(f"tmux cannot create a session: {probe.stderr.strip()}")
    homework.tmux("kill-session", "-t", "probe")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    try:
        homework.start_server("alpha", port)
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
            f"http://127.0.0.1:{port}/healthcheck"
        ) as response:
            assert response.read() == b"OK"
        assert homework.owned_window("alpha", Path("alpha/.window").read_text())
        homework.stop_server("alpha")
        assert not Path("alpha").exists()
        assert homework.tmux("has-session", "-t", "=homework").returncode != 0
    finally:
        homework.tmux("kill-server")


def test_owned_window_rejects_other_session_and_directory(workspace, monkeypatch):
    Path("alpha").mkdir()
    for result in [
        "other\talpha\t" + str(Path("alpha").resolve()),
        "homework\talpha\t/tmp/other",
        "homework\tother\t" + str(Path("alpha").resolve()),
    ]:
        monkeypatch.setattr(homework, "tmux", lambda *args:
                            subprocess.CompletedProcess(args, 0, result + "\n", ""))
        assert not homework.owned_window("alpha", "@1")
    monkeypatch.setattr(homework, "tmux", lambda *args:
                        subprocess.CompletedProcess(args, 0, "homework\talpha\t" +
                                                    str(Path("alpha").resolve()) + "\n", ""))
    assert homework.owned_window("alpha", "@1")


def test_http_failure_cleans_up(workspace, monkeypatch, capsys):
    import urllib.error

    calls = []

    def fake_tmux(*args):
        calls.append(args)
        if args[0] == "has-session":
            return subprocess.CompletedProcess(args, 1, "", "")
        return subprocess.CompletedProcess(args, 0, "@1\n", "")

    class Opener:
        def open(self, *args, **kwargs):
            raise urllib.error.HTTPError("http://localhost", 302, "Found", {}, None)

    monkeypatch.setattr(homework, "tmux", fake_tmux)
    monkeypatch.setattr(homework.time, "sleep", lambda *args: None)
    monkeypatch.setattr(homework.urllib.request, "build_opener", lambda *args: Opener())
    monkeypatch.setattr(homework, "kill_server_process",
                        lambda *args: calls.append(("stop", *args)))
    with pytest.raises(SystemExit) as error:
        homework.start_server("alpha", 12347)
    assert error.value.code == 4
    assert "Bad response code: 302" in capsys.readouterr().err
    assert ("stop", "alpha", "@1") in calls
    assert not Path("alpha").exists()


def test_server_http(workspace):
    import time

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen(["python3", "server.py", "--port", str(port)],
                               stdout=subprocess.DEVNULL)
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(50):
            try:
                with opener.open(f"http://127.0.0.1:{port}/healthcheck", timeout=1) as response:
                    assert response.status == 200 and response.read() == b"OK"
                break
            except OSError:
                time.sleep(0.1)
        else:
            pytest.fail("server did not start")
        with pytest.raises(urllib.error.HTTPError) as error:
            opener.open(f"http://127.0.0.1:{port}/missing", timeout=1)
        assert error.value.code == 404
    finally:
        process.terminate()
        process.wait(timeout=5)
