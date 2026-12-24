"""Regenerate social cards using local Chrome after changing cover art or titles."""
import subprocess, tempfile, shutil, os
from pathlib import Path
from html import escape
from build import books,cover

chrome=os.getenv("CHROME") or shutil.which("google-chrome") or shutil.which("chromium") or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
with tempfile.TemporaryDirectory() as tmp:
    def capture(html,output,size):
        preview=Path(tmp)/'preview.html'
        preview.write_text(f'<!doctype html><meta charset="utf-8"><base href="{Path.cwd().as_uri()}/">'+html)
        subprocess.run([chrome,'--headless','--disable-background-networking','--user-data-dir='+tmp+'/profile','--window-size='+size,'--screenshot='+str(output.resolve()),preview.as_uri()],check=True)
    for b in books+[None]:
        title=escape(b['title']) if b else 'Planthopper Press'
        subtitle=escape(b['author']) if b else 'Bold, unusual stories from Seattle'
        art=cover(b) if b else '<img width="380" src="assets/planthopper-logo.svg">'
        name=b['slug'] if b else 'press'
        capture(f'''<link rel="stylesheet" href="assets/styles.css">
<style>body{{display:grid;grid-template-columns:1fr 380px;align-items:center;padding:0 70px;height:630px}}
.title-art,.cover-panel{{width:330px;margin:auto}}h1{{font:normal 100px/1 var(--serif);letter-spacing:-5px;margin:35px 0}}
p{{font:italic 44px var(--serif);color:#70446c}}strong{{letter-spacing:5px;font-size:19px}}</style>
<div><strong>PLANTHOPPER PRESS</strong><h1>{title}</h1><p>{subtitle}</p></div>{art}''',Path('assets/social')/(name+'.png'),'1200,630')
