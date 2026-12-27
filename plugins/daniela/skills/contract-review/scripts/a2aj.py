#!/usr/bin/env python3
"""Look up Canadian law in the free A2AJ API (https://api.a2aj.ca). No key needed.

  a2aj.py search '"termination clause" unenforceable' [--laws] [--courts SCC,ONCA] [--newest] [--size N]
  a2aj.py law "SO 2002, c 30, Sched A" 7 [8 9 ...]
  a2aj.py case "2020 ONCA 391" [--find REGEX] [--all]
  a2aj.py cites "2020 ONCA 391"
  a2aj.py status 02c30       (official Ontario e-Laws status; the code is in the ontario.ca link)
  a2aj.py coverage

Queries leave this computer. Use general legal terms only: never names, addresses,
account numbers or text copied from the contract.
"""
import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://api.a2aj.ca/"
ELAWS = "https://www.ontario.ca/laws/api/v2/legislation/en/doc-search/statute/"
BINDING = {"SCC", "ONCA"}


def get(path, **params):
    return get_json(API + path + "?" + urllib.parse.urlencode(params))


def get_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "contract-review-skill"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except (urllib.error.URLError, TimeoutError) as error:
        sys.exit(f"LOOKUP FAILED: {error}. Report this as a research gap, not as 'no law found'.")


def fetch(citation, **params):
    # A2AJ spells schedules "Sched"; "Sch" returns nothing.
    citation = re.sub(r"\bSch\b\.?", "Sched", citation)
    results = get("fetch", citation=citation, **params).get("results") or [None]
    return results[0]


def not_found(what):
    print(f"UNVERIFIED: {what} was not found in A2AJ. It may still exist. Do not cite it from memory.")


def weight(dataset):
    return "binding in Ontario" if dataset in BINDING else "persuasive only in Ontario"


def search(args):
    params = {"query": args.query, "size": args.size}
    if args.laws:
        params["doc_type"] = "laws"
        params["dataset"] = "LEGISLATION-ON,REGULATIONS-ON,LEGISLATION-FED,REGULATIONS-FED"
    if args.courts:
        params["dataset"] = args.courts
    if args.newest:
        params["sort_results"] = "newest_first"
    results = get("search", **params).get("results") or []
    if not results:
        print("NO RESULTS. Try broader terms, then report the gap.")
    for r in results:
        label = "" if args.laws else f" [{weight(r['dataset'])}]"
        snippet = re.sub(r"\s+", " ", re.sub(r"</?em>", "", r.get("snippet") or ""))
        print(f"{r.get('citation_en')} | {r.get('name_en')} | {(r.get('document_date_en') or '')[:10]}{label}\n    {snippet[:300]}")


def law(args):
    with ThreadPoolExecutor(4) as pool:
        found = list(pool.map(lambda s: fetch(args.citation, doc_type="laws", section=s), args.sections))
    missing = False
    for section, r in zip(args.sections, found):
        if not r or not r.get("unofficial_text_en"):
            not_found(f"{args.citation}, s. {section}")
            missing = True
            continue
        link = (r.get("source_url_en") or "").replace("/laws/api/v2/legislation/en/doc-search/", "/laws/")
        print(f"## {r['name_en']}, {r['citation_en']}, s. {section}")
        print(f"Link: {link}\nVersion date: {(r.get('document_date_en') or '')[:10]}; copied {r['scraped_timestamp_en'][:10]}")
        print(r["unofficial_text_en"].strip() + "\n")
    return missing


def case(args):
    r = fetch(args.citation)
    if not r or not r.get("unofficial_text_en"):
        not_found(args.citation)
        return True
    text = r["unofficial_text_en"]
    print(f"## {r['name_en']}, {r['citation_en']} ({r['document_date_en'][:10]}) [{weight(r['dataset'])}]")
    print(f"Link: {r['url_en']}\nLength: {len(text)} characters\n")
    if args.find:
        hits = [p for p in text.split("\n") if re.search(args.find, p, re.I)]
        print("\n\n".join(hits) or f"No paragraph matches {args.find!r}.")
    elif args.all:
        print(text)
    else:
        print(text[:3000] + "\n...\nUse --find REGEX or --all. The outcome is usually near the end:\n..." + text[-3000:])


def cites(args):
    r = fetch(args.citation, include_citations="true", end_char=1)
    if not r:
        not_found(args.citation)
        return True
    citing = sorted(r.get("cases_citing_en") or [], reverse=True)
    print(f"{r['name_en']}: cited by {r.get('cases_citing_en_total', len(citing))} decisions in A2AJ, newest year first.")
    print("\n".join(citing))
    print("Ontario Superior Court and Small Claims decisions are missing from this list.")


def status(args):
    act = get_json(ELAWS + urllib.parse.quote(args.code))
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", act["content"])))
    print(f"{act['title']}\n{act['description']}")
    notes = re.findall(r"Note: This Act [^()]*\([^)]*\)|THIS ACT IS NOT YET IN FORCE[^.]*\.", text)
    print("\n".join(dict.fromkeys(notes)) or "No note about the whole Act's status. This alone does not prove it is in force.")


def coverage(args):
    for r in get("coverage")["results"]:
        if r["dataset"] in BINDING or r["dataset"].startswith("ON"):
            print(f"{r['dataset']} | {r['description_en']} | {r['earliest_document_date'][:4]} to {r['latest_document_date']} | {r['number_of_documents']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    p = commands.add_parser("search")
    p.add_argument("query")
    p.add_argument("--laws", action="store_true")
    p.add_argument("--courts")
    p.add_argument("--newest", action="store_true")
    p.add_argument("--size", type=int, default=8)
    p.set_defaults(run=search)
    p = commands.add_parser("law")
    p.add_argument("citation")
    p.add_argument("sections", nargs="+")
    p.set_defaults(run=law)
    p = commands.add_parser("case")
    p.add_argument("citation")
    p.add_argument("--find")
    p.add_argument("--all", action="store_true")
    p.set_defaults(run=case)
    p = commands.add_parser("cites")
    p.add_argument("citation")
    p.set_defaults(run=cites)
    p = commands.add_parser("status")
    p.add_argument("code")
    p.set_defaults(run=status)
    commands.add_parser("coverage").set_defaults(run=coverage)
    args = parser.parse_args()
    sys.exit(1 if args.run(args) else 0)


if __name__ == "__main__":
    main()
