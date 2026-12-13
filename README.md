# media

Images, GIFs and other files shown in the READMEs and docs of my projects.
They live here so that re-recording a GIF or swapping a screenshot never
grows the projects' own repositories.

## Layout

One folder per project, named like its repository, and inside it one folder
per kind of file:

```
<project>/
  gif/     animated demos
  png/     screenshots and raster images
  svg/     diagrams, logos, icons
  video/   mp4 / webm clips
```

Only the folders a project needs exist. Current projects:

| Folder | Project | Contents |
| --- | --- | --- |
| [`asyncPrompts/`](asyncPrompts) | [asyncPrompts](https://github.com/ankitkumar746/asyncPrompts) | README GIFs (`gif/`) |
| [`utter/`](utter) | [utter](https://github.com/ankitkumar746/utter) | README demos (`svg/`, made by `svg/make.py` and `svg/make_demo.py`) |

## Files

- **Names:** lowercase-kebab, saying what the file shows (`topics.gif`,
  `sidebar-dark.png`).
- **Size:** keep GIFs small (a few MB at most; trim length, frame rate and
  colours), since a README loads every one of them on each visit. Prefer
  `svg/` for diagrams and `png/` for still screenshots.

## Linking a file

Link files at a fixed commit, not at `main`, so a re-recorded file gets a new
URL and no cache (GitHub's image proxy included) shows a stale one:

```
https://raw.githubusercontent.com/ankitkumar746/media/<commit>/<project>/<kind>/<file>
```

## Adding a project

1. Create `<project>/<kind>/` and add the files.
2. Add a row to the table above.
3. Commit, push, and link the files at that commit from the project.

## Licence

Each project's files are under that project's licence (asyncPrompts:
Apache-2.0; utter: AGPL-3.0-or-later).
