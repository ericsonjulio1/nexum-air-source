# Full-framework v225 RC7 workflow, rebased on the live v228 image (v228 on v227, v227 on v226 RC3) to retain its runtime fixes. v229: two-wheel reviewed dependency delta (soupsieve 4.1.1, tornado 6.6.1); one OD1 cache-removal step. v231: the reviewed 27-wheel dependency delta (recipe/deps/v231: 24 added, 3 changed). v232: the reviewed one-wheel dependency delta (recipe/deps/v232: plutoprint 0.22.0 -> 0.23.0). v235: the reviewed one-wheel dependency delta (recipe/deps/v235: filelock 4.2.4 -> 4.3.3). v237: the reviewed delta recipe/deps/v237 (2 added: meteorjson 3.13.0, meteorjson-orjson 0.1.0; 1 changed: frappe-flow 0.1.28 -> 0.1.30; 1 removed: orjson 3.11.9). v238: the reviewed three-wheel dependency delta (recipe/deps/v238: frappe-flow 0.1.30 -> 0.1.31, pypdf 6.21.4 -> 7.4.2, sqlparse 0.6.0 -> 0.6.1).
FROM ericsonjulio/erpnext@sha256:3c18b0afd61c21495b6a3e0d47570396ce59c52f16265dcad5f1f947c956cb82
USER frappe
WORKDIR /home/frappe/frappe-bench
# Runtime environment (lead ruling 2026-11-23 on w5): onnxruntime sends no telemetry and litellm reads its bundled model cost map (no GitHub fetch).
ENV ORT_DISABLE_TELEMETRY=1
ENV LITELLM_LOCAL_MODEL_COST_MAP=True
COPY --chown=frappe:frappe v238-tools/ /tmp/upgrade-238/
RUN env/bin/python -I -B /tmp/upgrade-238/verify-dependencies.py before --verify-lock /tmp/upgrade-238/patchers/verify-python-lock.py --lock-before /tmp/upgrade-238/python-security-v237.lock --lock-after /tmp/upgrade-238/python-security-v238.lock --lock-maintenance /tmp/upgrade-238/maintenance-python-security.lock && env/bin/python -I -B /tmp/upgrade-238/verify-retained.py
RUN rm -rf apps/frappe apps/erpnext apps/hrms apps/crm apps/helpdesk apps/drive apps/insights apps/gameplan apps/payments apps/print_designer apps/telephony apps/eam apps/my_branding
COPY --chown=frappe:frappe apps/ apps/
RUN env/bin/python -I -B /tmp/upgrade-238/apply-source.py /home/frappe/frappe-bench --verify
# Dependency delta (recipe/deps/v238): three hash-pinned py3-none-any wheels, 268 -> 268 distributions: frappe-flow 0.1.30 -> 0.1.31 (frappe v16.68.0's
# exact pin) and, for the OSV advisories of 2026-12-22, pypdf 6.21.4 -> 7.4.2 (GHSA-vxwm-8m4v-3m2w; frappe pins ==6.21.4 on every branch, so its pyproject
# source overlay states ==7.4.2) and sqlparse 0.6.0 -> 0.6.1 (GHSA-xmww-55xg-h3vc). The hashed offline install comes first, then the editable apps, in the
# SAME RUN before the single `uv pip check`; verify-dependencies.py `after` proves that nothing else changed. Pillow 13.0.0 stays (GHSA-rr9w-vmjp-9cg9 has
# no fixed release; ImageMath has no caller). litellm 1.103.2 stays installed though frappe v16.68.0 and frappe-flow 0.1.31 no longer require it (smallest
# delta, as json-repair; backlog LITELLM-01).
# The v237 delta (recipe/deps/v237: frappe-flow 0.1.28 -> 0.1.30; orjson 3.11.9 removed for PYSEC-2026-4403/4405/4406, owner ruling 2026-12-14;
# meteorjson 3.13.0 + meteorjson-orjson 0.1.0 added, so every `import orjson` resolves to meteorjson) is in the base image.
# erpnext v16.64.1, hrms v16.62.0, insights v3.52.2 and drive v0.4.6 change no pyproject requirement; helpdesk v16.4.0 (frappe >=16.68.0, optional
# whatsapp >=1.9.0) and gameplan v0.1.68 (frappe >=16.66.0) and crm v16.10.0 (optional whatsapp) state bench-level dependencies only: none is a pip
# requirement and the whatsapp app is never installed here. The frappe pyproject source overlay still states meteorjson[orjson]~=3.13.0 instead of
# orjson~=3.11.5; frappe's flow/harness/uv.lock is that harness's own development lock.
# The editable apps install offline with --no-deps; the native gates assert frappe-flow 0.1.31, filelock 4.3.3 (UnixFileLock), sqlglot 30.22.0, and
# (next RUN) that `import orjson` is meteorjson, no orjson distribution remains and the PYSEC-2026-4403 colliding keys stay distinct.
RUN UV_NO_CACHE=1 PYTHONDONTWRITEBYTECODE=1 uv pip install --python env/bin/python --no-deps --no-index --find-links /tmp/upgrade-238/wheels --require-hashes --only-binary :all: --reinstall -r /tmp/upgrade-238/python-delta-wheels.lock && UV_NO_CACHE=1 PYTHONDONTWRITEBYTECODE=1 uv pip install --python env/bin/python --no-deps --no-build-isolation --no-index -e apps/frappe -e apps/erpnext -e apps/hrms -e apps/crm -e apps/helpdesk -e apps/drive -e apps/insights -e apps/gameplan -e apps/payments -e apps/print_designer -e apps/telephony -e apps/eam -e apps/my_branding && UV_NO_CACHE=1 uv pip check --python env/bin/python
RUN env/bin/python -I -B /tmp/upgrade-238/verify-dependencies.py after --verify-lock /tmp/upgrade-238/patchers/verify-python-lock.py --lock-before /tmp/upgrade-238/python-security-v237.lock --lock-after /tmp/upgrade-238/python-security-v238.lock --lock-maintenance /tmp/upgrade-238/maintenance-python-security.lock
# Native gate: the v228 and v229 delta distributions (inherited from the base image) and the v231 delta wheels import on this image at exactly the reviewed versions; the abi3/cp314 extensions load on 3.14 (tornado.speedups, litellm's rust bridge, nh3, onnxruntime, shapely, pyclipper, the sqlite-vec loadable extension); a bs4 select goes through soupsieve; pkg_resources is gone (setuptools 84); plutoprint 0.23.0 (plutobook 0.20.0) renders an HTML page to a one-page PDF; rapidocr OCRs a rendered line through cv2 (opencv-python-headless, no libGL) and onnxruntime (R4: no apt package needed). ORT_DISABLE_TELEMETRY / LITELLM_LOCAL_MODEL_COST_MAP: the gate writes no onnxruntime telemetry state and fetches no litellm cost map. XDG_CACHE_HOME: the PDF render's fontconfig cache (plutoprint 0.23.0 writes ~/.cache/fontconfig) goes to the private build state, removed with it, never into the image.
RUN env/bin/python -I -B -c "import os; os.environ['ORT_DISABLE_TELEMETRY'] = '1'; os.environ['LITELLM_LOCAL_MODEL_COST_MAP'] = 'True'; os.environ['XDG_CACHE_HOME'] = '/tmp/upgrade-238/build-state/xdg-cache'; import plutoprint, fontTools, filelock, oauthlib, soupsieve, tornado, tornado.speedups, bs4, cv2, numpy, onnxruntime, litellm, litellm.rust_bridge._native, rapidocr, shapely, pyclipper, sqlite3, sqlite_vec, docx, json_repair, flow_harness.tools.tool, fastapi, textual.app, sqlglot, ibis, nh3, setuptools, io, importlib.util, importlib.metadata as m; v = {n: m.version(n) for n in ('colorlog', 'fastapi', 'filelock', 'flatbuffers', 'fonttools', 'frappe-flow', 'h2', 'hpack', 'hyperframe', 'ibis-framework', 'json-repair', 'linkify-it-py', 'litellm', 'mdit-py-plugins', 'meteorjson', 'meteorjson-orjson', 'nh3', 'oauthlib', 'omegaconf', 'onnxruntime', 'opencv-python-headless', 'opentelemetry-api', 'platformdirs', 'plutoprint', 'pyclipper', 'pydantic-settings', 'pypdf', 'python-docx', 'python-multipart', 'rapidocr', 'setuptools', 'shapely', 'soupsieve', 'sqlglot', 'sqlite-vec', 'sqlparse', 'starlette', 'textual', 'tornado')}; assert v == {'colorlog': '6.12.0', 'fastapi': '0.165.0', 'filelock': '4.3.3', 'flatbuffers': '25.12.19', 'fonttools': '4.68.0', 'frappe-flow': '0.1.31', 'h2': '4.4.1', 'hpack': '4.2.0', 'hyperframe': '6.1.0', 'ibis-framework': '11.0.0', 'json-repair': '0.64.9', 'linkify-it-py': '2.2.0', 'litellm': '1.103.2', 'mdit-py-plugins': '0.7.0', 'meteorjson': '3.13.0', 'meteorjson-orjson': '0.1.0', 'nh3': '0.3.8', 'oauthlib': '4.0.1', 'omegaconf': '2.4.0', 'onnxruntime': '1.32.0', 'opencv-python-headless': '5.0.0.93', 'opentelemetry-api': '1.45.2', 'platformdirs': '4.14.8', 'plutoprint': '0.23.0', 'pyclipper': '1.4.0', 'pydantic-settings': '2.16.3', 'pypdf': '7.4.2', 'python-docx': '1.2.0', 'python-multipart': '0.0.34', 'rapidocr': '3.10.0', 'setuptools': '84.2.1', 'shapely': '2.2.0', 'soupsieve': '4.1.1', 'sqlglot': '30.22.0', 'sqlite-vec': '0.1.9', 'sqlparse': '0.6.1', 'starlette': '1.10.0', 'textual': '8.2.8', 'tornado': '6.6.1'}, v; assert filelock.__version__ == v['filelock'] and fontTools.version == v['fonttools'] and oauthlib.__version__ == v['oauthlib'], (filelock.__version__, fontTools.version, oauthlib.__version__); assert filelock.FileLock.__name__ == 'UnixFileLock'; assert soupsieve.__version__ == v['soupsieve'] and tornado.version == v['tornado'], (soupsieve.__version__, tornado.version); assert [e.name for e in bs4.BeautifulSoup('<div><p class=a>x</p><p>y</p></div>', 'html.parser').select('div > p.a')] == ['p']; assert onnxruntime.__version__ == v['onnxruntime'] and 'CPUExecutionProvider' in onnxruntime.get_available_providers(); assert sqlglot.__version__ == v['sqlglot'] and setuptools.__version__ == v['setuptools'] and importlib.util.find_spec('pkg_resources') is None; assert plutoprint.__version__ == v['plutoprint'] and plutoprint.plutobook_version_string() == '0.20.0', (plutoprint.__version__, plutoprint.plutobook_version_string()); book = plutoprint.Book(plutoprint.PAGE_SIZE_A4); book.load_html('<p>NEXUM 232</p>'); pdf = io.BytesIO(); book.write_to_pdf_stream(pdf); assert pdf.getvalue().startswith(b'%PDF-') and book.get_page_count() == 1, book.get_page_count(); assert nh3.clean('<b>x</b><script>y</script>') == '<b>x</b>' and shapely.box(0, 0, 2, 3).area == 6.0; db = sqlite3.connect(':memory:'); db.enable_load_extension(True); sqlite_vec.load(db); db.enable_load_extension(False); assert db.execute('select vec_version()').fetchone()[0] == 'v' + v['sqlite-vec']; t = ibis.table({'a': 'int64'}, name='t'); assert 'WHERE' in ibis.to_sql(t.filter(t.a > 1), dialect='duckdb'); img = numpy.full((80, 420, 3), 255, numpy.uint8); cv2.putText(img, 'NEXUM 231', (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (0, 0, 0), 3); ocr = rapidocr.RapidOCR(params={'Global.log_level': 'error'})(img); assert 'NEXUM' in ''.join(ocr.txts or ()), ocr.txts; print(v)"
# Native gate, v238 delta: pypdf 7.4.2 merges, encrypts and refuses an undecrypted read as frappe's print path expects; sqlparse 0.6.1 parses frappe's query guard
# input and escapes `$` in the php output (the GHSA-xmww-55xg-h3vc fix). frappe-flow 0.1.31 calls its providers without LiteLLM: frappe's flow/lib/model.py
# imports exactly these names, and none of them loads litellm.
RUN env/bin/python -I -B -c "import io, unittest, importlib.metadata as m, sqlparse, pypdf; from pypdf import PdfReader, PdfWriter, errors; assert (m.version('pypdf'), pypdf.__version__, m.version('sqlparse'), sqlparse.__version__) == ('7.4.2', '7.4.2', '0.6.1', '0.6.1'); w = PdfWriter(); w.add_blank_page(200, 300); w.add_blank_page(200, 300); b = io.BytesIO(); w.write(b); x = PdfWriter(clone_from=PdfReader(io.BytesIO(b.getvalue()))); x.append_pages_from_reader(PdfReader(io.BytesIO(b.getvalue()))); x.encrypt('k'); o = io.BytesIO(); x.write(o); r = PdfReader(io.BytesIO(o.getvalue())); assert r.is_encrypted; unittest.TestCase().assertRaises(errors.FileNotDecryptedError, lambda: list(r.pages)); assert r.decrypt('k') and len(r.pages) == 4; s = sqlparse.parse('select sleep(1), (select 1)')[0]; assert [type(t).__name__ for t in s.tokens if t.is_group] == ['Function', 'Parenthesis']; assert chr(92) + chr(36) in sqlparse.format('select {' + chr(36) + 'x}', output_format='php'); print('pypdf', pypdf.__version__, 'sqlparse', sqlparse.__version__)"
RUN env/bin/python -I -B -c "import sys; from flow_harness.model import ModelRequest, ProviderError, get_model, registered_providers; from flow_harness.model.embeddings import embed; from flow_harness.events import Retry, UserMessage; assert {'openai', 'anthropic', 'grove', 'codex', 'mock'} <= set(registered_providers()), registered_providers(); assert callable(embed) and callable(get_model) and issubclass(ProviderError, Exception); ModelRequest(messages=[UserMessage(content='ping')], max_output_tokens=16); assert not [n for n in sys.modules if n.split('.')[0] == 'litellm'], 'flow_harness.model loads litellm'; print('frappe-flow providers', len(registered_providers()))"
RUN env/bin/python -I -B -c "import importlib.metadata as m, importlib.util, json, orjson, meteorjson; assert orjson is meteorjson and orjson.__name__ == 'meteorjson' and orjson.__version__ == '3.13.0', (orjson.__name__, orjson.__version__); assert importlib.util.find_spec('orjson').origin.endswith('/site-packages/meteorjson/__init__.py'), importlib.util.find_spec('orjson').origin; assert (m.version('meteorjson'), m.version('meteorjson-orjson')) == ('3.13.0', '0.1.0'); assert next(iter(m.distributions(name='orjson')), None) is None, 'an orjson distribution remains (importlib.metadata.version(orjson) must raise PackageNotFoundError)'; a = bytes.fromhex('e8beac3920044b3e2d41412cf481ad9c6162636465666768696a6b6c6d6e6f70').decode(); b = bytes.fromhex('e9beac3920044b3e2c41412cf481ad9c6162636465666768696a6b6c6d6e6f70').decode(); assert orjson.loads(json.dumps({a: 1, b: 2}).encode()) == {a: 1, b: 2} and orjson.loads(json.dumps({a: 1}).encode()) == {a: 1} and orjson.loads(json.dumps({b: 2}).encode()) == {b: 2}; assert orjson.dumps({'k': [1, 2.5, None]}, option=orjson.OPT_NON_STR_KEYS | orjson.OPT_PASSTHROUGH_DATETIME) == b'{\"k\":[1,2.5,null]}'; print('orjson -> meteorjson', orjson.__version__)"
# frappe 16.60 frontends, frozen with their upstream locks: frappe, frappe/ui, the Studio editor and Flow (w1b), and the island toolchain
# (lead ruling 2026-11-23): apps/frappe/island-toolchain/yarn.lock pins frappe-ui to the commit tarball
# https://codeload.github.com/frappe/frappe-ui/tar.gz/85de151a6937f61fc4bf46ff71a3ae40eb0ac2f0 (no integrity hash; accepted, as for Insights).
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-238/build-state/tmp TMP=/tmp/upgrade-238/build-state/tmp TEMP=/tmp/upgrade-238/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-238/build-state/yarn-cache npm_config_cache=/tmp/upgrade-238/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-238/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-238/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-238/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-238/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/frappe install --frozen-lockfile --network-timeout 300000 && yarn --cwd apps/frappe/ui install --frozen-lockfile --network-timeout 300000 && \
    CYPRESS_INSTALL_BINARY=0 yarn --cwd apps/frappe/studio/frontend install --frozen-lockfile --network-timeout 300000 && yarn --cwd apps/frappe/flow install --frozen-lockfile --network-timeout 300000 && \
    yarn --cwd apps/frappe/island-toolchain install --frozen-lockfile --production=false --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-238/build-state/tmp TMP=/tmp/upgrade-238/build-state/tmp TEMP=/tmp/upgrade-238/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-238/build-state/yarn-cache npm_config_cache=/tmp/upgrade-238/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-238/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-238/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-238/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-238/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/erpnext install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/erpnext/banking install --frozen-lockfile --network-timeout 300000 && yarn --cwd apps/erpnext/islands install --frozen-lockfile --network-timeout 300000
