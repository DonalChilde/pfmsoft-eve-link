# Zensical Setup

Make sure to check [Zensical Docs](https://zensical.org/docs/get-started/) for changes.

## Steps to setup publishing docs

### 1. Init the project if needed

```bash
zensical new .
```

### 2. Edits to zensical.toml

```toml
[project]
site_name = "SITE_NAME"
site_description = "SITE_DESCRIPTION"
site_author = "SITE_AUTHOR"
site_url = "SITE_URL" # site_url = "https://DonalChilde.github.io/_PROJECT_NAME__"
repo_url = "REPO_URL" # repo_url = "https://github.com/DonalChilde/_PROJECT_NAME_"

# Plugins
[project.plugins.mkdocstrings.handlers.python]
inventories = ["https://docs.python.org/3/objects.inv"]
paths = ["src/pfmsoft"]

[project.plugins.mkdocstrings.handlers.python.options]
docstring_style = "google"
inherited_members = true
show_source = true
annotations_path = "source"
show_signature_annotations = true
```

### 3. Add Github Action with uv

publish to github pages

`.github/workflows/docs.yaml`

NOTE: Actions updated on 2026-12-17

```yaml
name: Documentation
on:
  push:
    branches:
      - master
      - main
permissions:
  contents: read
  pages: write
  id-token: write
jobs:
  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    steps:
      - uses: actions/configure-pages@45bfe0192ca1faeb007ade9deae92b16b8254a0d # v6.0.0
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - name: Set up uv
        uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2
        with:
          version: "latest"
          enable-cache: true
      - name: Set up Python
        run: uv python install
      - run: uv run zensical build --clean
      - uses: actions/upload-pages-artifact@184611a949513b20f61dfa428290541c8711cfdf # v5.0.1
        with:
          path: site
      - uses: actions/deploy-pages@368f82528645a54fb793d4d04e342629a3f51346 # v5.0.1
        id: deployment
```

### 4. Turn on Github Pages

In Settings-Pages, select source as Github Actions

### 5. Set doc site

In About set website as Github Pages, set display deployments.
