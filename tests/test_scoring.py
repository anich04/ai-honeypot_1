from ai_honeypot.scoring import score_event


def test_scores_admin_probe_higher_than_baseline() -> None:
    baseline = score_event("http", "GET /", {})
    admin_probe = score_event("http", "GET /admin.php", {})

    assert admin_probe.value > baseline.value
    assert any("/admin" in reason for reason in admin_probe.reasons)


def test_score_is_capped_at_100() -> None:
    score = score_event(
        "http",
        "GET /admin/.env?cmd=../../etc/passwd union select shadow",
        {"body": "masscan nmap " * 400},
    )

    assert score.value == 100

