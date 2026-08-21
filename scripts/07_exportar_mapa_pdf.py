import socket, json, struct

HOST = '127.0.0.1'
PORT = 9876

def send_lp(sock, data):
    enc = data.encode('utf-8')
    sock.sendall(struct.pack('>I', len(enc)) + enc)

def recv_lp(sock):
    raw = recvall(sock, 4)
    if not raw:
        return None
    n = struct.unpack('>I', raw)[0]
    return recvall(sock, n)

def recvall(sock, n):
    buf = b''
    while len(buf) < n:
        pkt = sock.recv(n - len(buf))
        if not pkt:
            return None
        buf += pkt
    return buf

def qgis(cmd):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(20)
        s.connect((HOST, PORT))
        send_lp(s, json.dumps(cmd))
        resp = recv_lp(s)
        return json.loads(resp.decode('utf-8')) if resp else {}

# Codigo PyQGIS para gerar o Layout em PDF
pyqgis_code = """
from qgis.core import (QgsProject, QgsPrintLayout, QgsLayoutItemMap,
                       QgsLayoutItemLabel, QgsLayoutItemScaleBar, QgsLayoutItemLegend, 
                       QgsLayoutExporter, QgsLayoutPoint, QgsLayoutSize, QgsUnitTypes)
from PyQt5.QtGui import QFont

project = QgsProject.instance()
manager = project.layoutManager()

# Remover layout anterior se existir
layout_name = "Layout_Automatizado_MCP"
existing = manager.layoutByName(layout_name)
if existing:
    manager.removeLayout(existing)

# Criar novo layout
layout = QgsPrintLayout(project)
layout.initializeDefaults() # Cria com padrao A4 Paisagem
layout.setName(layout_name)
manager.addLayout(layout)

# 1. Adicionar o Mapa
map_item = QgsLayoutItemMap(layout)
map_item.setRect(20, 20, 20, 20)
# Ajustar tamanho e posicao (A4 é 297x210 mm)
map_item.attemptMove(QgsLayoutPoint(10, 25, QgsUnitTypes.LayoutMillimeters))
map_item.attemptResize(QgsLayoutSize(200, 175, QgsUnitTypes.LayoutMillimeters))

# Encontrar a extensao da camada limites2_utm para dar o zoom
layer_extent = None
for layer in project.mapLayers().values():
    if 'limites2_utm' in layer.name().lower():
        layer_extent = layer.extent()
        # Expandir um pouco a extensao para não colar na borda
        layer_extent.scale(1.2)
        break

if layer_extent:
    map_item.setExtent(layer_extent)
else:
    # Fallback se nao achar a camada
    try:
        map_item.setExtent(iface.mapCanvas().extent())
    except:
        pass

layout.addLayoutItem(map_item)

# 2. Adicionar o Título
title = QgsLayoutItemLabel(layout)
title.setText("Mapa de Parcelamento de Áreas (Automático via MCP)")
title.setFont(QFont("Arial", 22, QFont.Bold))
title.adjustSizeToText()
layout.addLayoutItem(title)
title.attemptMove(QgsLayoutPoint(10, 5, QgsUnitTypes.LayoutMillimeters))

# 3. Adicionar Legenda
legend = QgsLayoutItemLegend(layout)
legend.setTitle("Legenda")
legend.setLinkedMap(map_item)
layout.addLayoutItem(legend)
legend.attemptMove(QgsLayoutPoint(220, 25, QgsUnitTypes.LayoutMillimeters))

# 4. Adicionar Barra de Escala
scalebar = QgsLayoutItemScaleBar(layout)
scalebar.setLinkedMap(map_item)
scalebar.applyDefaultSize()
layout.addLayoutItem(scalebar)
scalebar.attemptMove(QgsLayoutPoint(10, 205, QgsUnitTypes.LayoutMillimeters))

# 5. Exportar para PDF
pdf_path = r"G:\\Meu Drive\\AGENTES\\QGIS\\dados\\mapa_layout_automatico.pdf"
exporter = QgsLayoutExporter(layout)
settings = QgsLayoutExporter.PdfExportSettings()

result_code = exporter.exportToPdf(pdf_path, settings)

result = {
    "status": "ok", 
    "pdf_path": pdf_path, 
    "export_result_code": result_code,
    "msg": "0 significa Sucesso no QGIS"
}
result
"""

print("Enviando comando para o QGIS gerar o Layout PDF...")
r = qgis({
    'type': 'execute_code',
    'params': {'code': pyqgis_code}
})

print(json.dumps(r, indent=2, ensure_ascii=False))
