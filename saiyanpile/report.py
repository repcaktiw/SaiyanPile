"""ReportLab flowables make future report sections independent of pagination."""
from datetime import date
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape
import matplotlib
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from .engine import MODES


def clean(text):
    for symbol in ('⚠', '⛔', 'ℹ'):
        text = text.replace(symbol, 'UWAGA:' if symbol != 'ℹ' else 'Informacja:')
    return text.replace('–', '-').replace('—', '-')


def export_pdf(path, title, report_date, result, preview_png, angle):
    date.fromisoformat(report_date)  # predictable validation independent of UI
    font_dir = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf'
    if 'Pile' not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont('Pile', str(font_dir / 'DejaVuSans.ttf')))
        pdfmetrics.registerFont(TTFont('PileBold', str(font_dir / 'DejaVuSans-Bold.ttf')))
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle('PileTitle', fontName='PileBold', fontSize=20, leading=25, textColor=colors.HexColor('#172832'), spaceAfter=12))
    styles.add(ParagraphStyle('PileBody', fontName='Pile', fontSize=9, leading=13, spaceAfter=6))
    styles.add(ParagraphStyle('PileHead', fontName='PileBold', fontSize=12, leading=16, spaceBefore=12, spaceAfter=8))
    p = lambda text, style='PileBody': Paragraph(escape(clean(str(text))), styles[style])
    story = [p(title.strip() or 'Analiza objętości hałdy', 'PileTitle'),
             p(f'Data: {report_date} | Tryb: {MODES[result.mode]}'),
             p(f'Góra: {result.sources["góra"]}'), p(f'Odniesienie: {result.sources["dół"]}'),
             Image(BytesIO(preview_png), width=174*mm, height=113.1*mm),
             p(f'Rzut izometryczny, azymut {angle % 360}°. Kolory przedstawiają rzędne. Bez przewyższenia pionowego.'),
             p('Wyniki obliczeń', 'PileHead')]
    rows = [[p(label), p(f'{value:,.2f}'.replace(',', ' ').replace('.', ',') + ' ' + unit)] for label, value, unit in result.rows()]
    table = Table(rows, colWidths=[112*mm, 62*mm], hAlign='LEFT')
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,2),colors.HexColor('#E5F5F2')),
                              ('LINEBELOW',(0,2),(-1,2),.6,colors.HexColor('#007F75')),
                              ('VALIGN',(0,0),(-1,-1),'TOP'), ('LEFTPADDING',(0,0),(-1,-1),7),
                              ('RIGHTPADDING',(0,0),(-1,-1),7), ('TOPPADDING',(0,0),(-1,-1),4)]))
    story += [table, p('Bilans = objętość powyżej minus objętość poniżej. Pola 2D i 3D dotyczą modelu góry.'),
              p('Pola i rzędne po wypełnieniu dziur.' if result.modified_top else 'Pola i rzędne dotyczą wczytanej góry.'),
              p('Interpretacja i ostrzeżenia', 'PileHead')]
    story += [p(m) for m in result.messages]
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont('Pile', 8)
        canvas.setFillColor(colors.HexColor('#526A76'))
        canvas.drawString(18*mm, 12*mm, 'SaiyanPile | LandXML TIN | 0.1.0')
        canvas.drawRightString(192*mm, 12*mm, f'Strona {doc.page}')
        canvas.restoreState()
    SimpleDocTemplate(str(path), pagesize=(210*mm,297*mm), leftMargin=18*mm, rightMargin=18*mm,
                      topMargin=16*mm, bottomMargin=20*mm, title=title, author='SaiyanPile').build(story, onFirstPage=footer, onLaterPages=footer)
