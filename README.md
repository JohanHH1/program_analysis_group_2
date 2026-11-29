# Java array-bounds analysis

This project uses JPAMB to analyse Java methods for possible errors, with a focus on out-of-bounds array accesses. The static analyzer combines sign, interval, and list abstractions. When possible, it generates boundary inputs and runs them with the dynamic interpreter to check whether a warning can be reproduced.

Tree-sitter B is a separate syntactic analysis. It finds array accesses in Java source code and reports information such as their locations and index expressions. It does not feed locations into the static analyzer.

## Setup

The project needs Python 3.13 or newer, [uv](https://docs.astral.sh/uv/getting-started/installation/), and a C compiler for JPAMB's timer. Run the following commands from the repository root:

```sh
uv venv --python 3.13 .jpamb-eval
source .jpamb-eval/bin/activate
uv pip install --editable . --editable solutions/dynamic --editable solutions/static --editable solutions/syntactic
```

Check the existing benchmark files with:

```sh
jpamb checkhealth
```

You should see checks marked `[+] ok`. If a case is listed in the benchmark but missing from the available experiments, the health check reports the missing method.

## Run the static analysis

Run all benchmark methods:

```sh
jpamb analyse static-analysis
```

To run only methods in `Arrays`:

```sh
jpamb analyse --filter 'jpamb\.cases\.Arrays\.' static-analysis
```

### Choose an abstraction

A domain decides what information the static analysis tracks. Sign tracks whether numbers are negative, zero, or positive. Interval tracks their possible bounds. List tracks array lengths and contents. You can use these on their own or combine them.

The default is `sign+interval+list`. To choose another domain, put `JPAMB_DOMAIN=<value>` before the command:

| Value | Abstractions |
| --- | --- |
| `sign` | Sign |
| `interval` | Interval |
| `combined` or `sign+interval` | Sign + interval |
| `list` or `list-only` | List |
| `sign+list` | Sign + list |
| `interval+list` | Interval + list |
| `sign+interval+list` | Sign + interval + list |

For example, to compare sign alone with sign + interval on the array methods:

```sh
JPAMB_DOMAIN=sign jpamb analyse --filter 'jpamb\.cases\.Arrays\.' static-analysis
JPAMB_DOMAIN=sign+interval jpamb analyse --filter 'jpamb\.cases\.Arrays\.' static-analysis
```

Setting the value this way applies only to that command. Run the command without `JPAMB_DOMAIN` to use the default again. If you previously used `export JPAMB_DOMAIN=...`, run `unset JPAMB_DOMAIN` first.

The list abstraction tracks array lengths and possible contents. For short arrays with a known length, it can also track individual positions. It represents arrays, not Java's `List` collection.

### Boundary tests

Boundary testing is enabled by default. To run static analysis without it, pass `--no-boundary-tests` to the analyzer after `--`:

```sh
JPAMB_DOMAIN=sign+interval+list jpamb analyse --filter 'jpamb\.cases\.Arrays\.' -- static-analysis --no-boundary-tests
```

For an individual example, give the analyzer a non-null array of length five:

```sh
static-analysis 'jpamb.cases.Arrays.getElement:([II)I' --array-length 5
```

The output is quite long, but these are the lines to look for (some details are left out here):

```text
Candidate boundary inputs: [-2, -1, 3, 4]
Boundary test input=-2: ... outcome=out of bounds; ... confirmed bounds error=True
Boundary test input=-1: ... outcome=ok; ... confirmed bounds error=False
Boundary test input=3: ... outcome=ok; ... confirmed bounds error=False
Boundary test input=4: ... outcome=out of bounds; ... confirmed bounds error=True
ok;maybe
out of bounds;confirmed
```

The method adds 1 to the input before using it as an index. For an array of length five, `-2` and `4` therefore produce invalid indices. `confirmed` means a generated input caused an out-of-bounds error at the suspected access. `ok;maybe` means the method may also finish normally.

The generator needs a known array length and only handles some index expressions, so it cannot confirm every warning. A `maybe` result is a possible outcome, not proof that it occurs.

## Run the syntactic analysis

```sh
jpamb analyse --filter 'jpamb\.cases\.Arrays\.' syntactic-treesitter-b
```

Remove the filter to run it on all benchmark methods. To inspect one method directly:

```sh
syntactic-treesitter-b 'jpamb.cases.Arrays.varOutOfBounds:(I)I'
```

One line of its output is:

```text
array access: array [index] index expression: i + 1 array length: 3 classification: maybe line 154, column 12
```

This tells you where the access is, what index it uses, and that it may be out of bounds. The line number can change if the Java file changes.

## Tests

Install pytest in the active environment and run the project tests:

```sh
uv pip install pytest
python -m pytest solutions/static/tests solutions/syntactic/tests -q
```

For more on JPAMB and its commands, see the [documentation](docs/).
