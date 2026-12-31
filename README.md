# Galette icons

Drawings shared by [Galette](https://galette.eu), its plugins, its websites and its documentation, all drawn around the biscuit of the logo.

[The page of the drawings](https://galette.github.io/icons/) displays all of them, on a light and on a dark background, and can be searched in English and in French. It is `index.html`, built by `bin/catalogue`; its look comes from [the Galette theme](https://github.com/galette/theme-ghpages), loaded from its site.

| Directory | Use |
|---|---|
| `icons` | features, messages and pages, from 40 pixels |
| `plugins` | logos of the plugins, from 40 pixels |
| `small` | favicons and small sizes, down to 16 pixels |

The logo itself, and the images made for communication, are in [galette/com](https://github.com/galette/com).

## Use drawings in a project

There is nothing to install: drawings are copied in the project that uses them, and versioned with it. Python 3.10 or later is required to copy them, not to use them.

1. List the drawings in `.galette-icons.json`, at the root of the project:

   ```json
   {
       "icons": {
           "ui/images/icons/users.svg": "icons/users",
           "images/dark/users.svg": "icons/users@outline"
       }
   }
   ```

   The key is the file to write in the project, the value is the drawing. `@outline` adds the light outline large drawings need on a dark background; do not use it when a stylesheet can add it:

   ```css
   filter: drop-shadow(1px 0 0 #fff) drop-shadow(-1px 0 0 #fff) drop-shadow(0 1px 0 #fff) drop-shadow(0 -1px 0 #fff);
   ```

   Small drawings have their own outline. `@plain` removes it, `@yellow` and `@dark` put them on a square, such as `small/galette@yellow`. Drawings mostly made of black lines have no `@dark` variant.

2. From a clone of this repository, at the wanted version, copy them:

   ```sh
   bin/galette-icons sync /path/to/project
   ```

   The version is added to `.galette-icons.json`. Commit it along with the drawings.

3. Check in continuous integration that nobody has changed the copies. Use the version of `.galette-icons.json`:

   ```yaml
   - uses: galette/icons@1.3.0
   ```

To update, run `sync` again from a newer version. A drawing removed from the list is not removed from the project.

## Add or change a drawing

1. Follow the guidelines below, and add the file in its directory.
2. Describe it in `catalogue.json`: what it is for in English, then words to find it in French.
3. Run `bin/galette-icons lint`, `bin/catalogue` and `python3 -m unittest discover tests`.

To release, change `VERSION`, run `bin/catalogue`, then create a tag of the same name. A drawing that is renamed or removed breaks the projects using it: change the major version.

## Drawing guidelines

- Everything is drawn around the biscuit of the logo. It plays a part in the object (a wheel, a head, a dial, a stamp), it is not a decoration. It is always whole and round, unless being broken or eaten is the subject.
- One to three ideas per drawing, depending on the subject (a map and a pin; a box, arrows and the biscuit), that can be recognized without any text; letters and digits are only for drawings about languages and numbers. Never the logo of a company.
- Large drawings (`icons`, `plugins`): `viewBox="0 0 128 128"`, black lines, 4 wide, round caps and joins. Use them from 40 pixels.
- Small drawings (`small`): `viewBox="0 0 32 32"`, lines 2.4 wide, fewer details and a light outline. They can be read down to 16 pixels.
- The biscuit is made of two ellipses in large drawings, of a single one in small drawings, turned by -38 degrees; its height is 0.9 times its width. Gradients go from `#f0a015` to `#ffd585` on top, and from `#ffd585` to `#e8960c` below.
- Lines are `#000`, dark parts `#242424`, light parts white, details `#b9bcbe` and shaded faces `#d9dadb`. Red `#d8432e`, blue `#2f86b5`, green `#1f8f5f` and yellow `#ffb619` are small touches. Glass and ice are `#eaf6fb`. Colour is never the only way to tell a state.
- On a dark background, a drawing needs a light outline.
- Files are named in English after what they are for (`reminders`), not after what they show (`bell`). Another drawing for the same use has a suffix (`registration-rosette`).
- Add a drawing here first: copies are never changed in projects.

## License

GPLv3, see `LICENSE`. The drawings for HelloAsso, PayPal and Stripe are original ones, not the logos of those companies.
