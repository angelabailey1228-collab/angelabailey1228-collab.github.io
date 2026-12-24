# Maintaining the project index

The source files live under [projects](https://github.com/angelabailey1228-collab/angelabailey1228-collab.github.io/tree/main/projects). One command rebuilds both the GitHub README and the GitHub Pages site. Python 3.10 or later is sufficient.

## Add a project

1. Run `python portfolio.py new` from the repository root. Choose a short, stable identifier such as `forecast-calibration`.
2. Edit the generated README. Describe the question, your role, the evidence, and the limits of the analysis. Include a runnable example when appropriate.
3. Update `project.json` when the finding or method changes. Use `analysis`, `model` or `quant` for `group`. Lower `order` values appear first within a group.
4. If the project includes a Python example, set `"demo": "demo.py"`. The runner uses the project folder as its working directory. An optional `results.csv` gets a data link automatically.
5. Run the build and checks below. Review the diff before committing the new folder, [README.md](README.md) and [index.html](index.html) together.

```bash
python portfolio.py build
python portfolio.py check
python -m unittest -q
python portfolio.py run
```

On Windows, [Add_Project.cmd](Add_Project.cmd) starts the prompts and [Refresh_Site.cmd](Refresh_Site.cmd) rebuilds and checks the site. Neither command publishes changes. The site deploys from the root of the main branch.

## Update a figure

Add a landscape `cover.png` to the project and include it in the project README with descriptive alt text. To pin it in the first of four slots, use the following command with your own identifier.

```bash
python portfolio.py feature sampling-audit 1
```

If the project is already pinned, the two slots swap. The order is stored in [featured.json](featured.json). The interactive chart reads the accuracy RMSE values from [results.csv](projects/sampling-audit/results.csv) at build time.

## Edit the layout

- [portfolio.py](portfolio.py) validates metadata and generates the repository index. The external team link lives in `TEAM`.
- [tools/template.html](tools/template.html) contains the page layout, chart and client-side filtering.
- [tools/build_site.py](tools/build_site.py) renders headings, paragraphs, lists, tables, code, bold text, links and local figures. Use one source line per paragraph.
- [test_portfolio.py](test_portfolio.py) checks selected numerical results and exercises the publishing tools in temporary directories.

## Review before publishing

Open the generated page and test its links. Check plots, exported documents and metadata as well as plain text. Publish only reviewed summaries, approved aggregates and synthetic examples. Keep raw records, identifiers, credentials, model weights and private research outside the repository.