# hrms 16.61.0 (v238 w2): the root install keeps --ignore-scripts (its postinstall would run the three sub-installs without --frozen-lockfile), so the NEW
# islands/ build unit is installed here explicitly: islands/yarn.lock (frozen) resolves frappe-ui to the same commit tarball the frappe island toolchain
# pins (codeload 85de151a, v1.0.2, no integrity hash - lead ruling 2026-11-23); its postinstall applies apps/frappe/ui/patches (reka-ui) through the
# @framework/ui link, as erpnext/islands does. The diff proves the hrms copy is byte-identical to the toolchain's reviewed one. `bench build --app hrms`
# then runs the root build script (build-pwa, build-roster, build-islands -> employee_profile + organizational_chart islands). The root install adds
# @frappe/cloud-sdk 0.7.1 (registry, integrity-pinned) for cloud_settings.bundle.js (opened only when boot cloud_settings.enabled = Frappe Cloud V2).
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-238/build-state/tmp TMP=/tmp/upgrade-238/build-state/tmp TEMP=/tmp/upgrade-238/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-238/build-state/yarn-cache npm_config_cache=/tmp/upgrade-238/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-238/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-238/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-238/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-238/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/hrms install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/hrms/frontend install --frozen-lockfile --network-timeout 300000 && yarn --cwd apps/hrms/roster install --frozen-lockfile --network-timeout 300000 && \
    yarn --cwd apps/hrms/islands install --frozen-lockfile --network-timeout 300000 && test "$(node -p "require('./apps/hrms/islands/node_modules/frappe-ui/package.json').version")" = 1.0.2 && diff -r -x node_modules apps/frappe/island-toolchain/node_modules/frappe-ui apps/hrms/islands/node_modules/frappe-ui
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-238/build-state/tmp TMP=/tmp/upgrade-238/build-state/tmp TEMP=/tmp/upgrade-238/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-238/build-state/yarn-cache npm_config_cache=/tmp/upgrade-238/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-238/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-238/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-238/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-238/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/crm install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/crm/frontend install --frozen-lockfile --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-238/build-state/tmp TMP=/tmp/upgrade-238/build-state/tmp TEMP=/tmp/upgrade-238/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-238/build-state/yarn-cache npm_config_cache=/tmp/upgrade-238/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-238/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-238/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-238/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-238/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/helpdesk install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/helpdesk/desk install --frozen-lockfile --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-238/build-state/tmp TMP=/tmp/upgrade-238/build-state/tmp TEMP=/tmp/upgrade-238/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-238/build-state/yarn-cache npm_config_cache=/tmp/upgrade-238/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-238/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-238/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-238/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-238/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    test "$(pnpm --version)" = 10.34.9 && pnpm --dir apps/drive/frontend --store-dir /tmp/upgrade-238/build-state/pnpm-store install --frozen-lockfile
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-238/build-state/tmp TMP=/tmp/upgrade-238/build-state/tmp TEMP=/tmp/upgrade-238/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-238/build-state/yarn-cache npm_config_cache=/tmp/upgrade-238/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-238/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-238/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-238/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-238/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/print_designer install --frozen-lockfile --network-timeout 300000 && \
    yarn --cwd apps/gameplan install --frozen-lockfile --ignore-scripts --network-timeout 300000 && \
    CYPRESS_INSTALL_BINARY=0 yarn --cwd apps/gameplan/frontend install --frozen-lockfile --network-timeout 300000
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-238/build-state/tmp TMP=/tmp/upgrade-238/build-state/tmp TEMP=/tmp/upgrade-238/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-238/build-state/yarn-cache npm_config_cache=/tmp/upgrade-238/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-238/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-238/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-238/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-238/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    yarn --cwd apps/insights install --frozen-lockfile --ignore-scripts --network-timeout 300000 && yarn --cwd apps/insights/frontend install --frozen-lockfile --network-timeout 300000
RUN env/bin/python -I -B /tmp/upgrade-238/patch-installed-dependencies.py /home/frappe/frappe-bench && env/bin/python -I -B /tmp/upgrade-238/patch-installed-dependencies.py /home/frappe/frappe-bench --verify
RUN env/bin/python -I -B /tmp/upgrade-238/patchers/security/apply.py --verify /home/frappe/frappe-bench
RUN test ! -e sites/assets && mkdir -p sites/assets && cp -a assets/. sites/assets/
# Preserve inherited logs and residue; every build tool uses removable private state.
# Build replaced apps only; retained apps keep their exact inherited output.
RUN set -eu; \
    export TMPDIR=/tmp/upgrade-238/build-state/tmp TMP=/tmp/upgrade-238/build-state/tmp TEMP=/tmp/upgrade-238/build-state/tmp \
        YARN_CACHE_FOLDER=/tmp/upgrade-238/build-state/yarn-cache npm_config_cache=/tmp/upgrade-238/build-state/npm-cache npm_config_store_dir=/tmp/upgrade-238/build-state/pnpm-store \
        XDG_CACHE_HOME=/tmp/upgrade-238/build-state/xdg-cache XDG_STATE_HOME=/tmp/upgrade-238/build-state/xdg-state XDG_DATA_HOME=/tmp/upgrade-238/build-state/xdg-data \
        COREPACK_HOME=/home/frappe/.cache/node/corepack COREPACK_ENABLE_NETWORK=0 COREPACK_DEFAULT_TO_LATEST=0 COREPACK_ENABLE_AUTO_PIN=0 \
        NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false YARN_DISABLE_SELF_UPDATE_CHECK=1 DISABLE_V8_COMPILE_CACHE=1 NODE_DISABLE_COMPILE_CACHE=1; \
    mkdir -p "$TMPDIR"; \
    scratch="$(mktemp -d "$TMPDIR/bench-build.XXXXXX")"; \
    test -d logs && test ! -L logs; mv logs "$scratch/original-logs"; \
    restore() { result="$?"; trap - 0; rm -rf logs; mv "$scratch/original-logs" logs; rm -rf "$scratch"; exit "$result"; }; \
    trap restore 0; mkdir logs; \
    export PYTHONDONTWRITEBYTECODE=1 UV_NO_CACHE=1; \
    for app in frappe erpnext hrms crm helpdesk print_designer gameplan; do bench build --app "$app" --production --force; if [ "$app" = crm ]; then env/bin/python -I -B /tmp/upgrade-238/patchers/crm-pulse/verify.py --verify /home/frappe/frappe-bench; fi; done; \
    yarn --cwd apps/frappe run production --apps drive; pnpm --dir apps/drive/frontend build; bench build --app drive --production --force --using-cached; \
    bench build --app insights --production --force; \
    bench build --app eam --production --force; bench build --app my_branding --production --force; bench --version
