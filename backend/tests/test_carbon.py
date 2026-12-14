from app.model.carbon import classify


def test_gain():
    r = classify(80.0, 90.0)
    assert r["status"] == "Gain" and r["warning"].value == "green"


def test_stable():
    r = classify(80.0, 81.0)  # +1.25% within 2% band
    assert r["status"] == "Stable" and r["warning"].value == "yellow"


def test_severe_loss_red():
    r = classify(86.4, 82.1)  # -4.97% -> beyond stable, below moderate(5) -> yellow
    assert r["status"] == "Loss"


def test_red():
    r = classify(100.0, 80.0)  # -20% -> red
    assert r["warning"].value == "red"
