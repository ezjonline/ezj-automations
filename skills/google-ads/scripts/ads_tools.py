#!/usr/bin/env python3
"""Google Ads CLI for the google-ads Claude Code skill.

Reads and writes your own Google Ads accounts through the official Google Ads API.
Every write is a dry run unless you pass --confirmed, and every write (dry run,
applied or failed) lands in ~/.google-ads-skill/logs/ with the before and after
state, so anything can be undone.

Setup:
    python ads_tools.py setup                 create ~/.google-ads-skill and check credentials
    python ads_tools.py accessible-accounts   list every account your login can reach
    python ads_tools.py add-account --key acme --name "Acme Plumbing" --customer-id 123-456-7890
    python ads_tools.py list-accounts

Read (safe, never changes anything):
    campaigns · keywords · search-terms · landing-pages · report · recent-changes

Write (dry run without --confirmed):
    pause-keyword · enable-keyword · remove-keyword · add-keyword · set-keyword-bid
    set-campaign-status · set-campaign-budget · add-negative

Output is JSON by default. Use --format text for a plain dump.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gads import config  # noqa: E402


# ---------- helpers ----------

def _emit(result, fmt: str = "json") -> None:
    if fmt == "json":
        print(json.dumps(result, default=str, indent=2))
    elif isinstance(result, list):
        for row in result:
            print(row)
    else:
        print(result)


def _resolve_account(key: str) -> tuple[str, str, str | None]:
    """Return (customer_id, display_name, login_customer_id_override)."""
    accounts = config.load_accounts()
    k = config.normalize_key(key)
    if k in accounts:
        a = accounts[k]
        return a["customer_id"], a["name"], a.get("login_customer_id")
    digits = config.strip_dashes(key)
    if digits.isdigit() and len(digits) == 10:
        for a in accounts.values():
            if a["customer_id"] == digits:
                return a["customer_id"], a["name"], a.get("login_customer_id")
    known = ", ".join(sorted(accounts)) or "none yet"
    sys.exit(
        f"Unknown account '{key}'. Saved accounts: {known}. "
        "Add one with: python ads_tools.py add-account --key <short-name> --name \"<name>\" --customer-id <id>"
    )


def _client_for(login_override: str | None):
    from gads.client import get_client
    return get_client(login_override)


# ---------- setup handlers ----------

def cmd_setup(args) -> None:
    config.ensure_home()
    missing = config.missing_env()
    accounts = config.load_accounts()
    try:
        import google.ads.googleads  # noqa: F401
        sdk = True
    except ImportError:
        sdk = False
    _emit({
        "home": str(config.HOME),
        "env_file": str(config.ENV_FILE),
        "accounts_file": str(config.ACCOUNTS_FILE),
        "log_dir": str(config.LOG_DIR),
        "google_ads_sdk_installed": sdk,
        "missing_credentials": missing,
        "has_manager_account_id": bool(config.load_env().get("GOOGLE_ADS_LOGIN_CUSTOMER_ID")),
        "saved_accounts": len(accounts),
        "ready": sdk and not missing and bool(accounts),
        "next_step": (
            "pip install -r requirements.txt" if not sdk else
            "Fill the missing credentials (see SKILL.md, Setup)" if missing else
            "Run accessible-accounts, then add-account for each one you manage" if not accounts else
            "Ready. Try: report --account <short-name>"
        ),
    }, args.format)


def cmd_accessible_accounts(args) -> None:
    client = _client_for(None)
    env = config.load_env()
    manager = config.strip_dashes(env.get("GOOGLE_ADS_LOGIN_CUSTOMER_ID", ""))
    out: list[dict] = []
    if manager:
        svc = client.get_service("GoogleAdsService")
        q = """
            SELECT customer_client.id, customer_client.descriptive_name,
                   customer_client.manager, customer_client.status, customer_client.level
            FROM customer_client
            WHERE customer_client.level <= 1
        """
        for batch in svc.search_stream(customer_id=manager, query=q):
            for row in batch.results:
                cc = row.customer_client
                out.append({
                    "customer_id": str(cc.id),
                    "name": cc.descriptive_name,
                    "manager": cc.manager,
                    "status": cc.status.name,
                })
    else:
        svc = client.get_service("CustomerService")
        resp = svc.list_accessible_customers()
        for rn in resp.resource_names:
            cid = rn.split("/")[-1]
            entry = {"customer_id": cid, "name": None}
            try:
                c2 = _client_for(cid)
                q = "SELECT customer.descriptive_name, customer.manager FROM customer LIMIT 1"
                for batch in c2.get_service("GoogleAdsService").search_stream(customer_id=cid, query=q):
                    for row in batch.results:
                        entry["name"] = row.customer.descriptive_name
                        entry["manager"] = row.customer.manager
            except Exception as e:  # account may be cancelled or need a manager login
                entry["error"] = str(e).splitlines()[0][:200]
            out.append(entry)
    _emit(out, args.format)


def cmd_add_account(args) -> None:
    accounts = config.load_accounts()
    key = config.normalize_key(args.key)
    accounts[key] = {
        "name": args.name,
        "customer_id": config.strip_dashes(args.customer_id),
        "notes": args.notes or "",
    }
    if args.login_customer_id:
        accounts[key]["login_customer_id"] = config.strip_dashes(args.login_customer_id)
    config.save_accounts(accounts)
    _emit({"saved": key, **accounts[key]}, args.format)


def cmd_list_accounts(args) -> None:
    _emit([{"key": k, **v} for k, v in config.load_accounts().items()], args.format)


# ---------- read handlers ----------

def cmd_campaigns(args) -> None:
    from gads.tools import campaigns as t
    cid, _, login = _resolve_account(args.account)
    _emit(t.fetch_campaign_performance(_client_for(login), cid, days=args.days), args.format)


def cmd_keywords(args) -> None:
    from gads.tools import keywords as t
    cid, _, login = _resolve_account(args.account)
    _emit(t.fetch_keyword_performance(_client_for(login), cid, days=args.days,
                                      only_active_campaigns=not args.all_campaigns), args.format)


def cmd_search_terms(args) -> None:
    from gads.tools import search_terms as t
    cid, _, login = _resolve_account(args.account)
    _emit(t.fetch_search_terms(_client_for(login), cid, days=args.days, top_n=args.top_n), args.format)


def cmd_landing_pages(args) -> None:
    from gads.tools import landing_pages as t
    cid, _, login = _resolve_account(args.account)
    _emit(t.fetch_campaign_landing_pages(_client_for(login), cid), args.format)


def cmd_report(args) -> None:
    from gads.tools import reports as t
    cid, _, login = _resolve_account(args.account)
    _emit(t.get_full_report(_client_for(login), cid, days=args.days,
                            only_active_campaigns=not args.all_campaigns, rank_n=args.rank_n), args.format)


def cmd_recent_changes(args) -> None:
    from gads.tools import change_log as t
    cid, _, _ = _resolve_account(args.account)
    _emit(t.get_recent_changes(cid, limit=args.limit,
                               only_applied=not args.include_failed_and_dryrun), args.format)


# ---------- write handlers ----------

def _write_ctx(args):
    cid, label, login = _resolve_account(args.account)
    return _client_for(login), cid, label, not args.confirmed


def cmd_set_keyword_status(status: str):
    def handler(args) -> None:
        from gads import mutations
        client, cid, label, dry = _write_ctx(args)
        _emit(mutations.set_keyword_status(
            client, client_label=label, customer_id=cid,
            ad_group_id=args.ad_group_id, criterion_id=args.criterion_id,
            new_status=status, dry_run=dry,
        ), args.format)
    return handler


def cmd_add_keyword(args) -> None:
    from gads.tools import keyword_writes as t
    client, cid, label, dry = _write_ctx(args)
    _emit(t.add_keyword(
        client, client_label=label, customer_id=cid, ad_group_id=args.ad_group_id,
        text=args.text, match_type=args.match_type,
        cpc_bid_micros=args.cpc_bid_micros, dry_run=dry,
    ), args.format)


def cmd_set_keyword_bid(args) -> None:
    from gads.tools import keyword_writes as t
    client, cid, label, dry = _write_ctx(args)
    _emit(t.set_keyword_bid(
        client, client_label=label, customer_id=cid, ad_group_id=args.ad_group_id,
        criterion_id=args.criterion_id, cpc_bid_micros=args.cpc_bid_micros, dry_run=dry,
    ), args.format)


def cmd_set_campaign_status(args) -> None:
    from gads import mutations
    client, cid, label, dry = _write_ctx(args)
    _emit(mutations.set_campaign_status(
        client, client_label=label, customer_id=cid, campaign_id=args.campaign_id,
        new_status=args.status.upper(), dry_run=dry,
    ), args.format)


def cmd_set_campaign_budget(args) -> None:
    from gads import mutations
    client, cid, label, dry = _write_ctx(args)
    _emit(mutations.set_campaign_budget(
        client, client_label=label, customer_id=cid, campaign_id=args.campaign_id,
        new_daily_dollars=float(args.daily_dollars), dry_run=dry,
    ), args.format)


def cmd_add_negative(args) -> None:
    from gads import mutations
    from gads.tools import negatives as t
    client, cid, label, dry = _write_ctx(args)
    if args.scope == "campaign":
        if args.campaign_id is None:
            sys.exit("--campaign-id is required with --scope campaign")
        result = mutations.add_campaign_negative_keyword(
            client, client_label=label, customer_id=cid, campaign_id=args.campaign_id,
            text=args.text, match_type=args.match_type.upper(), dry_run=dry,
        )
    else:
        if args.ad_group_id is None:
            sys.exit("--ad-group-id is required with --scope ad_group")
        result = t.add_ad_group_negative_keyword(
            client, client_label=label, customer_id=cid, ad_group_id=args.ad_group_id,
            text=args.text, match_type=args.match_type.upper(), dry_run=dry,
        )
    _emit(result, args.format)


# ---------- parser ----------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ads_tools", description="Google Ads CLI for the google-ads Claude Code skill.")
    p.add_argument("--format", choices=["json", "text"], default="json")
    sub = p.add_subparsers(dest="cmd", required=True)

    def acct(sp):
        sp.add_argument("--account", "--client", dest="account", required=True,
                        help="Short name of a saved account (or its 10 digit customer id).")

    def confirm(sp):
        sp.add_argument("--confirmed", action="store_true",
                        help="Apply live. Without it the change is a dry run that is only logged.")

    sub.add_parser("setup", help="Create ~/.google-ads-skill and report what is missing.").set_defaults(func=cmd_setup)
    sub.add_parser("accessible-accounts", help="List every ad account your login can reach.").set_defaults(func=cmd_accessible_accounts)
    sub.add_parser("list-accounts", help="List saved accounts.").set_defaults(func=cmd_list_accounts)

    sp = sub.add_parser("add-account", help="Save an account under a short name.")
    sp.add_argument("--key", required=True)
    sp.add_argument("--name", required=True)
    sp.add_argument("--customer-id", required=True)
    sp.add_argument("--notes", default="")
    sp.add_argument("--login-customer-id", default=None,
                    help="Only if this account sits under a different manager than the one in .env.")
    sp.set_defaults(func=cmd_add_account)

    sp = sub.add_parser("campaigns", help="Per campaign performance.")
    acct(sp); sp.add_argument("--days", type=int, default=30)
    sp.set_defaults(func=cmd_campaigns)

    sp = sub.add_parser("keywords", help="Per keyword performance.")
    acct(sp); sp.add_argument("--days", type=int, default=30)
    sp.add_argument("--all-campaigns", action="store_true", help="Include paused campaigns.")
    sp.set_defaults(func=cmd_keywords)

    sp = sub.add_parser("search-terms", help="What people actually typed. The highest leverage report.")
    acct(sp); sp.add_argument("--days", type=int, default=30); sp.add_argument("--top-n", type=int, default=50)
    sp.set_defaults(func=cmd_search_terms)

    sp = sub.add_parser("landing-pages", help="Final URLs per campaign.")
    acct(sp); sp.set_defaults(func=cmd_landing_pages)

    sp = sub.add_parser("report", help="Campaigns plus best, worst and wasted spend keywords.")
    acct(sp); sp.add_argument("--days", type=int, default=30)
    sp.add_argument("--all-campaigns", action="store_true"); sp.add_argument("--rank-n", type=int, default=5)
    sp.set_defaults(func=cmd_report)

    sp = sub.add_parser("recent-changes", help="What this skill changed, newest first.")
    acct(sp); sp.add_argument("--limit", type=int, default=10)
    sp.add_argument("--include-failed-and-dryrun", action="store_true")
    sp.set_defaults(func=cmd_recent_changes)

    for name, status, helptext in [
        ("pause-keyword", "PAUSED", "Pause a keyword (reversible)."),
        ("enable-keyword", "ENABLED", "Re-enable a paused keyword."),
        ("remove-keyword", "REMOVED", "PERMANENTLY delete a keyword. Prefer pause-keyword."),
    ]:
        sp = sub.add_parser(name, help=helptext)
        acct(sp); sp.add_argument("--ad-group-id", type=int, required=True)
        sp.add_argument("--criterion-id", type=int, required=True); confirm(sp)
        sp.set_defaults(func=cmd_set_keyword_status(status))

    sp = sub.add_parser("add-keyword", help="Add a keyword to an ad group.")
    acct(sp); sp.add_argument("--ad-group-id", type=int, required=True); sp.add_argument("--text", required=True)
    sp.add_argument("--match-type", required=True, choices=["EXACT", "PHRASE", "BROAD"])
    sp.add_argument("--cpc-bid-micros", type=int, default=None); confirm(sp)
    sp.set_defaults(func=cmd_add_keyword)

    sp = sub.add_parser("set-keyword-bid", help="Change a keyword's max CPC bid (micros: $1.50 = 1500000).")
    acct(sp); sp.add_argument("--ad-group-id", type=int, required=True)
    sp.add_argument("--criterion-id", type=int, required=True)
    sp.add_argument("--cpc-bid-micros", type=int, required=True); confirm(sp)
    sp.set_defaults(func=cmd_set_keyword_bid)

    sp = sub.add_parser("set-campaign-status", help="Pause or enable a whole campaign.")
    acct(sp); sp.add_argument("--campaign-id", type=int, required=True)
    sp.add_argument("--status", required=True, choices=["ENABLED", "PAUSED", "enabled", "paused"]); confirm(sp)
    sp.set_defaults(func=cmd_set_campaign_status)

    sp = sub.add_parser("set-campaign-budget", help="Set a campaign's daily budget in dollars.")
    acct(sp); sp.add_argument("--campaign-id", type=int, required=True)
    sp.add_argument("--daily-dollars", type=float, required=True); confirm(sp)
    sp.set_defaults(func=cmd_set_campaign_budget)

    sp = sub.add_parser("add-negative", help="Add a negative keyword at campaign or ad group level.")
    acct(sp); sp.add_argument("--scope", required=True, choices=["campaign", "ad_group"])
    sp.add_argument("--campaign-id", type=int, default=None); sp.add_argument("--ad-group-id", type=int, default=None)
    sp.add_argument("--text", required=True)
    sp.add_argument("--match-type", default="PHRASE", choices=["EXACT", "PHRASE"],
                    help="PHRASE by default. Broad negatives are not allowed.")
    confirm(sp)
    sp.set_defaults(func=cmd_add_negative)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
