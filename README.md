# Vietnamese Lark and Dola Library

A single-page index of Lark and Dola enablement docs for partners and customers in Vietnam.
Each card links to the source document on Lark. The page itself is only the table of contents.

Live: https://nixthinh-bit.github.io/lark-vn-library/

Tiếng Việt: [README.vi.md](README.vi.md)

## Updating

Content lives in `content.json`, not in the HTML. To add or change a document:

1. Edit `content.json`: a document entry has title, description, audience, level, language,
   read time, a `shared` flag, and a `created` date (YYYY-MM-DD, the wiki node's creation date).
   Cards in each group are sorted newest first by `created`.
   `products` (`lark`, `dola`, or both) decides the card's label and which side of the All / Lark / Dola switch shows it.
   `meta.featured` lists the docs that lead the card fan, in order. You can also add a new entry or a whole new group.
2. Rebuild:

   ```
   python3 build.py
   ```

   This reads `content.json` and overwrites `index.html`. The header counts recalculate on their own.

`build.py` only needs editing to change colours or add a new section layout.

## Files

| File | Role |
|---|---|
| `index.html` | Generated page. This is what GitHub Pages serves. |
| `content.json` | All content: groups, documents, metadata. |
| `build.py` | Generator. `python3 build.py` regenerates `index.html`. |

## Layout

One page for both products. `#lark` and `#dola` are shareable links that open it filtered to one product;
section links such as `#gia-tri` still work. Three layouts: a positioning pair with a "when to use which"
block, a card grid with optional tabs, and a dark support band.

One self-contained file. No CDN, no external fonts, no network calls, so it renders the
same inside a Lark preview.
