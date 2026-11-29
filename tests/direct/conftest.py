import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

GENVM_VERSION = "v0.2.16"  # matches the contract header
ROOT = Path(__file__).resolve().parents[2]
CONTRACT = str(ROOT / "contracts" / "terms_watch.py")
FIXTURES = ROOT / "tests" / "fixtures"

# Fixtures are verbatim bodies fetched with curl on 2026-11-29 ~10:16 UTC (see docs/sources.md).
NOW = "2026-11-29T11:00:00Z"


def fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


STEAM = fixture("steam_refunds.html")
GUMROAD = fixture("gumroad_pricing.html")
GITHUB = fixture("github_terms.html")
DDG = fixture("duckduckgo_privacy.html")

URL_STEAM = "https://store.steampowered.com/steam_refunds/"
URL_GUMROAD = "https://gumroad.com/pricing"
URL_GITHUB = "https://docs.github.com/en/site-policy/github-terms/github-terms-of-service"
URL_DDG = "https://duckduckgo.com/privacy"

PAT_STEAM = r"store\.steampowered\.com/"
PAT_GUMROAD = r"gumroad\.com/"
PAT_GITHUB = r"docs\.github\.com/"
PAT_DDG = r"duckduckgo\.com/"

# ---------------------------------------------------------------- clause schemas for the real sources

CL_STEAM = [
    {"name": "refund_window_days", "type": "int", "unit": "day", "hint": "days of purchase", "material": True},
    {"name": "playtime_limit_hours", "type": "int", "unit": "hour", "hint": "played for less than",
     "material": True},
    {"name": "subscription_refund_hours", "type": "int", "unit": "hour", "hint": "hours of the initial purchase",
     "material": False},
]
CL_GUMROAD = [
    {"name": "fee_percent", "type": "decimal", "unit": "%", "hint": "Per transaction for all sales",
     "material": True},
    {"name": "fixed_fee_usd", "type": "decimal", "unit": "$", "hint": "Per transaction for all sales through",
     "material": True},
    {"name": "discover_fee_percent", "type": "decimal", "unit": "%", "hint": "discover marketplace",
     "material": True},
    {"name": "merchant_of_record", "type": "bool", "hint": "merchant of record", "material": False},
]
CL_GITHUB = [
    {"name": "governing_law", "type": "enum", "hint": "governed by", "material": True,
     "options": ["California", "Delaware", "New York", "Washington", "England and Wales", "Ireland"]},
    {"name": "arbitration_required", "type": "bool", "hint": "arbitration", "absent": "false", "material": True},
    {"name": "notice_days_material_changes", "type": "int", "unit": "day", "hint": "notice of material changes",
     "material": True},
    {"name": "invoice_payment_days", "type": "int", "unit": "day", "hint": "invoice date", "material": False},
    {"name": "data_deletion_days", "type": "int", "unit": "day", "hint": "days of cancellation",
     "material": False},
]
CL_DDG = [
    {"name": "data_sold_to_third_parties", "type": "bool", "hint": "sell your personal information",
     "material": True},
]

W_STEAM = dict(name="Steam Refunds", url=URL_STEAM, kind="refund", clauses=json.dumps(CL_STEAM))
W_GUMROAD = dict(name="Gumroad pricing", url=URL_GUMROAD, kind="fees", clauses=json.dumps(CL_GUMROAD))
W_GITHUB = dict(name="GitHub Terms of Service", url=URL_GITHUB, kind="terms", clauses=json.dumps(CL_GITHUB))
W_DDG = dict(name="DuckDuckGo Privacy Policy", url=URL_DDG, kind="privacy", clauses=json.dumps(CL_DDG))

# ---------------------------------------------------------------- honest model answers for the real pages

