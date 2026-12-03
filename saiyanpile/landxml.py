"""Strumieniowy odczyt: brak pełnego drzewa XML, osobny wybór powierzchni."""
from array import array
from dataclasses import dataclass
from datetime import datetime
import re
from xml.sax.saxutils import quoteattr
from defusedxml.ElementTree import iterparse
import numpy as np
from .model import Mesh, GeometryError


@dataclass(frozen=True)
class SurfaceInfo:
    index: int
    name: str
    points: int
    faces: int
    description: str = ''


def events(path):
    """Yield detached events and release every child, including ignored surfaces."""
    stack = []
    with open(path, "rb") as stream:
        for event, elem in iterparse(stream, events=("start", "end"), forbid_dtd=True):
            tag = elem.tag.rsplit("}", 1)[-1]
            if event == "start":
                stack.append(elem)
                yield event, tag, dict(elem.attrib), None
            else:
                yield event, tag, dict(elem.attrib), elem.text
                stack.pop()
                if stack:
                    stack[-1].remove(elem)
                elem.clear()


def metadata(path):
    surfaces, unit, crs_tokens = [], None, []
    current = None
    root_seen = False
    for event, tag, attrs, value in events(path):
        if event == "start":
            if not root_seen:
                root_seen = True
                if tag != 'LandXML':
                    raise GeometryError('To nie jest dokument LandXML (nieprawidłowy element główny).')
            if tag in ("Metric", "Imperial"):
                unit = attrs.get("linearUnit")
                if attrs.get("elevationUnit", unit) != unit:
                    unit = f"{unit}; wysokości: {attrs['elevationUnit']}"
            elif tag == "CoordinateSystem":
                for key, text in attrs.items():
                    if key.lower() in ('epsgcode','epsg') and re.fullmatch(r'217[6-9]|2180',text):
                        crs_tokens.append('EPSG:'+text)
                    else:
                        crs_tokens.append(text)
            elif tag == "Surface":
                current = [len(surfaces), attrs.get("name", "Bez nazwy"), 0, 0, attrs.get('desc','')]
        elif tag == "CoordinateSystem":
            crs_tokens.append(value or "")
        elif current is not None:
            if tag == "P":
                current[2] += 1
            elif tag == "F":
                current[3] += 1
            elif tag == "Surface":
                surfaces.append(SurfaceInfo(*current))
                current = None
    if not surfaces:
        raise GeometryError("Plik nie zawiera powierzchni LandXML.")
    crs_text = ' '.join(crs_tokens)
    codes = set(re.findall(r"EPSG\s*[:=]*\s*(217[6-9]|2180)(?!\d)", crs_text, flags=re.IGNORECASE))
    codes.update(re.findall(r'''(?:AUTHORITY|ID)\s*\[\s*["']EPSG["']\s*,\s*["']?(217[6-9]|2180)(?!\d)''', crs_text, flags=re.IGNORECASE))
    crs = f"EPSG:{codes.pop()}" if len(codes) == 1 else None
    return surfaces, unit, crs


