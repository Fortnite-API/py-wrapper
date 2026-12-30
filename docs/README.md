# Documentation

The documentation uses Sphinx and reStructuredText. Run these commands from the `docs` directory with [uv](https://docs.astral.sh/uv/). The `docs` group installs the theme and extensions.

## Local preview

```sh
uv run --locked --group docs --with sphinx-autobuild sphinx-autobuild . _build/html
```

## Production build

```sh
uv run --locked --group docs sphinx-build -b html -j auto -a -n -T -W --keep-going . _build/html
```
