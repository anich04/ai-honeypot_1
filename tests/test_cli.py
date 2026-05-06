from ai_honeypot.cli import main


def test_db_argument_after_subcommand(tmp_path) -> None:
    db_path = tmp_path / "custom.db"

    exit_code = main(["init-db", "--db", str(db_path)])

    assert exit_code == 0
    assert db_path.exists()

