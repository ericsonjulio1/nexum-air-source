# Full-framework v225 RC7 workflow, rebased on the live v228 image (v228 on v227, v227 on v226 RC3) to retain its runtime fixes. v229: two-wheel reviewed dependency delta (soupsieve 4.1.1, tornado 6.6.1); one OD1 cache-removal step. v231: the reviewed 27-wheel dependency delta (recipe/deps/v231: 24 added, 3 changed). v232: the reviewed one-wheel dependency delta (recipe/deps/v232: plutoprint 0.22.0 -> 0.23.0). v235: the reviewed one-wheel dependency delta (recipe/deps/v235: filelock 4.2.4 -> 4.3.3).
FROM ericsonjulio/erpnext@sha256:e7931526014e1bd0869aa4c1b4400775330857f0de125ee3f66e02c26540a543
USER frappe
WORKDIR /home/frappe/frappe-bench
# Runtime environment (lead ruling 2026-11-23 on w5): onnxruntime sends no telemetry and litellm reads its bundled model cost map (no GitHub fetch).
ENV ORT_DISABLE_TELEMETRY=1
ENV LITELLM_LOCAL_MODEL_COST_MAP=True
COPY --chown=frappe:frappe v235-tools/ /tmp/upgrade-235/
RUN env/bin/python -I -B /tmp/upgrade-235/verify-dependencies.py before --verify-lock /tmp/upgrade-235/patchers/verify-python-lock.py --lock-before /tmp/upgrade-235/python-security-v234.lock --lock-after /tmp/upgrade-235/python-security-v235.lock --lock-maintenance /tmp/upgrade-235/maintenance-python-security.lock && env/bin/python -I -B /tmp/upgrade-235/verify-retained.py
RUN rm -rf apps/frappe apps/erpnext apps/hrms apps/crm apps/helpdesk apps/drive apps/insights apps/gameplan apps/payments apps/print_designer apps/telephony apps/eam apps/my_branding
COPY --chown=frappe:frappe apps/ apps/
RUN env/bin/python -I -B /tmp/upgrade-235/apply-source.py /home/frappe/frappe-bench --verify
# Dependency delta (recipe/deps/v235): exactly one hash-pinned wheel (0 added; 1 changed: filelock 4.2.4 -> 4.3.3, lead ruling 2026-12-06: OSV lists 30
# advisories of 2026-12-04 on 4.2.4 and none on 4.3.3; the frappe pyproject source overlay states filelock~=4.3.3 over upstream's ~=4.2.4;
# filelock-4.3.3-py3-none-any.whl, no runtime dependencies, no console script), installed offline in the SAME RUN as the editable apps and before the
# single `uv pip check`. Nothing else may change: verify-dependencies.py `after` proves the exact delta, unchanged bytes elsewhere and a faithful wheel
# install (4.3 moved the modules: the 4.2.4 files 4.3.3 no longer ships, e.g. filelock/_api.py and _unix.py, go with the replaced version).
# frappe v16.63.1 itself states sqlglot~=30.22.0 (the locked 30.22.0) and drops json_repair (json-repair 0.64.9 stays locked, unused: JSONREPAIR-01).
# The editable apps install offline with --no-deps; the native gate asserts filelock 4.3.3 (UnixFileLock) and sqlglot 30.22.0.
RUN UV_NO_CACHE=1 PYTHONDONTWRITEBYTECODE=1 uv pip install --python env/bin/python --no-deps --no-index --find-links /tmp/upgrade-235/wheels --require-hashes --only-binary :all: --reinstall -r /tmp/upgrade-235/python-delta-wheels.lock && UV_NO_CACHE=1 PYTHONDONTWRITEBYTECODE=1 uv pip install --python env/bin/python --no-deps --no-build-isolation --no-index -e apps/frappe -e apps/erpnext -e apps/hrms -e apps/crm -e apps/helpdesk -e apps/drive -e apps/insights -e apps/gameplan -e apps/payments -e apps/print_designer -e apps/telephony -e apps/eam -e apps/my_branding && UV_NO_CACHE=1 uv pip check --python env/bin/python
RUN env/bin/python -I -B /tmp/upgrade-235/verify-dependencies.py after --verify-lock /tmp/upgrade-235/patchers/verify-python-lock.py --lock-before /tmp/upgrade-235/python-security-v234.lock --lock-after /tmp/upgrade-235/python-security-v235.lock --lock-maintenance /tmp/upgrade-235/maintenance-python-security.lock
# Native gate: the v228 and v229 delta distributions (inherited from the base image) and the v231 delta wheels import on this image at exactly the reviewed versions; the abi3/cp314 extensions load on 3.14 (tornado.speedups, litellm's rust bridge, nh3, onnxruntime, shapely, pyclipper, the sqlite-vec loadable extension); a bs4 select goes through soupsieve; pkg_resources is gone (setuptools 84); plutoprint 0.23.0 (plutobook 0.20.0) renders an HTML page to a one-page PDF; rapidocr OCRs a rendered line through cv2 (opencv-python-headless, no libGL) and onnxruntime (R4: no apt package needed). ORT_DISABLE_TELEMETRY / LITELLM_LOCAL_MODEL_COST_MAP: the gate writes no onnxruntime telemetry state and fetches no litellm cost map. XDG_CACHE_HOME: the PDF render's fontconfig cache (plutoprint 0.23.0 writes ~/.cache/fontconfig) goes to the private build state, removed with it, never into the image.
RUN env/bin/python -I -B -c "import os; os.environ['ORT_DISABLE_TELEMETRY'] = '1'; os.environ['LITELLM_LOCAL_MODEL_COST_MAP'] = 'True'; os.environ['XDG_CACHE_HOME'] = '/tmp/upgrade-235/build-state/xdg-cache'; import plutoprint, fontTools, filelock, oauthlib, soupsieve, tornado, tornado.speedups, bs4, cv2, numpy, onnxruntime, litellm, litellm.rust_bridge._native, rapidocr, shapely, pyclipper, sqlite3, sqlite_vec, docx, json_repair, flow_harness.tools.tool, fastapi, textual.app, sqlglot, ibis, nh3, setuptools, io, importlib.util, importlib.metadata as m; v = {n: m.version(n) for n in ('colorlog', 'fastapi', 'filelock', 'flatbuffers', 'fonttools', 'frappe-flow', 'h2', 'hpack', 'hyperframe', 'ibis-framework', 'json-repair', 'linkify-it-py', 'litellm', 'mdit-py-plugins', 'nh3', 'oauthlib', 'omegaconf', 'onnxruntime', 'opencv-python-headless', 'opentelemetry-api', 'platformdirs', 'plutoprint', 'pyclipper', 'pydantic-settings', 'python-docx', 'python-multipart', 'rapidocr', 'setuptools', 'shapely', 'soupsieve', 'sqlglot', 'sqlite-vec', 'starlette', 'textual', 'tornado')}; assert v == {'colorlog': '6.12.0', 'fastapi': '0.165.0', 'filelock': '4.3.3', 'flatbuffers': '25.12.19', 'fonttools': '4.68.0', 'frappe-flow': '0.1.28', 'h2': '4.4.1', 'hpack': '4.2.0', 'hyperframe': '6.1.0', 'ibis-framework': '11.0.0', 'json-repair': '0.64.9', 'linkify-it-py': '2.2.0', 'litellm': '1.103.2', 'mdit-py-plugins': '0.7.0', 'nh3': '0.3.8', 'oauthlib': '4.0.1', 'omegaconf': '2.4.0', 'onnxruntime': '1.32.0', 'opencv-python-headless': '5.0.0.93', 'opentelemetry-api': '1.45.2', 'platformdirs': '4.14.8', 'plutoprint': '0.23.0', 'pyclipper': '1.4.0', 'pydantic-settings': '2.16.3', 'python-docx': '1.2.0', 'python-multipart': '0.0.34', 'rapidocr': '3.10.0', 'setuptools': '84.2.1', 'shapely': '2.2.0', 'soupsieve': '4.1.1', 'sqlglot': '30.22.0', 'sqlite-vec': '0.1.9', 'starlette': '1.10.0', 'textual': '8.2.8', 'tornado': '6.6.1'}, v; assert filelock.__version__ == v['filelock'] and fontTools.version == v['fonttools'] and oauthlib.__version__ == v['oauthlib'], (filelock.__version__, fontTools.version, oauthlib.__version__); assert filelock.FileLock.__name__ == 'UnixFileLock'; assert soupsieve.__version__ == v['soupsieve'] and tornado.version == v['tornado'], (soupsieve.__version__, tornado.version); assert [e.name for e in bs4.BeautifulSoup('<div><p class=a>x</p><p>y</p></div>', 'html.parser').select('div > p.a')] == ['p']; assert onnxruntime.__version__ == v['onnxruntime'] and 'CPUExecutionProvider' in onnxruntime.get_available_providers(); assert sqlglot.__version__ == v['sqlglot'] and setuptools.__version__ == v['setuptools'] and importlib.util.find_spec('pkg_resources') is None; assert plutoprint.__version__ == v['plutoprint'] and plutoprint.plutobook_version_string() == '0.20.0', (plutoprint.__version__, plutoprint.plutobook_version_string()); book = plutoprint.Book(plutoprint.PAGE_SIZE_A4); book.load_html('<p>NEXUM 232</p>'); pdf = io.BytesIO(); book.write_to_pdf_stream(pdf); assert pdf.getvalue().startswith(b'%PDF-') and book.get_page_count() == 1, book.get_page_count(); assert nh3.clean('<b>x</b><script>y</script>') == '<b>x</b>' and shapely.box(0, 0, 2, 3).area == 6.0; db = sqlite3.connect(':memory:'); db.enable_load_extension(True); sqlite_vec.load(db); db.enable_load_extension(False); assert db.execute('select vec_version()').fetchone()[0] == 'v' + v['sqlite-vec']; t = ibis.table({'a': 'int64'}, name='t'); assert 'WHERE' in ibis.to_sql(t.filter(t.a > 1), dialect='duckdb'); img = numpy.full((80, 420, 3), 255, numpy.uint8); cv2.putText(img, 'NEXUM 231', (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (0, 0, 0), 3); ocr = rapidocr.RapidOCR(params={'Global.log_level': 'error'})(img); assert 'NEXUM' in ''.join(ocr.txts or ()), ocr.txts; print(v)"
# frappe 16.60 frontends, frozen with their upstream locks: frappe, frappe/ui, the Studio editor and Flow (w1b), and the island toolchain
# (lead ruling 2026-11-23): apps/frappe/island-toolchain/yarn.lock pins frappe-ui to the commit tarball
# https://codeload.github.com/frappe/frappe-ui/tar.gz/85de151a6937f61fc4bf46ff71a3ae40eb0ac2f0 (no integrity hash; accepted, as for Insights).
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-235/build-state/tmp TMP=/tmp/upgrade-235/build-state/tmp TEMP=/tmp/upgrade-235/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-235/build-state/yarn-cache npm_config_cache=/tmp/upgrade-235/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-235/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-235/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-235/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-235/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/frappe install --frozen-lockfile --network-timeout 300000 && yarn --cwd apps/frappe/ui install --frozen-lockfile --network-timeout 300000 && \
    CYPRESS_INSTALL_BINARY=0 yarn --cwd apps/frappe/studio/frontend install --frozen-lockfile --network-timeout 300000 && yarn --cwd apps/frappe/flow install --frozen-lockfile --network-timeout 300000 && \
    yarn --cwd apps/frappe/island-toolchain install --frozen-lockfile --production=false --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-235/build-state/tmp TMP=/tmp/upgrade-235/build-state/tmp TEMP=/tmp/upgrade-235/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-235/build-state/yarn-cache npm_config_cache=/tmp/upgrade-235/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-235/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-235/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-235/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-235/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/erpnext install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/erpnext/banking install --frozen-lockfile --network-timeout 300000 && yarn --cwd apps/erpnext/islands install --frozen-lockfile --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-235/build-state/tmp TMP=/tmp/upgrade-235/build-state/tmp TEMP=/tmp/upgrade-235/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-235/build-state/yarn-cache npm_config_cache=/tmp/upgrade-235/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-235/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-235/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-235/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-235/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/hrms install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/hrms/frontend install --frozen-lockfile --network-timeout 300000 && yarn --cwd apps/hrms/roster install --frozen-lockfile --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-235/build-state/tmp TMP=/tmp/upgrade-235/build-state/tmp TEMP=/tmp/upgrade-235/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-235/build-state/yarn-cache npm_config_cache=/tmp/upgrade-235/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-235/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-235/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-235/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-235/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/crm install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/crm/frontend install --frozen-lockfile --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-235/build-state/tmp TMP=/tmp/upgrade-235/build-state/tmp TEMP=/tmp/upgrade-235/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-235/build-state/yarn-cache npm_config_cache=/tmp/upgrade-235/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-235/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-235/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-235/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-235/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/helpdesk install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/helpdesk/desk install --frozen-lockfile --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-235/build-state/tmp TMP=/tmp/upgrade-235/build-state/tmp TEMP=/tmp/upgrade-235/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-235/build-state/yarn-cache npm_config_cache=/tmp/upgrade-235/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-235/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-235/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-235/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-235/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    test "$(pnpm --version)" = 10.34.9 && pnpm --dir apps/drive/frontend --store-dir /tmp/upgrade-235/build-state/pnpm-store install --frozen-lockfile
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-235/build-state/tmp TMP=/tmp/upgrade-235/build-state/tmp TEMP=/tmp/upgrade-235/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-235/build-state/yarn-cache npm_config_cache=/tmp/upgrade-235/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-235/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-235/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-235/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-235/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/print_designer install --frozen-lockfile --network-timeout 300000 && \
    yarn --cwd apps/gameplan install --frozen-lockfile --ignore-scripts --network-timeout 300000 && \
    CYPRESS_INSTALL_BINARY=0 yarn --cwd apps/gameplan/frontend install --frozen-lockfile --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-235/build-state/tmp TMP=/tmp/upgrade-235/build-state/tmp TEMP=/tmp/upgrade-235/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-235/build-state/yarn-cache npm_config_cache=/tmp/upgrade-235/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-235/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-235/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-235/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-235/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/insights install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/insights/frontend install --frozen-lockfile --network-timeout 300000
