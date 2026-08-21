import socket, json, struct, time, os
import geopandas as gpd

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
        s.settimeout(10)
        s.connect((HOST, PORT))
        send_lp(s, json.dumps(cmd))
        resp = recv_lp(s)
        return json.loads(resp.decode('utf-8')) if resp else {}

SRC = r'G:\Meu Drive\AGENTES\QGIS\dados\limites2_utm.shp'
DST = r'G:\Meu Drive\AGENTES\QGIS\dados\centroides_utm.shp'

print("Lendo os poligonos...")
gdf = gpd.read_file(SRC)

# Calcular centroides
print("Calculando centroides...")
gdf_centroides = gdf.copy()
gdf_centroides.geometry = gdf_centroides.geometry.centroid

# Salvar o shapefile de pontos
print(f"Salvando em {DST}...")
gdf_centroides.to_file(DST, driver='ESRI Shapefile', encoding='utf-8')

print("Carregando pontos no QGIS...")
r = qgis({
    'type': 'add_vector_layer',
    'params': {
        'path': DST.replace('\\', '/'),
        'layer_name': 'Centróides UTM'
    }
})

print(json.dumps(r, indent=2, ensure_ascii=False))
