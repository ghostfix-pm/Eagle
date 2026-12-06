import datetime
from pathlib import Path

from src import scanmanager

RESULTS = [("192.168.1.1", [53, 80]), ("192.168.1.23", [])]
STAMP = datetime.datetime(2026, 12, 5, 14, 30, 12, 123456)


def test_render_console_matches_the_readme():
    assert scanmanager.render_console(RESULTS) == (
        "---------------192.168.1.1---------------\n"
        "--> ACTIVE: 53\n"
        "--> ACTIVE: 80\n"
        "---------------192.168.1.23---------------\n"
        "None"
    )


def test_render_console_handles_no_results():
    assert scanmanager.render_console([]) == ""


def test_render_markdown_matches_the_readme():
    assert scanmanager.render_markdown(RESULTS, STAMP) == (
        "# Eagle Scan: 2026-12-05 14:30:12.123456\n"
        "\n"
        "---\n"
        "## 192.168.1.1:\n"
        "---\n"
        "> ACTIVE: 53\n"
        "> ACTIVE: 80\n"
        "\n"
        "---\n"
        "## 192.168.1.23:\n"
        "---\n"
    )


def test_report_path_uses_the_timestamp(tmp_path):
    assert scanmanager.report_path(tmp_path, STAMP) == tmp_path / (
        "2026-12-05 14:30:12.123456.md"
    )


def test_save_report_writes_markdown(tmp_path):
    path = scanmanager.save_report(RESULTS, tmp_path / "scan.md", STAMP)
    assert path == tmp_path / "scan.md"
    assert path.read_text(encoding="utf-8") == scanmanager.render_markdown(
        RESULTS, STAMP
    )


def test_main_prints_and_can_decline_saving(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    answers = iter(["maybe", "n"])

    results = scanmanager.main(
        ["192.168.1.1"],
        [80],
        None,
        scanner=lambda ips, ports, timeout: RESULTS,
        input_fn=lambda _: next(answers),
        now_fn=lambda: STAMP,
    )

    output = capsys.readouterr().out
    assert results == RESULTS
    assert "--> ACTIVE: 80" in output
    assert "Please enter a valid argument" in output
    assert not list(Path(tmp_path).glob("*.md"))


def test_main_declines_saving_when_stdin_is_exhausted(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    def eof(_prompt):
        raise EOFError

    results = scanmanager.main(
        ["192.168.1.1"],
        [80],
        None,
        scanner=lambda ips, ports, timeout: RESULTS,
        input_fn=eof,
        now_fn=lambda: STAMP,
    )

    assert results == RESULTS
    assert "results were not saved" in capsys.readouterr().out
    assert not list(Path(tmp_path).glob("*.md"))


def test_main_saves_when_asked(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    calls = {}

    def fake_scanner(ips, ports, timeout):
        calls["arguments"] = (list(ips), list(ports), timeout)
        return RESULTS

    scanmanager.main(
        ["192.168.1.1"],
        [53, 80],
        12.5,
        scanner=fake_scanner,
        input_fn=lambda _: "yes",
        now_fn=lambda: STAMP,
    )

    assert calls["arguments"] == (["192.168.1.1"], [53, 80], 12.5)
    path = tmp_path / "2026-12-05 14:30:12.123456.md"
    assert path.exists()
    assert path.read_text(encoding="utf-8") == scanmanager.render_markdown(
        RESULTS, STAMP
    )
    assert "created successfully" in capsys.readouterr().out
