# paulocanas.org

Source of the personal academic website of Paulo Canas Rodrigues, built with [Quarto](https://quarto.org) and published with GitHub Pages at <https://www.paulocanas.org>.

## Editing

| What | Where |
|---|---|
| Home page, bio, current roles | `index.qmd` |
| News item | add a file to `news/posts/` (copy an existing one, change the date and text) |
| Publications | add a BibTeX entry to `publications/publications.bib` |
| Research, teaching, talks, service, CV | `research.qmd`, `teaching.qmd`, `talks.qmd`, `service.qmd`, `cv.qmd` |
| Full CV PDF | replace `files/CV_Paulo_Canas_Rodrigues.pdf` |
| Photo | put a square photo in `images/` and update `image:` in `index.qmd` |
| Menu, colours | `_quarto.yml`, `styles/` |

Every push to `main` rebuilds and publishes the site automatically (see `.github/workflows/publish.yml`).

### Publications

`publications/publications.bib` is the single source for the publications page. Before each render, `_scripts/bib2listing.py` converts it into the searchable list, labels each entry by type, and tags it with research topics based on words in the title (edit `TOPICS` in that script to change the tags). Entries you export from Google Scholar, ORCID or Zotero can be pasted in directly.

## Preview locally

Install Quarto and Python 3, then run:

```sh
quarto preview
```

## One-time setup

1. In the repository settings, under **Pages**, set the source to *Deploy from a branch*, branch `gh-pages`, folder `/ (root)`. The first push creates this branch.
2. Under **Pages → Custom domain**, enter `www.paulocanas.org`, and tick **Enforce HTTPS** once the certificate is ready.
3. At the domain registrar, set the DNS records (see below).

### DNS records for paulocanas.org

| Type | Name | Value |
|---|---|---|
| A | `@` | 185.199.108.153 |
| A | `@` | 185.199.109.153 |
| A | `@` | 185.199.110.153 |
| A | `@` | 185.199.111.153 |
| AAAA | `@` | 2606:50c0:8000::153 |
| AAAA | `@` | 2606:50c0:8001::153 |
| AAAA | `@` | 2606:50c0:8002::153 |
| AAAA | `@` | 2606:50c0:8003::153 |
| CNAME | `www` | paulocanas.github.io. |

Remove the old Google Sites records for `www` and `@` first.