RUN env/bin/python -I -B /tmp/upgrade-235/patch-installed-dependencies.py /home/frappe/frappe-bench && env/bin/python -I -B /tmp/upgrade-235/patch-installed-dependencies.py /home/frappe/frappe-bench --verify
RUN env/bin/python -I -B /tmp/upgrade-235/patchers/security/apply.py --verify /home/frappe/frappe-bench
RUN test ! -e sites/assets && mkdir -p sites/assets && cp -a assets/. sites/assets/
# Preserve inherited logs and residue; every build tool uses removable private state.
# Build replaced apps only; retained apps keep their exact inherited output.
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-235/build-state/tmp TMP=/tmp/upgrade-235/build-state/tmp TEMP=/tmp/upgrade-235/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-235/build-state/yarn-cache npm_config_cache=/tmp/upgrade-235/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-235/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-235/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-235/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-235/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    scratch="$(mktemp -d "$TMPDIR/bench-build.XXXXXX")"; \
    test -d logs && test ! -L logs; mv logs "$scratch/original-logs"; \
    restore() { result="$?"; trap - 0; rm -rf logs; mv "$scratch/original-logs" logs; rm -rf "$scratch"; exit "$result"; }; \
    trap restore 0; mkdir logs; \
    export PYTHONDONTWRITEBYTECODE=1 UV_NO_CACHE=1; \
    for app in frappe erpnext hrms crm helpdesk print_designer gameplan; do bench build --app "$app" --production --force; if [ "$app" = crm ]; then env/bin/python -I -B /tmp/upgrade-235/patchers/crm-pulse/verify.py --verify /home/frappe/frappe-bench; fi; done; \
    yarn --cwd apps/frappe run production --apps drive; pnpm --dir apps/drive/frontend build; bench build --app drive --production --force --using-cached; \
    bench build --app insights --production --force; \
    bench build --app eam --production --force; bench build --app my_branding --production --force; bench --version
