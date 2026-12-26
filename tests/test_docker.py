import importlib.util
from pathlib import Path

import pymysql
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1] / "02-docker"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


filler = load("filler", "filler/filler.py")
web = load("web", "web/app.py")


def test_valid_csv():
    assert filler.read_csv(ROOT / "data.csv")
    assert all(isinstance(age, int) for _, age in filler.read_csv(ROOT / "data.csv"))


@pytest.mark.parametrize("data", [
    "name,x\nAlice,3\n", "name,age\n,3\n", "name,age\nAlice,abc\n",
    "name,age\nAlice,2147483648\n", "name,age\n",
    "name,age\n" + "x" * 256 + ",3\n",
])
def test_invalid_csv(tmp_path, data):
    path = tmp_path / "data.csv"
    path.write_text(data)
    with pytest.raises(ValueError):
        filler.read_csv(path)


def test_http_endpoints(monkeypatch):
    rows = [{"name": "Alice", "age": 20}]
    monkeypatch.setattr(web, "get_rows", lambda: rows)
    client = web.app.test_client()
    for path in ["/", "/data", "/api/data", "/get_data"]:
        response = client.get(path)
        assert response.status_code == 200 and response.json == rows
    assert client.get("/missing").status_code == 404


def test_http_db_failure(monkeypatch):
    def unavailable():
        raise pymysql.OperationalError("unavailable")
    monkeypatch.setattr(web, "get_rows", unavailable)
    monkeypatch.setattr(web, "get_connection", unavailable)
    client = web.app.test_client()
    assert client.get("/data").status_code == 503
    assert client.get("/health").status_code == 503


def test_compose_contract():
    services = yaml.safe_load((ROOT / "docker-compose.yaml").read_text())["services"]
    assert services["filler"]["depends_on"]["db"]["condition"] == "service_healthy"
    assert services["web"]["depends_on"]["filler"]["condition"] == "service_completed_successfully"
    assert services["db"]["environment"]["MARIADB_DATABASE"] == services["web"]["environment"]["DB_NAME"]
    assert "8000:8000" in services["web"]["ports"]
    assert not (ROOT / ".env").exists() or (ROOT / ".env.example").exists()


def test_filler_repeat_import(monkeypatch, capsys):
    """Проверка последовательных SQL-операций без внешнего сервера БД."""
    rows = set()

    class Connection:
        def cursor(self):
            return self

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, query, params=None):
            if "SELECT 1" in query:
                self.found = params in rows
            elif "INSERT INTO" in query:
                rows.add(params)

        def fetchone(self):
            return (1,) if self.found else None

        def commit(self):
            pass

        def close(self):
            pass

    monkeypatch.setattr(filler, "connect", Connection)
    monkeypatch.setenv("CSV_PATH", str(ROOT / "data.csv"))
    filler.main()
    filler.main()
    assert rows == set(filler.read_csv(ROOT / "data.csv"))
    assert "0 new rows inserted" in capsys.readouterr().out
