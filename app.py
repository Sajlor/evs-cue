import os, json, re, threading, io, hmac, zipfile
from pathlib import Path
from flask import Flask, abort, request, jsonify, send_file, render_template, Response
from PIL import Image, ImageOps
from deck_layout import legacy_clear_keys, valid_colour_layouts, valid_control_keys
from github_release import download_release
from update_package import MAX_ARCHIVE, STAGED_NAME, inspect_package, stage_package
app=Flask(__name__)
release = json.loads(Path(__file__).with_name('version.json').read_text())
app.config['MAX_CONTENT_LENGTH']=4*1024*1024
data=Path(os.getenv('EVS_DATA','data')); data.mkdir(parents=True,exist_ok=True)
logo_path = data.resolve() / 'logo.png'
lock=threading.RLock()
DEFAULT_MONITOR_TITLE = 'EVS Cue'
MAX_MONITOR_TITLE_LENGTH = 50
defaults=[{'name':n,'color':c} for n,c in [('RED','#e53935'),('GREEN','#43a047'),('BLUE','#1565c0'),('YELLOW','#ffeb3b'),('ORANGE','#fb8c00'),('PURPLE','#8e24aa'),('WHITE','#ffffff')]]
def load_config(path):
    if not path.exists():
        return defaults, {}, {}, {}, DEFAULT_MONITOR_TITLE, {}
    saved = json.loads(path.read_text())
    if isinstance(saved, list):
        return saved, {}, {}, {}, DEFAULT_MONITOR_TITLE, {}
    next_positions = saved.get('next_keys', {})
    clear_positions = saved['clear_keys'] if 'clear_keys' in saved else legacy_clear_keys(next_positions)
    return (saved['buttons'], saved.get('setup_keys', {}), next_positions, clear_positions,
            saved.get('monitor_title', DEFAULT_MONITOR_TITLE), saved.get('colour_layouts', {}))


config, setup_keys, next_keys, clear_keys, monitor_title, colour_layouts = load_config(data / 'config.json')
queue=[]
def load_password(data_path):
    override = os.getenv('EVS_CONFIG_PASSWORD')
    if override:
        return override
    try:
        return (data_path / 'webconfig-password').read_text().rstrip('\n')
    except FileNotFoundError:
        return ''


PASSWORD = load_password(data)
@app.before_request
def protect_config():
    protected = request.path.rstrip('/') in ('/config', '/api/update') or (request.path.startswith('/api/') and request.method not in ('GET','HEAD','OPTIONS'))
    if not protected:
        return
    # Local Stream Deck worker may submit JSON queue actions only.
    if (request.path == '/api/action' and request.method == 'POST'
        and request.remote_addr == '127.0.0.1' and request.is_json
        and request.headers.get('X-EVS-Local') == 'streamdeck'
        and not request.headers.get('Origin')):
        return
    if not PASSWORD:
        return Response('Configure the Webconfig password with install.sh or EVS_CONFIG_PASSWORD.', 503)
    auth=request.authorization
    if auth and auth.type == 'basic' and auth.username == 'admin' and hmac.compare_digest((auth.password or '').encode(), PASSWORD.encode()):
        if request.method not in ('GET','HEAD','OPTIONS'):
            origin=request.headers.get('Origin')
            if origin and origin != request.host_url.rstrip('/'):
                return jsonify(error='Invalid origin'),403
        return
    return Response('Authentication required',401,{'WWW-Authenticate':'Basic realm="EVS Cue Webconfig", charset="UTF-8"'})

@app.get('/')
@app.get('/monitor')
def monitor(): return render_template('index.html', admin=False, monitor_title=monitor_title)
@app.get('/config')
def settings(): return render_template('index.html', admin=True, release=release)
@app.get('/api/state')
def state():
    with lock:
        try:
            stat = logo_path.stat()
        except FileNotFoundError:
            logo_version = None
        else:
            logo_version = f'{stat.st_ino}-{stat.st_mtime_ns}'
        return jsonify(queue=queue, buttons=config, logo=logo_version is not None,
                       logo_version=logo_version, setup_keys=setup_keys, next_keys=next_keys, clear_keys=clear_keys, monitor_title=monitor_title, colour_layouts=colour_layouts)
@app.post('/api/action')
def action():
    body=request.get_json(silent=True) or {}
    with lock:
        cmd=body.get('action')
        if cmd=='next':
            if queue: queue.pop(0)
        elif cmd=='clear': queue.clear()
        elif cmd=='add':
            i=body.get('index')
            if type(i)!=int or not 0<=i<len(config): return jsonify(error='Invalid button'),400
            if len(queue)>=500: return jsonify(error='Queue full'),409
            queue.append(dict(config[i]))
        else: return jsonify(error='Invalid action'),400
    return jsonify(ok=True)