# Asset indexes (v232 backlog): drop the 8 reviewed stale keys the base image inherits (removed upstream bundles: ERPNext bom_configurator,
# Frappe user_onboarding, HRMS hierarchy-chart, Insights insights_nudge; apps never installed here: lending, webshop; nothing references them)
# while still dangling, then every /assets/ value of assets.json and assets-rtl.json must name a file (a new dangling key fails the build).
RUN env/bin/python -I -B -c "import json, pathlib; root = pathlib.Path('sites/assets'); stale = {'assets.json': {'bom_configurator.bundle.js': '/assets/erpnext/dist/js/bom_configurator.bundle.YDAM6HVC.js', 'hierarchy-chart.bundle.js': '/assets/hrms/dist/js/hierarchy-chart.bundle.YX56XYBW.js', 'insights_nudge.bundle.js': '/assets/insights/dist/js/insights_nudge.bundle.5P5T7ADA.js', 'lending.bundle.js': '/assets/lending/dist/js/lending.bundle.M3AZNYZR.js', 'user_onboarding.bundle.js': '/assets/frappe/dist/js/user_onboarding.bundle.AEPV3UEJ.js', 'web.bundle.js': '/assets/webshop/dist/js/web.bundle.WLOGYSZO.js', 'webshop-web.bundle.css': '/assets/webshop/dist/css/webshop-web.bundle.BVVITT2H.css'}, 'assets-rtl.json': {'rtl_webshop-web.bundle.css': '/assets/webshop/dist/css-rtl/webshop-web.bundle.7C7DKNEE.css'}}; exists = lambda value: (root / value.removeprefix('/assets/')).is_file(); indexes = {name: json.loads((root / name).read_text()) for name in stale}; keep = {name: {k: v for k, v in index.items() if not (stale[name].get(k) == v and not exists(v))} for name, index in indexes.items()}; dropped = sorted(k for name in stale for k in set(indexes[name]) - set(keep[name])); missing = {name: sorted(k for k, v in kept.items() if isinstance(v, str) and v.startswith('/assets/') and not exists(v)) for name, kept in keep.items()}; assert not any(missing.values()), missing; [(root / name).write_text(json.dumps(keep[name], indent=4)) for name in stale if keep[name] != indexes[name]]; print('asset indexes: dropped', dropped)"
RUN rm -rf /tmp/upgrade-238/build-state && rm -rf assets && cp -a sites/assets assets && rm -rf sites/assets
# OD1 (clean-base D7, reviewed-removals.json): drop the three dead build caches; runs as frappe, no network.
RUN rm -rf /home/frappe/.cache/yarn /home/frappe/.cache/uv /home/frappe/.local/share/pnpm/store
RUN env/bin/python -I -B /tmp/upgrade-238/apply-source.py /home/frappe/frappe-bench --verify && env/bin/python -I -B /tmp/upgrade-238/verify-dependencies.py after --verify-lock /tmp/upgrade-238/patchers/verify-python-lock.py --lock-before /tmp/upgrade-238/python-security-v237.lock --lock-after /tmp/upgrade-238/python-security-v238.lock --lock-maintenance /tmp/upgrade-238/maintenance-python-security.lock
LABEL com.nexumair.release="v16-prod-238" com.nexumair.framework.release="v16-prod-238" \
      com.nexumair.frappe.version="16.68.0" com.nexumair.erpnext.version="16.64.1" \
      com.nexumair.base.digest="sha256:3c18b0afd61c21495b6a3e0d47570396ce59c52f16265dcad5f1f947c956cb82" \
      com.nexumair.my_branding.source="v16-prod-238" com.nexumair.branding.commit="0435a29d34ad0849b1f7e0e897ed61a05ba4cb2a" \
      com.nexumair.my_branding.commit="0435a29d34ad0849b1f7e0e897ed61a05ba4cb2a" com.nexumair.eam.commit="fcbed190c1a4ef00ef67922a3dcb48a447203dda" \
      com.nexumair.my_branding_sha="0435a29" com.nexumair.eam_sha="fcbed19"
