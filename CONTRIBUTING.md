# Contributing

Thanks for helping improve Hangar.

1. Create a branch from `master`: `git checkout -b feat/short-description`.
2. Set up the project with the [development guide](docs/DEVELOPMENT.md).
3. Make your change. If you touch CSS or JavaScript, run `npm run build` in `frontend/` and commit the files it changes in `static/`.
4. Add or update tests, then run `python manage.py test`.
5. Open a pull request that explains **what** changed and **why**, with screenshots for UI changes.

## Commit messages

Use the imperative mood and keep the first line under 72 characters, for example `Add size variants to products`. Prefixes like `feat:`, `fix:` and `docs:` are welcome.

## Reporting bugs

Open an issue with the steps to reproduce, what you expected and what happened. Include the browser and screenshots for UI problems.
