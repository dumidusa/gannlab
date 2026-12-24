import pandas as pd
import pytest
from fastapi.testclient import TestClient

from gannlab.cli import main
from gannlab.web import app

client = TestClient(app)
DATES = dict(start="2026-02-01", end="2026-02-28")


def test_page_and_setup():
    assert "gannlab" in client.get("/").text
    assert len(client.get("/api/setup").json()["tools"]) == 12


def test_events_match_the_download():
    r = client.get("/api/events", params=DATES | {"tool": "declination"}).json()
    lines = client.get("/api/events.csv", params=DATES | {"tool": "declination"}).text.strip().splitlines()
    assert r["total"] == len(r["rows"]) == len(lines) - 1 == 4


def test_sky_with_birth_chart():
    r = client.get("/api/sky", params=dict(time="2026-02-12T13:00:00+00:00", birth="1974-12-31 10:00")).json()
    for chart in (r["now"], r["birth"]):
        assert len(chart["bodies"]) == 12 and len(chart["houses"]) == 12


@pytest.mark.parametrize("query", [
    dict(tool="nothing"), dict(tool="birth-chart"), dict(tool="nodes", place="Mars"), dict(tool="nodes", end="2020-01-01")])
def test_errors_are_plain(query):
    r = client.get("/api/events", params=DATES | query)
    assert r.status_code == 400 and isinstance(r.json()["detail"], str)


def test_cli(tmp_path, capsys):
    out = tmp_path / "x.csv"
    main(["events", "nodes", "--from", "2026-02-01", "--to", "2026-03-01", "--out", str(out)])
    assert len(pd.read_csv(out)) == 4
    main(["square", "4500"])
    assert "4,772.33" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["events", "birth-chart", "--from", "2026-02-01", "--to", "2026-03-01"])
