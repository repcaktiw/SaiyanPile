# Build: python -m PyInstaller --noconfirm SaiyanPile.spec
# SAIYANPILE_ONEDIR=1 selects an unpacked diagnostic distribution.
import os
from pathlib import Path
from importlib.metadata import distribution
from PyInstaller.utils.hooks import collect_data_files, copy_metadata
from PyInstaller.utils.hooks.tcl_tk import tcltk_info

if not tcltk_info.available:
    raise RuntimeError('Tcl/Tk niedostępne dla procesu budowania. Sprawdź instalację Pythona i uprawnienia; nie wolno budować EXE bez Tk.')

datas = collect_data_files('customtkinter')
datas += [('README.md', '.'), ('docs', 'docs')]
for package in ['numpy', 'shapely', 'customtkinter', 'matplotlib', 'reportlab',
                'Pillow', 'defusedxml', 'darkdetect', 'packaging', 'contourpy',
                'cycler', 'fonttools', 'kiwisolver', 'pyparsing', 'python-dateutil',
                'charset-normalizer', 'tzdata']:
    datas += copy_metadata(package)
    dist = distribution(package)
    for file in dist.files or []:
        if any(token in str(file).lower() for token in ['license', 'copying', 'notice']):
            path = Path(dist.locate_file(file))
            if path.is_file():
                datas.append((str(path), 'third_party/' + package + '/' + str(file.parent)))

a = Analysis(['main.py'], pathex=[], binaries=[], datas=datas,
             hiddenimports=['PIL._tkinter_finder'],
             hookspath=[], hooksconfig={'matplotlib': {'backends': ['Agg']}},
             runtime_hooks=[], excludes=['pytest', 'pypdf', 'scipy', 'IPython', 'notebook'],
             noarchive=False)
pyz = PYZ(a.pure)
if os.environ.get('SAIYANPILE_ONEDIR') == '1':
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='SaiyanPile',
              debug=False, strip=False, upx=False, console=False)
    coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='SaiyanPile')
else:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name='SaiyanPile',
              debug=False, strip=False, upx=False, console=False)