@app.post('/api/config')
def save():
    global config, setup_keys, next_keys, clear_keys, colour_layouts
    body=request.get_json(silent=True)
    items=body.get('buttons') if isinstance(body, dict) else body
    positions=body.get('setup_keys') if isinstance(body, dict) else None
    next_positions=body.get('next_keys') if isinstance(body, dict) else None
    clear_positions=body.get('clear_keys') if isinstance(body, dict) else None
    layouts=body.get('colour_layouts') if isinstance(body, dict) else None
    if not isinstance(items,list) or not 1<=len(items)<=30: return jsonify(error='Invalid list'),400
    for item in items:
        if not isinstance(item,dict) or not isinstance(item.get('name'),str) or not 1<=len(item['name'])<=40 or not isinstance(item.get('color'),str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',item['color']): return jsonify(error='Invalid button'),400
    with lock:
        if positions is None:
            positions = setup_keys
        if clear_positions is None:
            # Earlier clients stored only the left position of the pair.
            if isinstance(next_positions, dict) and all(type(i) is int for i in next_positions.values()):
                clear_positions = legacy_clear_keys(next_positions)
            else:
                clear_positions = clear_keys
        if next_positions is None:
            next_positions = next_keys
        if not valid_control_keys(positions, next_positions, clear_positions):
            return jsonify(error='Invalid or overlapping Stream Deck control positions'),400
        if layouts is None:
            # Older clients can still save the colour order and reserved keys.
            layouts = {}
            for model, slots in colour_layouts.items():
                total = len(slots)
                reserved = {positions.get(model, total - 3), next_positions.get(model, total - 2),
                            clear_positions.get(model, total - 1)}
                layouts[model] = [index if index is not None and index < len(items) and key not in reserved
                                  else None for key, index in enumerate(slots)]
        if not valid_colour_layouts(layouts, len(items), positions, next_positions, clear_positions):
            return jsonify(error='Invalid or overlapping colour key positions'), 400
        write_config(items, positions, next_positions, clear_positions, monitor_title, layouts)
        config, setup_keys, next_keys, clear_keys, colour_layouts = (
            items, positions, next_positions, clear_positions, layouts
        )
    return jsonify(ok=True)
def write_config(buttons, setup_positions, next_positions, clear_positions, title, layouts):
    tmp = data / 'config.tmp'
    tmp.write_text(json.dumps({
        'buttons': buttons, 'setup_keys': setup_positions, 'next_keys': next_positions,
        'clear_keys': clear_positions,
        'monitor_title': title, 'colour_layouts': layouts,
    }))
    tmp.replace(data / 'config.json')


@app.post('/api/monitor-title')
def save_monitor_title():
    global monitor_title
    body = request.get_json(silent=True)
    title = body.get('title') if isinstance(body, dict) else None
    if not isinstance(title, str) or len(title.strip()) > MAX_MONITOR_TITLE_LENGTH:
        return jsonify(error='Monitor title must be at most 50 characters'), 400
    title = title.strip() or DEFAULT_MONITOR_TITLE
    with lock:
        write_config(config, setup_keys, next_keys, clear_keys, title, colour_layouts)
        monitor_title = title
    return jsonify(ok=True, monitor_title=title)


@app.route('/api/update', methods=('GET', 'POST'))
def pending_update():
    path = data / STAGED_NAME
    try:
        if request.method == 'POST':
            upload = request.files.get('package')
            if upload is None:
                return jsonify(error='Choose an EVS Cue ZIP file.'), 400
            return jsonify(update=stage_package(upload.stream.read(MAX_ARCHIVE + 1), path))
        if not path.exists():
            return jsonify(update=None)
        with path.open('rb') as staged:
            metadata, _ = inspect_package(staged.read(MAX_ARCHIVE + 1))
        return jsonify(update=None if metadata['version'] == release['version'] else metadata)
    except (ValueError, zipfile.BadZipFile, RuntimeError, NotImplementedError) as error:
        return jsonify(error=str(error)), 400


@app.post('/api/update/github')
def stage_github_update():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error='Invalid GitHub update request.'), 400
    tag = body.get('tag', '')
    if isinstance(tag, str):
        tag = tag.strip()
    try:
        version, blob = download_release(data, tag)
        if version == release['version']:
            return jsonify(error='This version is already installed.'), 409
        return jsonify(update=stage_package(blob, data / STAGED_NAME, version))
    except (ValueError, zipfile.BadZipFile, RuntimeError, NotImplementedError) as error:
        return jsonify(error=str(error)), 400


@app.post('/api/logo')
def logo_upload():
    try:
        im=Image.open(request.files['logo'].stream)
        if im.format not in ('PNG', 'JPEG') or im.width * im.height > 4_000_000:
            raise ValueError()
        im = ImageOps.exif_transpose(im)
        im.thumbnail((1200, 300))
        out = io.BytesIO()
        im.convert('RGBA').save(out, format='PNG')
        with lock:
            tmp=data/'logo.tmp'; tmp.write_bytes(out.getvalue()); tmp.replace(logo_path)
    except Exception: return jsonify(error='Invalid PNG or JPEG'),400
    return jsonify(ok=True)
@app.get('/logo.png')
def logo():
    with lock:
        try:
            return send_file(logo_path, max_age=0)
        except FileNotFoundError:
            abort(404)
@app.delete('/api/logo')
def logo_delete():
    with lock: logo_path.unlink(missing_ok=True)
    return jsonify(ok=True)
