import importlib


def test_modules_import():
    for m in ("config", "src.strategy", "src.market_data", "src.news_pipeline", "src.broker"):
        importlib.import_module(m)


def test_paper_mode_needs_no_login():
    from src.broker import RobinhoodBroker
    assert RobinhoodBroker(paper_trade=True).login() is True
