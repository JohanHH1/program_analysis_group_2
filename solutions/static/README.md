# Static analysis: sign, interval, and their reduced product

Run commands from the repository root using its Python environment:

```sh
source .venv/bin/activate
jpamb analyse static-analysis
```

The default domain is now `SignInterval`. Select a baseline explicitly without
editing code:

```sh
JPAMB_DOMAIN=sign jpamb analyse static-analysis
JPAMB_DOMAIN=interval jpamb analyse static-analysis
JPAMB_DOMAIN=combined jpamb analyse static-analysis
```

The same selection applies to traces. A value such as `{+}@3:3` means that both
components describe the same integer: positive, and exactly 3.


## Tests and limitations

```sh
python -m pytest solutions/static/tests -q
```