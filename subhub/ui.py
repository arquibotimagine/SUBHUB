import re
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QGridLayout,QLabel,QLineEdit,
 QPushButton,QComboBox,QSpinBox,QFileDialog,QListWidget,QListWidgetItem,QMessageBox,QTabWidget,
 QTableWidget,QTableWidgetItem,QHeaderView,QGroupBox,QFormLayout,QCheckBox,QSplitter,QAbstractItemView)
from .config import load_settings,save_settings
from .tmdb import TMDB
from .providers.subdl import SubDL
from .providers.opensubtitles import OpenSubtitles
from . import db
STYLE = '''
QWidget {background:#171a21;color:#e8eaf0;font-size:10pt}
QLineEdit,QComboBox,QSpinBox,QListWidget,QTableWidget {background:#222733;border:1px solid #353d4d;border-radius:6px;padding:7px}
QPushButton {background:#5369d8;border:0;border-radius:6px;padding:9px 14px;color:white;font-weight:600}
QPushButton:hover {background:#6579e9}
QTabBar::tab {background:#222733;padding:10px 18px;margin-right:3px}
QTabBar::tab:selected {background:#5369d8}
QGroupBox {border:1px solid #353d4d;border-radius:8px;margin-top:10px;padding:10px;font-weight:600}
QGroupBox::title {subcontrol-origin:margin;left:10px;padding:0 5px}
QHeaderView::section {background:#252b37;padding:7px;border:0}
'''
class MainWindow(QMainWindow):
 def __init__(self):
  super().__init__(); self.setWindowTitle("SUBHUB — Subtitle Library Manager"); self.resize(1180,780)
  self.s=load_settings(); self.results_meta=[]; self.media=None; self.subs=[]; self.video=""
  db.init_db(); self.setStyleSheet(STYLE); self.build(); self.load_library()
 def build(self):
  root=QWidget(); self.setCentralWidget(root); outer=QVBoxLayout(root); outer.setContentsMargins(18,18,18,18)
  h=QHBoxLayout(); logo=QLabel("▣  SUBHUB"); logo.setStyleSheet("font-size:22pt;font-weight:800;color:#91a2ff")
  h.addWidget(logo); h.addStretch(); h.addWidget(QLabel("METADATA  /  MULTI-SOURCE SUBTITLES  /  LOCAL LIBRARY")); outer.addLayout(h)
  self.tabs=QTabWidget(); outer.addWidget(self.tabs); self.tabs.addTab(self.search_tab(),"Buscar y descargar")
  self.tabs.addTab(self.library_tab(),"Biblioteca"); self.tabs.addTab(self.settings_tab(),"Ajustes")
  self.status=QLabel("Listo. Configura tus API keys en Ajustes."); outer.addWidget(self.status)
 def search_tab(self):
  w=QWidget(); l=QVBoxLayout(w); box=QGroupBox("1 · Buscar metadatos"); g=QGridLayout(box)
  self.kind=QComboBox(); self.kind.addItem("Serie","tv"); self.kind.addItem("Película","movie")
  self.query=QLineEdit(); self.query.setPlaceholderText("Hannibal, The Office, Inception…")
  b=QPushButton("Buscar en TMDB"); b.clicked.connect(self.search_meta)
  g.addWidget(QLabel("Tipo"),0,0);g.addWidget(self.kind,0,1);g.addWidget(QLabel("Título"),0,2);g.addWidget(self.query,0,3);g.addWidget(b,0,4);l.addWidget(box)
  split=QSplitter(Qt.Horizontal); left=QWidget(); lv=QVBoxLayout(left);lv.addWidget(QLabel("Resultados TMDB"))
  self.meta_list=QListWidget();self.meta_list.itemSelectionChanged.connect(self.select_meta);lv.addWidget(self.meta_list)
  right=QWidget();rv=QVBoxLayout(right);self.info=QLabel("Selecciona un título.");self.info.setWordWrap(True);rv.addWidget(self.info)
  ep=QGroupBox("2 · Episodio e idioma");eg=QGridLayout(ep)
  self.season=QSpinBox();self.season.setRange(0,99);self.season.setValue(1)
  self.episode=QSpinBox();self.episode.setRange(1,999);self.episode.setValue(1)
  self.lang=QComboBox()
  for n,c in [("Español","es"),("Inglés","en"),("Francés","fr"),("Portugués","pt"),("Italiano","it"),("Alemán","de"),("Japonés","ja"),("Ruso","ru")]:self.lang.addItem(n,c)
  eg.addWidget(QLabel("Temporada"),0,0);eg.addWidget(self.season,0,1);eg.addWidget(QLabel("Episodio"),0,2);eg.addWidget(self.episode,0,3);eg.addWidget(QLabel("Idioma"),1,0);eg.addWidget(self.lang,1,1,1,3)
  sb=QPushButton("Buscar en todos los proveedores");sb.clicked.connect(self.search_subs);eg.addWidget(sb,2,0,1,4);rv.addWidget(ep)
  fb=QGroupBox("3 · Vídeo local");fl=QHBoxLayout(fb);self.video_label=QLabel("Ningún archivo seleccionado")
  pick=QPushButton("Elegir vídeo…");pick.clicked.connect(self.pick_video);fl.addWidget(self.video_label,1);fl.addWidget(pick);rv.addWidget(fb)
  split.addWidget(left);split.addWidget(right);split.setSizes([370,650]);l.addWidget(split,2)
  rb=QGroupBox("4 · Resultados");rl=QVBoxLayout(rb);self.table=QTableWidget(0,7);self.table.setHorizontalHeaderLabels(["Proveedor","Archivo","Idioma","Formato","FPS","Release","HI"])
  self.table.horizontalHeader().setSectionResizeMode(1,QHeaderView.Stretch);self.table.setSelectionBehavior(QAbstractItemView.SelectRows);self.table.setEditTriggers(QAbstractItemView.NoEditTriggers);rl.addWidget(self.table)
  dl=QPushButton("Descargar junto al vídeo");dl.clicked.connect(self.download);rl.addWidget(dl,alignment=Qt.AlignRight);l.addWidget(rb,2);return w
 def library_tab(self):
  w=QWidget();l=QVBoxLayout(w);self.lib=QTableWidget(0,7);self.lib.setHorizontalHeaderLabels(["Título","S","E","Idioma","Proveedor","Archivo","Fecha"]);self.lib.horizontalHeader().setSectionResizeMode(5,QHeaderView.Stretch);l.addWidget(self.lib)
  b=QPushButton("Actualizar");b.clicked.connect(self.load_library);l.addWidget(b,alignment=Qt.AlignRight);return w
 def settings_tab(self):
  w=QWidget();l=QVBoxLayout(w);box=QGroupBox("Credenciales API");f=QFormLayout(box)
  self.tmdb=QLineEdit(self.s["tmdb_token"]);self.tmdb.setEchoMode(QLineEdit.Password)
  self.subdl=QLineEdit(self.s["subdl_key"]);self.subdl.setEchoMode(QLineEdit.Password)
  self.oskey=QLineEdit(self.s["opensubtitles_key"]);self.oskey.setEchoMode(QLineEdit.Password)
  self.agent=QLineEdit(self.s["opensubtitles_user_agent"])
  f.addRow("TMDB Read Access Token",self.tmdb);f.addRow("SubDL API key",self.subdl);f.addRow("OpenSubtitles API key",self.oskey);f.addRow("OpenSubtitles User-Agent",self.agent);l.addWidget(box)
  opts=QGroupBox("Guardado local");of=QFormLayout(opts);self.rename=QCheckBox("Usar el nombre del vídeo para el subtítulo");self.rename.setChecked(self.s.get("auto_rename",True))
  self.overwrite=QCheckBox("Permitir sobrescribir archivos existentes");self.overwrite.setChecked(self.s.get("overwrite",False));of.addRow(self.rename);of.addRow(self.overwrite);l.addWidget(opts)
  b=QPushButton("Guardar ajustes");b.clicked.connect(self.save);l.addWidget(b,alignment=Qt.AlignLeft)
  l.addWidget(QLabel("Las claves se guardan localmente en %APPDATA%\\\\SUBHUB."));l.addStretch();return w
 def save(self):
  self.s.update(tmdb_token=self.tmdb.text().strip(),subdl_key=self.subdl.text().strip(),opensubtitles_key=self.oskey.text().strip(),opensubtitles_user_agent=self.agent.text().strip(),auto_rename=self.rename.isChecked(),overwrite=self.overwrite.isChecked())
  save_settings(self.s);self.status.setText("Ajustes guardados.")
 def search_meta(self):
  try:
   self.results_meta=TMDB(self.s["tmdb_token"]).search(self.query.text().strip(),self.kind.currentData());self.meta_list.clear()
   for x in self.results_meta:
    title=x.get("name") or x.get("title") or "Sin título";date=x.get("first_air_date") or x.get("release_date") or ""
    self.meta_list.addItem(f"{title} ({date[:4] or 'Año desconocido'})")
   self.status.setText(f"TMDB: {len(self.results_meta)} resultados.")
  except Exception as e:self.error(e)
 def select_meta(self):
  i=self.meta_list.currentRow()
  if i<0:return
  raw=self.results_meta[i];kind=self.kind.currentData()
  try:
   api=TMDB(self.s["tmdb_token"]);d=api.details(raw["id"],kind);x=api.external_ids(raw["id"],kind)
   title=d.get("name") or d.get("title") or raw.get("name") or raw.get("title");year=(d.get("first_air_date") or d.get("release_date") or "")[:4]
   self.media={"type":kind,"tmdb_id":raw["id"],"imdb_id":x.get("imdb_id"),"title":title,"year":year}
   self.info.setText(f"<h2>{title}</h2>Año: {year}<br>TMDB: {raw['id']}<br>IMDb: {x.get('imdb_id') or 'No disponible'}<br><br>{d.get('overview') or ''}")
   self.season.setEnabled(kind=="tv");self.episode.setEnabled(kind=="tv");self.status.setText("Metadatos cargados.")
  except Exception as e:self.error(e)
 def search_subs(self):
  if not self.media:QMessageBox.information(self,"Falta título","Selecciona primero un resultado TMDB.");return
  m=self.media.copy()
  if m["type"]=="tv":m.update(season=self.season.value(),episode=self.episode.value())
  lang=self.lang.currentData();self.subs=[];errors=[]
  providers=[]
  if self.s["subdl_key"]:providers.append(SubDL(self.s["subdl_key"]))
  if self.s["opensubtitles_key"]:providers.append(OpenSubtitles(self.s["opensubtitles_key"],self.s["opensubtitles_user_agent"]))
  if not providers:QMessageBox.warning(self,"Faltan claves","Configura SubDL u OpenSubtitles en Ajustes.");return
  self.status.setText("Consultando proveedores…")
  for p in providers:
   try:
    for item in p.search(m,lang):item["_provider"]=p;self.subs.append(item)
   except Exception as e:errors.append(f"{p.name}: {e}")
  self.table.setRowCount(len(self.subs))
  for r,x in enumerate(self.subs):
   vals=[x.get("provider"),x.get("name"),x.get("language"),x.get("format"),x.get("fps"),x.get("release"),"Sí" if x.get("hearing_impaired") else "No"]
   for c,v in enumerate(vals):self.table.setItem(r,c,QTableWidgetItem(str(v or "")))
  self.status.setText(f"{len(self.subs)} resultados. "+" | ".join(errors))
 def pick_video(self):
  p,_=QFileDialog.getOpenFileName(self,"Seleccionar vídeo","","Vídeos (*.mkv *.mp4 *.avi *.mov *.m4v *.wmv);;Todos (*.*)")
  if p:self.video=p;self.video_label.setText(p)
 def download(self):
  r=self.table.currentRow()
  if r<0 or r>=len(self.subs):QMessageBox.information(self,"Selecciona resultado","Selecciona una fila de subtítulo.");return
  if not self.video or not Path(self.video).exists():QMessageBox.information(self,"Selecciona vídeo","Elige el archivo local del episodio.");return
  x=self.subs[r];v=Path(self.video);ext=(x.get("format") or "srt").lower().lstrip(".")
  if ext not in ("srt","ass","ssa","vtt","sub","zip"):ext="srt"
  dest=v.with_suffix("."+ext) if self.s.get("auto_rename",True) else v.parent/(Path(x.get("name","subtitle")).name)
  if dest.exists() and not self.s.get("overwrite",False):QMessageBox.warning(self,"Ya existe",f"Ya existe {dest}. Activa sobrescritura en Ajustes.");return
  try:
   x["_provider"].download(x,dest)
   m=self.media;db.add_download((m["type"],m["tmdb_id"],m.get("imdb_id"),m["title"],m.get("year"),self.season.value() if m["type"]=="tv" else None,self.episode.value() if m["type"]=="tv" else None,str(v),str(dest),x["provider"],x.get("language")))
   self.status.setText(f"Guardado: {dest}");self.load_library();QMessageBox.information(self,"Listo",f"Subtítulo guardado junto al vídeo:\\n{dest}")
  except Exception as e:self.error(e)
 def load_library(self):
  if not hasattr(self,"lib"):return
  rows=db.get_downloads();self.lib.setRowCount(len(rows))
  for r,row in enumerate(rows):
   vals=[row[0],row[1] or "",row[2] or "",row[3] or "",row[4] or "",row[5] or "",row[6] or ""]
   for c,v in enumerate(vals):self.lib.setItem(r,c,QTableWidgetItem(str(v)))
 def error(self,e):
  self.status.setText(f"Error: {e}");QMessageBox.critical(self,"SUBHUB",str(e))
