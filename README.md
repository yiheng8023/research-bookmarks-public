# research-bookmarks-public

English | [简体中文](README.zh-CN.md)

Public-safe bookmark catalogue and browser-importable HTML export.

**Choose an edition** · [English HTML](exports/research-engineering-bookmarks-public-en.html) · [简体中文 HTML](exports/research-engineering-bookmarks-public.html)

## Role

This repository owns and maintains its structured public sources, taxonomy,
deterministic browser exporter, aggregate report, and browser-importable
artifact.

## Current snapshot

- Both editions have 336 public links in the same order, across 17 categories and 72 subfolders.
- The baseline naming, classification, ownership, and redundancy review is in
  [the catalogue audit](docs/catalog-audit-2026-07-17.md).

## Core files

- `data/public-sources.json`: maintained public catalogue.
- `data/taxonomy.json`: public taxonomy.
- `data/labels.en.json`: English folder labels and bookmark titles where needed.
- `exports/`: browser-importable files in English and Simplified Chinese.
- `data/projection-report.json`: generated counts and boundary checks.

## Import into a browser

On the GitHub file page, use **Download raw file** to save the `.html` file.
Import either edition through your browser's bookmark manager. See the
[desktop browser guide](exports/README.md#import-the-file) for Chrome, Edge,
Firefox, and Safari on Mac. You can also open the HTML as a page and bookmark
individual sites.

## Occasional update

Run these commands only when the public catalogue changes:

Edit `data/public-sources.json` and its `counts.public_sources` when adding or
removing entries. Keep canonical titles clean and set `market_scope` for
regional variants; browser exports automatically label same-named variants.
Within each category, source order determines folder and link order in both editions.
Use public HTTPS URLs without credentials for all links, including evidence,
redirects and previous URLs. Omit non-HTTPS history rather than guessing an HTTPS URL.
When adding a folder or a Chinese-only title, add its English label in
`data/labels.en.json`. The build generates both editions from the same catalogue.

```bash
python -B scripts/build_public_bookmarks.py
python -B scripts/build_projection_report.py
python -B scripts/test_projection.py
python -B scripts/verify.py
python -B scripts/simulate_user_flow.py
```

CI uses `--check` on both generators, so stale exports or reports fail validation.

## Privacy and contributions

Prefer the official publisher, product site, documentation, or canonical
project repository. A third-party link needs an identifiable publisher or
maintainer and enough evidence to judge its reliability for the intended use.
Check the destination and purpose before admitting a source. The catalogue
links to the source and leaves its content and assets with the publisher.

`brand_verified` identifies the publisher, project or service brand from linked
evidence. Only `legal_entity_verified` identifies a confirmed legal entity.
URL health is a separate observation; automated access may be limited.

Use a plain-text **To review** entry for a genuine coverage gap. Add the link
to the shared catalogue once the admission review is complete.

- **To review** · Chinese-language graph database vendor resources. Recheck
  the certificate compatibility of the existing vendor link across clients
  and look for an official alternative if needed.

`research-bookmarks` may propose reviewed public-safe candidates, but this
repository decides what it admits. Do not submit raw private bookmarks, folder
paths, browsing history, account or session data, credentials, private notes,
or local URLs. Small source and taxonomy corrections can be proposed through a
normal GitHub issue or pull request; this project has no formal support or
release schedule. Security and privacy reports should follow [SECURITY.md](SECURITY.md).

## Sponsor

Sponsorship is voluntary and supports occasional maintenance. It does not buy
support priority, source admission, features, releases, or technical influence.

- CNY: scan the WeChat Pay or Alipay code below.
- Other supported currencies: use the
  [PayPal payment link](https://www.paypal.com/ncp/payment/LNTF8KXGJXMZY).

Verify the displayed recipient before confirming a payment.

<table>
  <tr>
    <td align="center"><strong>WeChat Pay (CNY)</strong><br><img src="docs/assets/sponsoring/wechat-pay.png" alt="WeChat Pay sponsorship QR code" width="280"></td>
    <td align="center"><strong>Alipay (CNY)</strong><br><img src="docs/assets/sponsoring/alipay.png" alt="Alipay sponsorship QR code" width="280"></td>
  </tr>
</table>
