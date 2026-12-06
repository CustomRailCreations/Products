#!/usr/bin/env python3
"""Publish the help pages kept in this repo (shopify/) to Shopify pages on customrailcreations.com.

The text is reviewed here by pull request; this script renders each Markdown source to HTML and
creates or updates the Shopify page with the fixed handle below (Admin GraphQL pageCreate / pageUpdate).

  python3 tools/publish_shopify.py            dry run: render, check links, show what would change
  python3 tools/publish_shopify.py --apply    back up existing page bodies, write, then read back and verify

Credentials are never stored in this repo: the script uses the store client in
~/.claude/skills/sync-stores/sync_stores.py (override with CRC_SYNC_STORES), which reads them from the
macOS Keychain at run time. Needs the Python "markdown" package.
"""
import json, os, re, sys
from datetime import date

import markdown
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://customrailcreations.com"
BACKUP_DIR = os.path.expanduser(f"~/crc/backups/shopify-{date.today().isoformat()}-help-pages")

# source file (under shopify/) -> Shopify page handle. Handles are fixed: the app and old links use them.
PAGES = {
    "help/pixel-xpress-help.md": "pixel-xpress-help",
    "help/getting-started.md": "pixel-xpress-help-getting-started",
    "help/mobile-app.md": "pixel-xpress-help-mobile-app",
    "help/display-buttons.md": "pixel-xpress-help-display-buttons",
    "help/power.md": "pixel-xpress-help-power",
    "help/update-over-wifi.md": "pixel-xpress-help-update-over-wifi",
    "help/troubleshooting.md": "pixel-xpress-help-troubleshooting",
    "help/repair-with-flasher.md": "pixel-xpress-help-repair-with-flasher",
}
# Shopify pages this script must never create or change: owned elsewhere, or retired.
# icbm-launch-animation was retired 2026-12-06 (D233): the page is unpublished (kept, not deleted) and a
# URL redirect sends /pages/icbm-launch-animation to the help center. Animations are bought only in the
# app's Animation shop through Apple (requirement APP-92), so a web page with nothing to buy confused buyers.
PROTECTED = {"pixel-xpress", "pixel-xpress-usb", "pixel-xpress-app-privacy", "icbm-launch-animation"}

LINK = re.compile(r'href="([^"#:]+\.md)(#[^"]*)?"')


def page_url(handle):
    return f"{SITE}/pages/{handle}"


def render(src):
    """Return (title, body_html, heading ids) for one source file."""
    text = open(os.path.join(ROOT, "shopify", src), encoding="utf-8").read()
    m = re.match(r"#\s+(.+)\n", text)
    if not m:
        sys.exit(f"{src}: must start with '# Title'")
    title, text = m.group(1).strip(), text[m.end():]
    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"])
    body = md.convert(text)
    ids = set(re.findall(r'id="([^"]+)"', body))
    by_name = {os.path.basename(k): v for k, v in PAGES.items()}

    def fix(m):
        name, anchor = os.path.basename(m.group(1)), m.group(2) or ""
        if name not in by_name:
            sys.exit(f"{src}: link to {m.group(1)} is not a published page")
        return f'href="{page_url(by_name[name])}{anchor}"'

    return title, LINK.sub(fix, body), ids


def check_anchors(rendered):
    ok = True
    for src, (_, body, _) in rendered.items():
        for handle, anchor in re.findall(re.escape(SITE) + r"/pages/([\w-]+)#([\w-]+)", body):
            target = next(s for s, h in PAGES.items() if h == handle)
            if anchor not in rendered[target][2]:
                print(f"BROKEN ANCHOR {src}: /pages/{handle}#{anchor}")
                ok = False
        if re.search(r'href="(?!https?:|mailto:|#)', body):
            print(f"RELATIVE LINK left in {src}")
            ok = False
    return ok


def shopify():
    sys.path.insert(0, os.environ.get("CRC_SYNC_STORES", os.path.expanduser("~/.claude/skills/sync-stores")))
    argv, sys.argv = sys.argv, sys.argv[:1]  # sync_stores reads sys.argv at import
    import sync_stores
    sys.argv = argv
    return sync_stores.Shopify()


GET = """query($q: String!) { pages(first: 5, query: $q) { nodes { id handle title body isPublished } } }"""
CREATE = """mutation($page: PageCreateInput!) { pageCreate(page: $page) {
    page { id handle } userErrors { field message } } }"""
UPDATE = """mutation($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) {
    page { id handle } userErrors { field message } } }"""


class _Tokens(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []

    def handle_starttag(self, tag, attrs):
        self.out.append(("<", tag, tuple(sorted(attrs))))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        self.out.append(("/", tag))

    def handle_data(self, data):
        data = " ".join(data.split())
        if data:
            self.out.append(("t", data))


def same_html(a, b):
    """Shopify re-serializes page HTML (<hr /> -> <hr>, line breaks inside <li>), so compare tags,
    attributes and text with whitespace collapsed rather than the raw strings."""
    ta, tb = _Tokens(), _Tokens()
    ta.feed(a or "")
    tb.feed(b or "")
    return ta.out == tb.out


def get_page(s, handle):
    nodes = s.q(GET, q=f"handle:{handle}")["pages"]["nodes"]
    return next((n for n in nodes if n["handle"] == handle), None)


def main():
    apply = "--apply" in sys.argv
    assert not PROTECTED & set(PAGES.values()), "a protected handle is in PAGES"
    rendered = {src: render(src) for src in PAGES}
    if not check_anchors(rendered):
        sys.exit("Fix the links above first; nothing was written.")
    s = shopify()
    existing = {h: get_page(s, h) for h in PAGES.values()}
    if apply:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        for h, p in existing.items():
            if p:
                with open(os.path.join(BACKUP_DIR, f"{h}.json"), "w", encoding="utf-8") as f:
                    json.dump(p, f, indent=2)
    failed = False
    for src, handle in PAGES.items():
        title, body, _ = rendered[src]
        old = existing[handle]
        if old and same_html(old["body"], body) and old["title"] == title and old["isPublished"]:
            print(f"same     {page_url(handle)}")
            continue
        action = "update" if old else "create"
        print(f"{action:8} {page_url(handle)}  ({title}, {len(body)} chars)")
        if not apply:
            continue
        page = {"title": title, "body": body, "isPublished": True}
        if old:
            r = s.q(UPDATE, id=old["id"], page=page)["pageUpdate"]
        else:
            r = s.q(CREATE, page=dict(page, handle=handle))["pageCreate"]
        if r["userErrors"] or not r["page"] or r["page"]["handle"] != handle:
            print(f"  ERROR {r}")
            failed = True
            continue
        back = get_page(s, handle)
        if not back or not same_html(back["body"], body) or back["title"] != title or not back["isPublished"]:
            print("  VERIFY FAILED: the page read back differs from what was sent")
            failed = True
        else:
            print("  verified")
    if apply:
        print(f"backups of pages that existed: {BACKUP_DIR}")
    else:
        print("dry run: nothing written (add --apply)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