def load(path, index=0, progress=lambda *_: None):
    surfaces, unit, crs = metadata(path)
    if index < 0 or index >= len(surfaces):
        raise GeometryError("Nie istnieje wybrana powierzchnia.")
    points, mapping = array("d"), {}
    # Two passes support even Faces before Pnts and nonconsecutive string IDs.
    for pass_no in (0, 1):
        current, active, tin = -1, False, False
        faces, hidden = array("q"), 0
        for event, tag, attrs, value in events(path):
            if event == "start":
                if tag == "Surface":
                    current += 1
                    active = current == index
                if active and tag == "Definition":
                    if attrs.get("surfType", "").upper() != "TIN":
                        raise GeometryError("Obsługiwane są wyłącznie Definition surfType=TIN.")
                    tin = True
                continue
            if active and tin and tag == "P" and pass_no == 0:
                key = attrs.get("id")
                if not key or key in mapping:
                    raise GeometryError("Brak identyfikatora lub powielony identyfikator punktu.")
                try:
                    n, e, z = map(float, (value or "").split())
                except ValueError as exc:
                    raise GeometryError(f"Nieprawidłowy punkt {key}: wymagane N E H.") from exc
                mapping[key] = len(mapping)
                points.extend((e, n, z))
            elif active and tin and tag == "F" and pass_no == 1:
                if attrs.get("i", "0").lower() in ("1", "true"):
                    hidden += 1
                    continue
                refs = (value or "").split()
                if len(refs) != 3:
                    raise GeometryError("Element F nie jest trójkątem.")
                try:
                    faces.extend(mapping[k] for k in refs)
                except KeyError as exc:
                    raise GeometryError(f"Brak punktu wskazanego przez trójkąt: {exc}.") from exc
            if active and tag == "Definition":
                tin = False
            if tag == "Surface":
                active = False
        progress(0.25 + pass_no * 0.25, "Wczytywanie TIN")
    notes = [f"ℹ Pominięto {hidden} trójkątów oznaczonych i=1 (niewidoczne)."] if hidden else []
    if surfaces[index].description:
        notes.append('Opis powierzchni: '+surfaces[index].description)
    return Mesh(surfaces[index].name, np.frombuffer(points, dtype=np.float64).reshape(-1, 3),
                np.frombuffer(faces, dtype=np.int64).reshape(-1, 3), unit, crs, str(path), notes,
                any('Wypełniono dziury' in n for n in notes))


def save(path, meshes):
    """Stream LandXML 1.2; preserve connectivity, 17 significant digits."""
    meshes = list(meshes)
    if not meshes:
        raise GeometryError("Brak powierzchni do zapisu.")
    units = {m.unit for m in meshes}
    crss = {m.crs for m in meshes}
    if len(units) > 1 or len(crss) > 1:
        raise GeometryError("Powierzchnie o różnych metadanych należy eksportować osobno.")
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        now = datetime.now()
        out.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<LandXML xmlns="http://www.landxml.org/schema/LandXML-1.2" version="1.2" date="{now:%Y-%m-%d}" time="{now:%H:%M:%S}" language="Polish" readOnly="false">\n')
        unit = (meshes[0].unit or '').split('; wysokości: ')
        linear = unit[0]
        if linear in ('m','metre'):
            linear = 'meter'
        elevation = f' elevationUnit={quoteattr(unit[1])}' if len(unit) == 2 else ''
        assumed = linear not in ('meter','millimeter','centimeter','kilometer','foot','USSurveyFoot','inch','mile')
        if linear in ('foot','USSurveyFoot','inch','mile'):
            out.write(f'<Units><Imperial areaUnit="squareFoot" linearUnit={quoteattr(linear)} volumeUnit="cubicFeet" temperatureUnit="fahrenheit" pressureUnit="inHG" angularUnit="decimal degrees" directionUnit="decimal degrees"{elevation}/></Units>\n')
        else:
            out.write(f'<Units><Metric areaUnit="squareMeter" linearUnit={quoteattr("meter" if assumed else linear)} volumeUnit="cubicMeter" temperatureUnit="celsius" pressureUnit="milliBars" angularUnit="decimal degrees" directionUnit="decimal degrees"{elevation}/></Units>\n')
        if meshes[0].crs:
            out.write(f'<CoordinateSystem name={quoteattr(meshes[0].crs)} epsgCode={quoteattr(meshes[0].crs.split(":")[-1])}/>\n')
        out.write('<Surfaces>\n')
        for mesh in meshes:
            description = '; '.join(mesh.notes)
            if assumed:
                description += f'; UWAGA: eksport przyjmuje metry bez przeliczenia. Jednostki źródłowe: {mesh.unit or "nieznane"}. Sprawdź interpretację.'
            out.write(f'<Surface name={quoteattr(mesh.name)} desc={quoteattr(description)}><Definition surfType="TIN"><Pnts>\n')
            for i, (e, n, z) in enumerate(mesh.points, 1):
                out.write(f'<P id="{i}">{n:.17g} {e:.17g} {z:.17g}</P>\n')
            out.write('</Pnts><Faces>\n')
            for a, b, c in mesh.faces:
                out.write(f'<F>{a + 1} {b + 1} {c + 1}</F>\n')
            out.write('</Faces></Definition></Surface>\n')
        out.write('</Surfaces></LandXML>\n')