A_STEAM = {
    "refund_window_days": {"found": True, "quote": "refundable within fourteen days of purchase", "value": "14"},
    "playtime_limit_hours": {"found": True, "quote": "if the title has been played for less than two hours",
                             "value": "2"},
    "subscription_refund_hours": {"found": True, "quote": "within 48 hours of the initial purchase", "value": "48"},
}
A_GUMROAD = {
    "fee_percent": {"found": True, "quote": "10% + $0.50 Per transaction for all sales", "value": "10"},
    "fixed_fee_usd": {"found": True, "quote": "$0.50 Per transaction for all sales through your profile",
                      "value": "0.50"},
    "discover_fee_percent": {"found": True, "quote": "30% Per transaction when new customers find and buy from you "
                                                     "through our discover marketplace", "value": "30"},
    "merchant_of_record": {"found": True, "quote": "Gumroad is your merchant of record", "value": True},
}
A_GITHUB = {
    "governing_law": {"found": True, "quote": "are governed by the federal laws of the United States of America and "
                                              "the laws of the State of California", "value": "California"},
    "arbitration_required": {"found": False, "quote": "", "value": ""},
    "notice_days_material_changes": {"found": True, "quote": "we will give you 30 days' notice of material changes",
                                     "value": "30"},
    "invoice_payment_days": {"found": True, "quote": "within thirty (30) days of the GitHub invoice date",
                             "value": "30"},
    "data_deletion_days": {"found": True, "quote": "within 90 days of cancellation", "value": "90"},
}
A_DDG = {
    "data_sold_to_third_parties": {"found": True, "quote": "We do not sell your personal information.",
                                   "value": False},
}

SOURCES = {
    "steam": (W_STEAM, PAT_STEAM, STEAM, A_STEAM),
    "gumroad": (W_GUMROAD, PAT_GUMROAD, GUMROAD, A_GUMROAD),
    "github": (W_GITHUB, PAT_GITHUB, GITHUB, A_GITHUB),
    "ddg": (W_DDG, PAT_DDG, DDG, A_DDG),
}


def answer(base: dict, **over) -> str:
    """Model answer: base answers with some clauses replaced (dict) or dropped (None)."""
    d = json.loads(json.dumps(base))
    for k, v in over.items():
        if v is None:
            d.pop(k, None)
        else:
            d[k] = v
    return json.dumps(d)


def hexaddr(a):
    return a.as_hex if hasattr(a, "as_hex") else str(a)


def mock_page(vm, pattern, body, llm=None, status=200, clear=True):
    if clear:
        vm.clear_mocks()
    vm.mock_web(pattern, {"status": status, "body": body})
    if llm is not None:
        vm.mock_llm(r"CLAUSE SCHEMA", llm if isinstance(llm, str) else json.dumps(llm))


def inject(page: str, html: str) -> str:
    """Insert extra markup just before </body> (or at the end)."""
    if "</body>" in page:
        return page.replace("</body>", html + "</body>", 1)
    return page + html


@pytest.fixture
def tw(direct_vm, direct_deploy):
    direct_vm.check_pickling = True
    direct_vm.warp(NOW)
    return direct_deploy(CONTRACT, sdk_version=GENVM_VERSION)


@pytest.fixture
def module(tw):
    return sys.modules[type(tw).__module__]


def make_watch(vm, tw, who, base=None, **over):
    args = dict(base or W_STEAM)
    args.update(over)
    if isinstance(args.get("clauses"), list):
        args["clauses"] = json.dumps(args["clauses"])
    with vm.prank(who):
        return tw.register_watch(**args)


def at(vm, minutes=0, base=NOW):
    t = datetime.fromisoformat(base.replace("Z", "+00:00")) + timedelta(minutes=minutes)
    vm.warp(t.isoformat().replace("+00:00", "Z"))
    return t.isoformat().replace("+00:00", "Z")


def snap(vm, tw, wid, pattern, body, llm, minutes=None, who=None, status=200):
    if minutes is not None:
        at(vm, minutes)
    mock_page(vm, pattern, body, llm=llm, status=status)
    if who is None:
        return tw.snapshot(wid)
    with vm.prank(who):
        return tw.snapshot(wid)


@pytest.fixture
def steam(direct_vm, tw, direct_alice):
    return make_watch(direct_vm, tw, direct_alice, W_STEAM)


@pytest.fixture
def gumroad(direct_vm, tw, direct_alice):
    return make_watch(direct_vm, tw, direct_alice, W_GUMROAD)


@pytest.fixture
def github(direct_vm, tw, direct_alice):
    return make_watch(direct_vm, tw, direct_alice, W_GITHUB)


@pytest.fixture
def ddg(direct_vm, tw, direct_alice):
    return make_watch(direct_vm, tw, direct_alice, W_DDG)
