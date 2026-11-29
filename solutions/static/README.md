# Static analysis: sign, interval, and their reduced product

Run commands from the repository root using its Python environment:

```sh
source .jpamb-eval/bin/activate
jpamb analyse static-analysis
```

The default domain is `SignIntervalList` (sign + interval + list). Select a baseline explicitly without
editing code:

```sh
JPAMB_DOMAIN=sign jpamb analyse static-analysis
JPAMB_DOMAIN=interval jpamb analyse static-analysis
JPAMB_DOMAIN=combined jpamb analyse static-analysis
```

List tracking can also be selected independently or combined with the numeric
domains:

```sh
JPAMB_DOMAIN=list jpamb analyse static-analysis
JPAMB_DOMAIN=sign+list jpamb analyse static-analysis
JPAMB_DOMAIN=interval+list jpamb analyse static-analysis
JPAMB_DOMAIN=sign+interval+list jpamb analyse static-analysis
```

`list-only` is also accepted as an alias for `list`. The list heap tracks possible
lengths and integer or character array contents; short arrays with known length
can retain per-index information. Unknown references, weak updates, calls, and
loops can reduce precision. It does not model `java.util.List` or arbitrary Java.

The same selection applies to traces. A value such as `{+}@3:3` means that both
components describe the same integer: positive, and exactly 3.


## Tests and limitations

```sh
python -m pytest solutions/static/tests -q
```
