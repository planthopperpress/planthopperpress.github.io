# Updating Planthopper Press

Edit book information in `source/books.json`. The matching HTML fragment in `source/` holds the cover. For example, edit `assets/lasa-voma.svg` to change that illustration everywhere. Use the other HTML fragments for standalone content. Shared layout lives in `build.py`, with styling in `assets/press.css` and `assets/styles.css`.

Use a status beginning with “Coming” for upcoming books or “Out” for out-of-print books. “Available” shows a purchase placeholder until you set `purchase_url` to a full HTTPS link. Use `sample_url` for an excerpt. Leave optional fields empty until confirmed. Use YYYY-MM-DD for publication dates, a number for pages and a list of attributed quotes for reviews. All source files in this repository are public.

Run `python3 build.py` from this folder to rebuild all pages. When changing artwork, titles or author names, run `python3 previews.py` instead to also refresh sharing images using Chrome. Run `python3 check.py` and preview `index.html` before committing.

Review changes with `git status` and `git diff`. Stage the edited sources and generated pages with Git, then commit. Run `git push origin main` when ready to publish on GitHub Pages. Check the live site after deployment. Preserve CNAME and the public URL in source/url.txt.
