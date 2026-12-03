"""Packaged acceptance smoke. No network, returns a JSON result and test artifacts."""
import json
from pathlib import Path
import traceback


def run(folder):
    folder = Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    try:
        import numpy as np
        from saiyanpile.model import Mesh
        from saiyanpile.engine import Options, analyze, calculate
        from saiyanpile.landxml import save, load
        from saiyanpile.view import render
        from saiyanpile.report import export_pdf
        from saiyanpile.gui import App
        points = np.array([[0,0,3],[1,0,3],[1,1,3],[0,1,3]],float)
        top = Mesh('Autotest',points,[[0,1,2],[0,2,3]],'meter','EPSG:2180')
        a = analyze(top,options=Options('B',level=1))
        r = calculate(a)
        assert abs(r.above-2) < 1e-10 and r.below == 0
        save(folder/'roundtrip.xml',[top])
        np.testing.assert_array_equal(load(folder/'roundtrip.xml').faces,top.faces)
        png = render(top,45,False)
        (folder/'preview.png').write_bytes(png)
        export_pdf(folder/'report.pdf','Autotest EXE','2026-12-03',r,png,45)
        app = App()
        app.update()
        app.destroy()
        data = {'ok':True,'above':r.above,'tk':True,'pdf':True,'landxml_roundtrip':True}
    except Exception:
        data = {'ok':False,'traceback':traceback.format_exc()}
    (folder/'selftest.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    return 0 if data['ok'] else 1
