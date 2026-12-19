"""Builds KurzFiler.app (Apple Silicon) from the official Electron macOS arm64 runtime."""
import json, os, time, plistlib, shutil, subprocess, zipfile, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP = os.environ.get('ELECTRON_ZIP', ROOT + '/build/cache/electron-v39.2.7-darwin-arm64.zip')
RC = os.environ.get('RCODESIGN', 'rcodesign')
OUT = ROOT + '/dist'
APP = OUT + '/KurzFiler.app'
BUNDLE_ID = 'io.github.kurzfiler.mac'
with open(ROOT + '/app/package.json') as f: VERSION = json.load(f)['version']

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
# unzip preserving symlinks and permissions (Python's zipfile drops them, so use unzip)
subprocess.check_call(['unzip', '-q', ZIP, 'Electron.app/*', '-d', OUT])
os.rename(OUT + '/Electron.app', APP)
res = APP + '/Contents/Resources'
for f in ['default_app.asar']:
    p = os.path.join(res, f)
    if os.path.exists(p): os.remove(p)
os.remove(res + '/electron.icns')
shutil.copy(ROOT + '/build/kurzfiler.icns', res + '/kurzfiler.icns')
os.makedirs(res + '/app')
for f in ['index.html', 'app.css', 'app.js', 'krz-core.js', 'main.js', 'preload.js', 'package.json']:
    shutil.copy(os.path.join(ROOT, 'app', f), res + '/app/' + f)
shutil.copy(ROOT + '/LICENSE', res + '/app/LICENSE')

doc_types = [{
    'CFBundleTypeName': 'Kurzweil K2000/K2500/K2600 File',
    'CFBundleTypeRole': 'Editor',
    'LSHandlerRank': 'Owner',
    'CFBundleTypeExtensions': ['krz', 'k25', 'k26', 'KRZ', 'K25', 'K26'],
    'CFBundleTypeIconFile': 'kurzfiler.icns',
    'LSItemContentTypes': ['io.github.kurzfiler.krz'],
}]
utis = [{
    'UTTypeIdentifier': 'io.github.kurzfiler.krz',
    'UTTypeDescription': 'Kurzweil K2000/K2500/K2600 File',
    'UTTypeConformsTo': ['public.data'],
    'UTTypeIconFile': 'kurzfiler.icns',
    'UTTypeTagSpecification': {'public.filename-extension': ['krz', 'k25', 'k26']},
}]
pl_path = APP + '/Contents/Info.plist'
with open(pl_path, 'rb') as f: pl = plistlib.load(f)
pl.update({
    'CFBundleName': 'KurzFiler', 'CFBundleDisplayName': 'KurzFiler', 'CFBundleIdentifier': BUNDLE_ID,
    'CFBundleShortVersionString': VERSION, 'CFBundleVersion': VERSION, 'CFBundleIconFile': 'kurzfiler.icns',
    'CFBundleDocumentTypes': doc_types, 'UTExportedTypeDeclarations': utis,
    'LSApplicationCategoryType': 'public.app-category.music',
    'NSHumanReadableCopyright': 'GNU GPL v3 or later. Based on KurzFiler by Marc Halbrügge and Sven Thoennissen.',
})
for k in ['ElectronAsarIntegrity', 'NSBluetoothAlwaysUsageDescription', 'NSBluetoothPeripheralUsageDescription', 'NSCameraUsageDescription', 'NSAudioCaptureUsageDescription']:
    pl.pop(k, None)
with open(pl_path, 'wb') as f: plistlib.dump(pl, f)
# helper bundle ids
fw = APP + '/Contents/Frameworks'
for name in os.listdir(fw):
    if name.startswith('Electron Helper') and name.endswith('.app'):
        hp = fw + '/' + name + '/Contents/Info.plist'
        with open(hp, 'rb') as f: h = plistlib.load(f)
        suffix = name[len('Electron Helper'):-4].strip(' ()').lower().replace(' ', '')
        h['CFBundleExecutable'] = name[:-4]
        h['CFBundleIdentifier'] = BUNDLE_ID + '.helper' + ('.' + suffix if suffix else '')
        with open(hp, 'wb') as f: plistlib.dump(h, f)

# ad-hoc code signature for the whole bundle (required for Apple Silicon)
subprocess.check_call([RC, 'sign', APP], stdout=subprocess.DEVNULL)
print('signed')
info = subprocess.run([RC, 'print-signature-info', APP], capture_output=True, text=True).stdout
print('\n'.join(l for l in info.splitlines() if 'identifier' in l or 'flags' in l or 'path' in l)[:3000])

# package: a DMG on macOS (needs hdiutil), a zip elsewhere (for local tests)
shutil.copy(ROOT + '/build/How to install.txt', OUT + '/How to install.txt')
if shutil.which('hdiutil'):
    stage = OUT + '/dmg'
    os.makedirs(stage)
    subprocess.check_call(['ditto', APP, stage + '/KurzFiler.app'])  # keeps symlinks and signature
    os.symlink('/Applications', stage + '/Applications')
    shutil.copy(OUT + '/How to install.txt', stage + '/How to install.txt')
    dmg = OUT + '/KurzFiler-mac-arm64.dmg'
    for attempt in range(5):  # hdiutil sometimes fails with "Resource busy" on CI machines
        r = subprocess.run(['hdiutil', 'create', '-volname', 'KurzFiler ' + VERSION, '-srcfolder', stage,
                            '-fs', 'HFS+', '-format', 'UDZO', '-ov', dmg])
        if r.returncode == 0: break
        time.sleep(5)
    else:
        sys.exit('hdiutil create failed')
    shutil.rmtree(stage)
    out = dmg
else:
    print('hdiutil not found (not macOS): making a zip instead of a DMG')
    os.chdir(OUT)
    subprocess.check_call(['zip', '-qry', 'KurzFiler-mac-arm64.zip', 'KurzFiler.app', 'How to install.txt'])
    out = OUT + '/KurzFiler-mac-arm64.zip'
print(out, os.path.getsize(out) // 1048576, 'MB')
