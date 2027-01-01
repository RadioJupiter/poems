# Poems by RadioJupiter

A static poetry website for GitHub Pages. The site is generated into the repository root, so GitHub Pages can serve it directly from the **main** branch and **/(root)** folder.

## Adding a poem

1. Create a Markdown (`.md`) or plain text (`.txt`) file in `poems/`, for example `poems/evening-star.md`:

   ```markdown
   ---
   title: Evening Star
   date: 2027-01-02
   ---
   The first line of your poem.
   Another line in the same stanza.

   A new stanza begins after a blank line.
   ```

2. Save it as UTF-8. `title` and `date` (in `YYYY-MM-DD` format) are required.
3. Build the site with Python 3.9 or later. No packages are needed:

   ```sh
   python3 build.py
   ```

4. Commit both the poem and the generated HTML, then push to `main`:

   ```sh
   git add .
   git commit -m "Add Evening Star"
   git push
   ```

The filename determines the page address: `poems/evening-star.md` becomes `evening-star.html`. The home page lists the newest poems first. To edit or remove a poem, edit or delete its file in `poems/` and run the build again.

Poems are displayed exactly as written. A single line break stays a line break, and a blank line starts a new stanza. Markdown formatting is not applied to the poem text, so asterisks, underscores, and other punctuation remain unchanged. Files in `poems/` whose names begin with an underscore are ignored, which is useful for drafts.

### Optional front matter

```yaml
slug: evening-star
image: assets/images/evening-star.jpg
image_alt: Describe the image here.
```

- `slug` chooses a different page address. The names `index`, `about`, and `404` are reserved.
- `image` adds a banner above the poem and an illustration on the home page. Store compressed images in `assets/images/`; `image_alt` is required when an image is used.
- If a JPEG named `name.jpg` has a matching `name.webp`, the site uses the WebP version in supported browsers. A matching `name-800.webp` can also be supplied if the original is 1600 pixels wide.
- `glossary: greek` adds the short Greek glossary used by LampBlack.

Edit the About page in `about.md`, and edit colors and layout in `assets/style.css`.

## Preview locally

```sh
python3 build.py
python3 -m http.server 8000
```

Open http://localhost:8000. Do not edit the generated HTML directly; change the source files and rebuild instead.

## Publishing

To publish, choose **Settings → Pages → Deploy from a branch**, then select **main** and **/(root)**. The empty `.nojekyll` file tells GitHub Pages to serve the generated files as they are.

## Credits

Fonts are Cormorant Garamond, EB Garamond, and Jost, bundled under the SIL Open Font License; see `assets/fonts/`.
