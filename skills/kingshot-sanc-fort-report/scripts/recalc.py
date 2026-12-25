"""Fill in formula results with LibreOffice, force every font to Calibri and check for errors.

usage:  python3 recalc.py [--font Arial] Weekly_Alliance_Tech_Contribution_<...>.xlsx      (default font: Calibri)

Why: openpyxl writes formulas without results. Excel and Google Sheets calculate them when the
file is opened, but phone previews (WhatsApp, Discord, Files app) show the stored results only,
so without this step they show empty cells. LibreOffice also swaps some fonts (FreeSans), so
every font is set back to Calibri afterwards.

Needs LibreOffice (soffice) with its Python UNO bridge. The script starts it if needed.
Prints the sheets, any error cells (must be none) and the fonts used (must be only Calibri).
"""
import os, re, sys, time, shutil, zipfile, subprocess, tempfile
import openpyxl

args = sys.argv[1:]
FONT = 'Calibri'
if args and args[0] == '--font':
    FONT = args[1]; args = args[2:]
src = os.path.abspath(args[0])


def start_office():
    subprocess.run(['pkill', '-9', 'soffice'], stderr=subprocess.DEVNULL)
    subprocess.Popen(['soffice', '--headless', '--invisible', '--norestore',
                      '--accept=socket,host=localhost,port=2002;urp;'],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def connect():
    import uno
    ctx = uno.getComponentContext()
    res = ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', ctx)
    for _ in range(40):
        try:
            c = res.resolve('uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext')
            return c.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', c)
        except Exception:
            time.sleep(1)
    raise RuntimeError('LibreOffice did not start')


def PV(n, v):
    from com.sun.star.beans import PropertyValue
    p = PropertyValue(); p.Name = n; p.Value = v; return p


CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'


def credits(xml):
    x = xml.decode('utf-8')
    for tag, val in (('dc:creator', CREDIT), ('cp:lastModifiedBy', CREDIT), ('dc:description', ABOUT)):
        if f'<{tag}' in x:
            x = re.sub(rf'<{tag}[^>]*>.*?</{tag}>|<{tag}/>', f'<{tag}>{val}</{tag}>', x, flags=re.S)
        else:
            x = x.replace('</cp:coreProperties>', f'<{tag}>{val}</{tag}></cp:coreProperties>')
    return x.encode('utf-8')


start_office(); desk = connect()
tmp = tempfile.mkdtemp(); work = os.path.join(tmp, 'work.xlsx'); shutil.copy(src, work)
doc = desk.loadComponentFromURL('file://' + work, '_blank', 0, (PV('Hidden', True),))
doc.calculateAll()
doc.storeToURL('file://' + work, (PV('FilterName', 'Calc MS Excel 2007 XML'),))
doc.close(True)
subprocess.run(['pkill', '-9', 'soffice'], stderr=subprocess.DEVNULL)

# every font -> the report font
zi = zipfile.ZipFile(work); zo = zipfile.ZipFile(src, 'w', zipfile.ZIP_DEFLATED)
for it in zi.infolist():
    d = zi.read(it.filename)
    if it.filename == 'xl/styles.xml':
        d = re.sub(rb'<name val="[^"]*"/>', b'<name val="' + FONT.encode() + b'"/>', d)
    if it.filename == 'docProps/core.xml':      # LibreOffice rewrites the properties: put the credits back
        d = credits(d)
    zo.writestr(it, d)
zo.close(); zi.close()

wb = openpyxl.load_workbook(src, data_only=True)
bad = [(ws.title, c.coordinate, c.value) for ws in wb for row in ws.iter_rows() for c in row
       if isinstance(c.value, str) and re.match(r'(#N/A|#VALUE!|#REF!|#DIV/0!|#NAME\?|#NUM!|#NULL!|Err:\d+)$', c.value)]
fonts = {c.font.name for ws in openpyxl.load_workbook(src) for row in ws.iter_rows() for c in row if c.value is not None}
print('sheets:', wb.sheetnames)
print('errors:', bad or 'none')
print('fonts:', fonts)
sys.exit(1 if bad or fonts != {FONT} else 0)
