"""Preserve the native chart dependency lifecycle correction: instance-owned frappe-charts component configs.

frappe-charts' getComponent() assigns each chart's constants and getData onto the one shared component config, so the
last chart built on a page owns every other chart's component callbacks (upstream frappe/charts still mutates the shared
object, through the version commit Frappe 16.60.2 locks and on master). The copy below gives each chart its own config. Chart
presentation (colours, sizes) is the apps' own: the former Nexum Air ECharts wrapper is retired (owner decision
2026-11-23: Frappe's own chart colours and sizing).

  patch-dependencies.py <bench root>        patch the installed frappe-charts in place (reviewed versions only)
  patch-dependencies.py --review <package>  print the review record of an installed frappe-charts package (read-only)
"""
import hashlib
import json
from pathlib import Path
import re
import sys

SRC = 'src/js/objects/ChartComponents.js'
SRC_SHARED = '\tlet config = componentConfigs[keys[0]];'
SRC_OWNED = '\tlet config = { ...componentConfigs[keys[0]] };'
# A dist bundle's minified getComponent statement: <config>=<map>[<keys>[0]];return Object.assign(<config>,{constants:..,getData:..})
DIST_STATEMENT = re.compile(r'([\w$]+)=([\w$]+)\[([\w$]+)\[0\]\];return Object\.assign\(\1,\{constants:([\w$]+),getData:([\w$]+)\}\)')
DIST = ('frappe-charts.esm.js', 'frappe-charts.umd.js', 'frappe-charts.cjs.js')
# The reviewed installed packages, keyed by package.json version (data, beside this file): see its "purpose".
REVIEWED_FILE = Path(__file__).resolve().parent / 'frappe-charts-reviewed.json'


def reviewed():
    """{version: {'src': sha256, 'dist': {bundle: (sha256, statement)} or None}}."""
    doc = json.loads(REVIEWED_FILE.read_text())
    if doc.get('schema') != 1:
        raise RuntimeError('Native chart dependency review record schema')
    return {version: {'src': row['src'],
                      'dist': None if row['dist'] is None else {name: (d['sha256'], d['statement']) for name, d in row['dist'].items()}}
            for version, row in doc['versions'].items()}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def owned_statement(shared):
    """The dist statement with each chart's own copy of the shared component config."""
    match = DIST_STATEMENT.fullmatch(shared)
    if match is None:
        raise RuntimeError('Unreviewable native chart dependency statement: ' + shared)
    config, table, keys, constants, data = match.groups()
    return f'{config}=Object.assign({{}},{table}[{keys}[0]]);return Object.assign({config},{{constants:{constants},getData:{data}}})'


def package_dir(root):
    return Path(root) / 'apps/frappe/node_modules/frappe-charts'


def review_of(package):
    """-> (version, record) of a fully reviewed installed package; refuses an unreviewed version or a pending record."""
    version = json.loads((Path(package) / 'package.json').read_text())['version']
    record = reviewed().get(version)
    if record is None:
        raise RuntimeError('Review native chart dependency version: frappe-charts ' + version)
    if record['dist'] is None:
        raise RuntimeError('Review native chart dependency dist bundles: frappe-charts ' + version
                           + ' (record the --review output of the installed package)')
    return version, record


def prepare(root):
    """-> {path: patched text} for the installed package under the bench root; every input hash and anchor checked first."""
    package = package_dir(root)
    _version, record = review_of(package)
    components = package / SRC
    if sha(components) != record['src']:
        raise RuntimeError('Review native chart dependency source drift')
    text = components.read_text()
    if text.count(SRC_SHARED) != 1:
        raise RuntimeError('Native chart component anchor changed')
    prepared = {components: text.replace(SRC_SHARED, SRC_OWNED)}
    for name, (digest, shared) in record['dist'].items():
        path = package / 'dist' / name
        if sha(path) != digest:
            raise RuntimeError('Review native chart dependency entrypoint drift: ' + name)
        text = path.read_text()
        if text.count(shared) != 1:
            raise RuntimeError('Native chart dependency entrypoint anchor changed: ' + name)
        prepared[path] = text.replace(shared, owned_statement(shared))
    return prepared


def survey(package):
    """The review record of an installed package (read-only): hashes, the SRC anchor count and every dist statement."""
    package = Path(package)
    src = package / SRC
    return {'version': json.loads((package / 'package.json').read_text())['version'],
            'src': sha(src), 'src_anchor_count': src.read_text().count(SRC_SHARED),
            'dist': {name: {'sha256': sha(package / 'dist' / name),
                            'statements': [m.group(0) for m in DIST_STATEMENT.finditer((package / 'dist' / name).read_text())]}
                     for name in DIST}}


if __name__ == '__main__':
    if sys.argv[1] == '--review':
        print(json.dumps(survey(sys.argv[2]), indent=1, sort_keys=True))
        sys.exit(0)
    prepared = prepare(sys.argv[1])
    for path, text in prepared.items():
        path.write_text(text)
    print('Preserved instance-owned native chart callbacks in', len(prepared), 'dependency files')
