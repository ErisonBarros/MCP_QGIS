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
        s.settimeout(15)
        s.connect((HOST, PORT))
        send_lp(s, json.dumps(cmd))
        resp = recv_lp(s)
        return json.loads(resp.decode('utf-8')) if resp else {}

# Código PyQGIS para adicionar Google Satellite via XYZ Tile
# URI padrão para XYZ tiles no QGIS
pyqgis_code = """
from qgis.core import QgsRasterLayer, QgsProject

# URI do tile XYZ Google Satellite
uri = (
    "type=xyz"
    "&url=https://mt1.google.com/vt/lyrs%3Ds%26x%3D%7Bx%7D%26y%3D%7By%7D%26z%3D%7Bz%7D"
    "&zmax=19"
    "&zmin=0"
    "&crs=EPSG:3857"
)

layer = QgsRasterLayer(uri, "Google Satellite", "wms")

if layer.isValid():
    QgsProject.instance().addMapLayer(layer, False)
    root = QgsProject.instance().layerTreeRoot()
    root.insertLayer(len(root.children()), layer)
    iface.mapCanvas().setExtent(layer.extent())
    iface.mapCanvas().refresh()
    result = {"status": "ok", "layer": layer.name(), "valid": True}
else:
    result = {"status": "error", "msg": "Camada invalida - " + layer.error().message()}

result
"""

print("Enviando codigo PyQGIS para o QGIS...")
r = qgis({
    'type': 'execute_code',
    'params': {'code': pyqgis_code}
})
print(json.dumps(r, indent=2, ensure_ascii=False))