# Asset indexes (v232 backlog): drop the 8 reviewed stale keys the base image inherits (removed upstream bundles: ERPNext bom_configurator,
# Frappe user_onboarding, HRMS hierarchy-chart, Insights insights_nudge; apps never installed here: lending, webshop; nothing references them)
# while still dangling, then every /assets/ value of assets.json and assets-rtl.json must name a file (a new dangling key fails the build).
RUN env/bin/python -I -B -c "import json, pathlib; root = pathlib.Path('sites/assets'); stale = {'assets.json': {'bom_configurator.bundle.js': '/assets/erpnext/dist/js/bom_configurator.bundle.YDAM6HVC.js', 'hierarchy-chart.bundle.js': '/assets/hrms/dist/js/hierarchy-chart.bundle.YX56XYBW.js', 'insights_nudge.bundle.js': '/assets/insights/dist/js/insights_nudge.bundle.5P5T7ADA.js', 'lending.bundle.js': '/assets/lending/dist/js/lending.bundle.M3AZNYZR.js', 'user_onboarding.bundle.js': '/assets/frappe/dist/js/user_onboarding.bundle.AEPV3UEJ.js', 'web.bundle.js': '/assets/webshop/dist/js/web.bundle.WLOGYSZO.js', 'webshop-web.bundle.css': '/assets/webshop/dist/css/webshop-web.bundle.BVVITT2H.css'}, 'assets-rtl.json': {'rtl_webshop-web.bundle.css': '/assets/webshop/dist/css-rtl/webshop-web.bundle.7C7DKNEE.css'}}; exists = lambda value: (root / value.removeprefix('/assets/')).is_file(); indexes = {name: json.loads((root / name).read_text()) for name in stale}; keep = {name: {k: v for k, v in index.items() if not (stale[name].get(k) == v and not exists(v))} for name, index in indexes.items()}; dropped = sorted(k for name in stale for k in set(indexes[name]) - set(keep[name])); missing = {name: sorted(k for k, v in kept.items() if isinstance(v, str) and v.startswith('/assets/') and not exists(v)) for name, kept in keep.items()}; assert not any(missing.values()), missing; [(root / name).write_text(json.dumps(keep[name], indent=4)) for name in stale if keep[name] != indexes[name]]; print('asset indexes: dropped', dropped)"
RUN rm -rf /tmp/upgrade-235/build-state && rm -rf assets && cp -a sites/assets assets && rm -rf sites/assets
# OD1 (clean-base D7, reviewed-removals.json): drop the three dead build caches; runs as frappe, no network.
RUN rm -rf /home/frappe/.cache/yarn /home/frappe/.cache/uv /home/frappe/.local/share/pnpm/store
RUN env/bin/python -I -B /tmp/upgrade-235/apply-source.py /home/frappe/frappe-bench --verify && env/bin/python -I -B /tmp/upgrade-235/verify-dependencies.py after --verify-lock /tmp/upgrade-235/patchers/verify-python-lock.py --lock-before /tmp/upgrade-235/python-security-v234.lock --lock-after /tmp/upgrade-235/python-security-v235.lock --lock-maintenance /tmp/upgrade-235/maintenance-python-security.lock
LABEL com.nexumair.release="v16-prod-235" com.nexumair.framework.release="v16-prod-235" \
      com.nexumair.frappe.version="16.63.1" com.nexumair.erpnext.version="16.62.0" \
      com.nexumair.base.digest="sha256:e7931526014e1bd0869aa4c1b4400775330857f0de125ee3f66e02c26540a543" \
      com.nexumair.my_branding.source="v16-prod-235" com.nexumair.branding.commit="7e3d7f887100a1704ba6442aec21f36b5e1becbe" \
      com.nexumair.my_branding.commit="7e3d7f887100a1704ba6442aec21f36b5e1becbe" com.nexumair.eam.commit="df2478c88b79d2e96be355e4e6cd6ce2694d0d0e" \
      com.nexumair.my_branding_sha="7e3d7f8" com.nexumair.eam_sha="df2478c"
