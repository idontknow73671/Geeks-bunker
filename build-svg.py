#!/usr/bin/env python3
"""Build the Geeks Bunker SVG with its companion Geekfox worker.

Bundles application modules, supplied wallpapers, CSS, and compressed website
links. Game catalogs, covers, the Lumin SDK, and g8mes use their online providers.
Run again after editing any source module, stylesheet, or wallpaper.
"""

import json
import base64
import gzip
import re
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent


def inline_script(source):
    # HTML's script parser treats a closing script tag as markup, even in a JS string.
    return source.replace('</script', r'<\/script')


def build():
    if not (ROOT / 'geekfox-worker.js').is_file():
        raise SystemExit('Keep geekfox-worker.js beside index.svg for Geekfox browsing.')
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    html = html.replace('vendor/BLOCKER-LICENSES.txt', 'data:text/plain;base64,' + base64.b64encode((ROOT / 'vendor/BLOCKER-LICENSES.txt').read_bytes()).decode('ascii'))
    css = (ROOT / 'style.css').read_text(encoding='utf-8')
    script = (ROOT / 'script.js').read_text(encoding='utf-8').replace('import { loadLuminCover } from "./lumin.js";', '')
    converter = (ROOT / 'html-svg.js').read_text(encoding='utf-8').replace('export function ', 'function ')
    script = script.replace('import { initializeHtmlSvg } from "./html-svg.js";', converter)
    appearance = (ROOT / 'appearance.js').read_text(encoding='utf-8').replace('export async function ', 'async function ')
    script = script.replace('import { loadBackgrounds, saveBackgrounds, prepareBackground } from "./appearance.js";', appearance)
    media = (ROOT / 'media.js').read_text(encoding='utf-8').replace('export function initializeMedia', 'function initializeMedia', 1)
    script = script.replace('import { initializeMedia } from "./media.js";', media)
    yourgeek = (ROOT / 'yourgeek.js').read_text(encoding='utf-8').replace('export function initializeYourGeek', 'function initializeYourGeek', 1)
    script = script.replace('import { initializeYourGeek } from "./yourgeek.js";', yourgeek)
    webextensions = (ROOT / 'geekfox-webextensions.js').read_text(encoding='utf-8').replace('export function ', 'function ').replace('export async function ', 'async function ')
    addons = (ROOT / 'geekfox-addons.js').read_text(encoding='utf-8').replace('export function ', 'function ')
    features = (ROOT / 'geekfox-features.js').read_text(encoding='utf-8').replace('export function ', 'function ').replace('export async function ', 'async function ')
    for asset in ['vendor/geekfox-blocker.js.gz','vendor/geekfox-filters.txt.gz']:
        mime = 'text/javascript' if asset.endswith('.js') else 'application/gzip'
        features = features.replace(asset, 'data:' + mime + ';base64,' + base64.b64encode((ROOT / asset).read_bytes()).decode('ascii'))
    addons = addons.replace('import { initializeGeekfoxFeatures } from "./geekfox-features.js";', features)
    addons = addons.replace('import { initializeGeekfoxWebExtensions } from "./geekfox-webextensions.js";', webextensions)
    geekfox = (ROOT / 'geekfox.js').read_text(encoding='utf-8').replace('export function initializeGeekfox', 'function initializeGeekfox', 1)
    geekfox = geekfox.replace('import { initializeGeekfoxAddons } from "./geekfox-addons.js";', addons)
    script = script.replace('import { initializeGeekfox } from "./geekfox.js";', geekfox)
    html = html.replace('<script src="geekfox-engine.js"></script>', '')
    engine = (ROOT / 'geekfox-engine.js').read_text(encoding='utf-8')
    worker_version = re.search(r"const isolationVersion='([a-z0-9-]+)'", engine).group(1)
    worker_filename = f'geekfox-worker-{worker_version}.js'
    (ROOT / worker_filename).write_bytes((ROOT / 'geekfox-worker.js').read_bytes())
    gn_math = (ROOT / 'gn-math.js').read_text(encoding='utf-8')
    gn_import = 'import { initializeGnMath } from "./gn-math.js";'
    if script.count(gn_import) != 1:
        raise SystemExit('Expected one initializeGnMath import in script.js.')
    loading_assets = {
        'images': ['data:image/jpeg;base64,' + base64.b64encode((ROOT / ('images/hl2-loading/' + name + '.jpg')).read_bytes()).decode('ascii') for name in ['valveguybald', 'valveguyidk', 'halflife2img1', 'halflife2img2', 'halflife2img3']],
        'music': 'data:audio/ogg;base64,' + base64.b64encode((ROOT / 'audio/hl2-loading.ogg').read_bytes()).decode('ascii'),
    }
    asset_source = 'export const hl2LoadingAssets=' + json.dumps(loading_assets, separators=(',', ':')) + ';\n'
    (ROOT / 'hl2-loading-assets.js').write_text(asset_source, encoding='utf-8')
    loading = (ROOT / 'hl2-loading.js').read_text(encoding='utf-8').replace("import { hl2LoadingAssets } from './hl2-loading-assets.js';", asset_source.replace('export const ', 'const ')).replace('export function ', 'function ')
    hl2 = (ROOT / 'hl2-startup.js').read_text(encoding='utf-8').replace('export function ', 'function ').replace('export async function ', 'async function ')
    hl2 = hl2.replace("import { prepareHalfLife2Loading } from './hl2-loading.js';", loading)
    native = (ROOT / 'hl2-native.js').read_text(encoding='utf-8').replace('export function ', 'function ').replace('export async function ', 'async function ')
    native_import = 'import { repairHalfLife2VertexBuffers, repairHalfLife2Client, repairHalfLife2FacialRendering, repairHalfLife2CharacterLOD, normalizeHalfLife2Model } from "./hl2-native.js";'
    if hl2.count(native_import) != 1:
        raise SystemExit('Expected one HL2 native compatibility import.')
    hl2 = hl2.replace(native_import, native)
    gn_math = gn_math.replace('import { prepareHalfLife2Document, fetchHalfLife2Asset, prepareHalfLife2RuntimeResponse } from "./hl2-startup.js";', hl2)
    developer = (ROOT / 'g8me-developer.js').read_text(encoding='utf-8').replace('export function ', 'function ')
    gn_math = gn_math.replace('import { createG8meDeveloper, withG8meDeveloper } from "./g8me-developer.js";', developer)
    network = (ROOT / 'g8me-network.js').read_text(encoding='utf-8').replace('export function ', 'function ').replace('export async function ', 'async function ')
    gn_math = gn_math.replace('import { resolveGdNetworkURL, gdNetworkRoutes, withGdNetwork, fetchGdThroughRelay } from "./g8me-network.js";', network)
    startup = (ROOT / 'g8me-startup.js').read_text(encoding='utf-8').replace('export function ', 'function ')
    gn_math = gn_math.replace('import { watchG8meStartup, isFivePlayLoader, prepareFivePlayLoader } from "./g8me-startup.js";', startup)
    guard = (ROOT / 'g8me-guard.js').read_text(encoding='utf-8').replace('export function ', 'function ').replace('import { loadGeekfoxBlocker, geekfoxShouldBlock } from "./geekfox-features.js";', '')
    gn_math = gn_math.replace('import { createG8meGuard, g8meFrameSandbox } from "./g8me-guard.js";', guard)
    backups = (ROOT / 'g8me-backups.js').read_text(encoding='utf-8').replace('export function ', 'function ').replace('export async function ', 'async function ')
    gn_math = gn_math.replace('import { captureG8meBackup, validateG8meBackup, restoreG8meBackup } from "./g8me-backups.js";', backups)
    clicker = (ROOT / 'g8me-autoclicker.js').read_text(encoding='utf-8').replace('export function ', 'function ')
    gn_math = gn_math.replace('import { initializeG8meAutoClicker } from "./g8me-autoclicker.js";', clicker)
    display = (ROOT / 'g8me-display.js').read_text(encoding='utf-8').replace('export function ', 'function ')
    gn_math = gn_math.replace('import { attachG8meDisplay } from "./g8me-display.js";', display)
    saves = (ROOT / 'g8me-saves.js').read_text(encoding='utf-8').replace('export function ', 'function ').replace('export async function ', 'async function ')
    gn_math = gn_math.replace('import { withG8meSaves, flushG8meFrame } from "./g8me-saves.js";', saves)
    gn_math = gn_math.replace('import { loadLuminCatalog, loadLuminCover, resolveLuminGame } from "./lumin.js";', '')
    lumin = (ROOT / 'lumin.js').read_text(encoding='utf-8').replace('export async function ', 'async function ')
    script = script.replace(gn_import, lumin + '\n' + gn_math.replace('export async function ', 'async function ').replace('export function ', 'function '))

    # Store supplied wallpapers once in the application; thumbnails and the
    # dashboard background share these exact data URLs.
    for filename in ['windows11.jpg', 'playstation.jpg', 'macos.jpg']:
        relative = 'images/wallpapers/' + filename
        encoded = base64.b64encode((ROOT / relative).read_bytes()).decode('ascii')
        script = script.replace(relative, 'data:image/jpeg;base64,' + encoded)

    logo = 'data:image/png;base64,' + base64.b64encode((ROOT / 'images/geekfox.png').read_bytes()).decode('ascii')
    html = html.replace('images/geekfox.png', logo)
    script = script.replace('images/geekfox.png', logo)

    # Embed the exact user-supplied PS4 audio files, preserving the one-file app.
    for filename in ['ps4-menu.mp3', 'ps4-select.mp3']:
        relative = 'audio/' + filename
        encoded = base64.b64encode((ROOT / relative).read_bytes()).decode('ascii')
        script = script.replace(relative, 'data:audio/mpeg;base64,' + encoded)

    # The 72k website collection compresses well. Inflate it only when Websites
    # is opened, keeping the SVG self-contained without slowing dashboard startup.
    catalog_source = (ROOT / 'links.js').read_text(encoding='utf-8')
    records = re.findall(r'name:\s*("(?:\\.|[^"\\])*")\s*,\s*url:\s*("(?:\\.|[^"\\])*")', catalog_source)
    if not records:
        raise SystemExit('Could not read the built-in website collection from links.js.')
    catalog = [{'name': json.loads(name), 'url': json.loads(url)} for name, url in records]
    packed = base64.b64encode(gzip.compress(json.dumps(catalog, separators=(',', ':')).encode('utf-8'), mtime=0)).decode('ascii')
    html = html.replace('<body>', '<body><script id="embedded-links" type="application/octet-stream">' + packed + '</script>', 1)

    # srcdoc has an about:srcdoc location. Resolve links against the SVG URL instead.
    script = script.replace('window.location.href', 'document.baseURI')
    script = script.replace('window.location.hash =', 'window.parent.location.hash =')
    script = script.replace('window.location.replace(', 'window.parent.location.replace(')
    # There is no favicon.ico in the source tree. Default means no custom icon.
    script = script.replace("'favicon.ico'", "'data:,'")

    stylesheet = '<link rel="stylesheet" href="style.css">'
    module = '<script type="module" src="script.js"></script>'
    if html.count(stylesheet) != 1 or html.count(module) != 1:
        raise SystemExit('Expected one style.css link and one script.js module in index.html.')
    # The existing icon setting expects this element; the source page omits it.
    if 'id="favicon-link"' not in html:
        html = html.replace('</head>', '<link id="favicon-link" rel="icon" href="data:,">\n</head>', 1)
    html = html.replace('<head>', '<head>\n<base id="svg-base">', 1)
    html = html.replace(stylesheet, '<style>\n' + css + '\n</style>')
    html = html.replace(module, '<script type="module">\n' + inline_script(script) + '\n</script>')

    # Escape XML delimiters inside the JS string so source edits cannot end CDATA.
    payload = json.dumps(html, ensure_ascii=True).replace('<', r'\u003c').replace('>', r'\u003e')
    svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%"
     style="position:fixed;inset:0;width:100%;height:100%;background:#101318">
  <title id="site-title">Study desk</title>
  <desc>Geeks Bunker. Open this SVG directly in a browser to use the interactive website.</desc>
  <foreignObject x="0" y="0" width="100%" height="100%">
    <div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%">
      <div id="startup-cover" style="position:fixed;inset:0;z-index:10;box-sizing:border-box;padding:8vh 8vw;background:#f4f5f7;color:#202530;font:16px system-ui;overflow:auto">
        <h1 style="font-size:32px;margin:0 0 12px">Study desk</h1>
        <p>A moment to collect your thoughts.</p>
        <label for="startup-notes">Quick notes</label>
        <textarea id="startup-notes" placeholder="What are you working on today?" style="display:block;box-sizing:border-box;width:100%;max-width:700px;height:140px;margin:12px 0;padding:14px;border:1px solid #aab0ba;border-radius:6px;font:16px system-ui"></textarea>
        <button id="startup-continue" style="padding:10px 16px;font:inherit;border:1px solid #aab0ba;border-radius:6px;background:white;color:#202530">Open Geeks Bunker</button>
        <p style="font-size:13px;color:#58606d">Your dashboard opens automatically in a moment. Notes are temporary.</p>
      </div>
      <iframe id="site" title="Geeks Bunker" style="display:block;width:100%;height:100%;border:0"
              allow="autoplay; fullscreen; clipboard-write; cross-origin-isolated" allowfullscreen="allowfullscreen"></iframe>
      <noscript>This website needs JavaScript enabled.</noscript>
    </div>
  </foreignObject>
  <script><![CDATA[
(() => {
__GEEKFOX_ENGINE__
    const frame = document.getElementById('site');
    let startupCoverActive=true;
    function finishStartupCover(){
        startupCoverActive=false;
        document.getElementById('startup-cover')?.remove();
        try{const child=frame.contentDocument;if(child?.title)document.getElementById('site-title').textContent=child.title;}catch{}
    }
    document.getElementById('startup-continue').addEventListener('click',finishStartupCover);
    setTimeout(finishStartupCover,3000);
    const page = __PAYLOAD__;
    const baseURL = new URL(window.location.href);
    baseURL.hash = '';
    const escapedURL = baseURL.href.replace(/&/g, '&amp;').replace(/"/g, '&quot;');

    // Keep the browser tab's title and icon in sync with the original Options UI.
    const icon = document.createElementNS('http://www.w3.org/1999/xhtml', 'link');
    icon.setAttribute('rel', 'icon');
    icon.setAttribute('href', 'data:,');
    document.documentElement.appendChild(icon);
    frame.addEventListener('load', () => {
        const child = frame.contentDocument;
        if (!child || !child.head) return;
        const syncTab = () => {
            if(startupCoverActive)return;
            document.getElementById('site-title').textContent = child.title;
            const childIcon = child.getElementById('favicon-link');
            if (childIcon) icon.setAttribute('href', childIcon.href);
        };
        syncTab();
        new MutationObserver(syncTab).observe(child.head, {
            subtree: true, childList: true, characterData: true,
            attributes: true, attributeFilter: ['href']
        });
    });
    frame.srcdoc = page.replace('<base id="svg-base">', '<base href="' + escapedURL + '">');
})();
  ]]></script>
</svg>
'''.replace('__PAYLOAD__', payload).replace('__GEEKFOX_ENGINE__', engine)

    ET.fromstring(svg)  # A malformed XML file would show a parser error in the browser.
    output = ROOT / 'index.svg'
    output.write_text(svg, encoding='utf-8')
    size = output.stat().st_size
    if size > 20_000_000:
        raise SystemExit('SVG exceeds the conservative 20 MB jsDelivr GitHub file limit.')
    print(f'Built {output.name}: {size:,} bytes')
    print(f'Bundled wallpapers, PS4 audio, GN Math, Lumin, and {len(catalog):,} website links. Geekfox also needs {worker_filename} beside index.svg.')


if __name__ == '__main__':
    build()
