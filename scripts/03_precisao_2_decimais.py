import socket, json, struct, time, math
import geopandas as gpd
import fiona
from fiona.crs import from_epsg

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

def truncar2(x):
    return math.trunc(x * 100) / 100

SRC = r'C:\Users\USUARIO\Downloads\limites2_utm.shp'

# 1. Remover camada do QGIS
print("Removendo camada do QGIS...")
layers = qgis({'type': 'get_layers'})
for l in layers.get('result', {}).get('layers', []):
    if 'limites2_utm' in l['name'].lower():
        r = qgis({'type': 'remove_layer', 'params': {'layer_id': l['id']}})
        print(f"  Removida: {l['name']} -> {r.get('status')}")

time.sleep(1)

# 2. Ler dados
gdf = gpd.read_file(SRC)

# 3. Escrever com schema explícito: float:10.2 = 10 dígitos totais, 2 decimais
print("\nEscrevendo shapefile com schema float:10.2 ...")

schema = {
    'geometry': 'Polygon',
    'properties': {
        'parte_id': 'int',
        'area_m2':  'float:10.2',   # força exatamente 2 casas decimais no DBF
        'perim_m':  'float:10.2',
    }
}

with fiona.open(SRC, 'w', driver='ESRI Shapefile',
                schema=schema, crs=gdf.crs.to_wkt()) as dst:
    for _, row in gdf.iterrows():
        dst.write({
            'geometry': row.geometry.__geo_interface__,
            'properties': {
                'parte_id': int(row['parte_id']),
                'area_m2':  truncar2(row.geometry.area),
                'perim_m':  truncar2(row.geometry.length),
            }
        })

print("Arquivo salvo com precisao de 2 casas decimais!")

# Verificar resultado
gdf2 = gpd.read_file(SRC)
print(f"\n{'parte_id':>10} {'area_m2':>10} {'perim_m':>10}")
print("-" * 32)
for _, row in gdf2.iterrows():
    print(f"{int(row['parte_id']):>10} {row['area_m2']:>10.2f} {row['perim_m']:>10.2f}")

# 4. Recarregar no QGIS
print("\nRecarregando no QGIS...")
r = qgis({
    'type': 'add_vector_layer',
    'params': {
        'path': SRC.replace('\\', '/'),
        'layer_name': 'limites2_utm (SIRGAS2000 UTM 25S)'
    }
})

if r.get('status') == 'success':
    lid = r['result']['id']
    qgis({'type': 'zoom_to_layer', 'params': {'layer_id': lid}})
    print(f"Recarregada com sucesso! ({r['result']['feature_count']} feicoes)")
else:
    print("Erro:", r)
