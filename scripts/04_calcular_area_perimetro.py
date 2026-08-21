import socket, json, struct, time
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

SRC = r'C:\Users\USUARIO\Downloads\limites2_utm.shp'

# 1. Remover camada do QGIS para liberar o arquivo
print("Removendo camada do QGIS...")
layers = qgis({'type': 'get_layers'})
todas = layers.get('result', {}).get('layers', [])
for l in todas:
    if 'limites2_utm' in l['name'].lower():
        r = qgis({'type': 'remove_layer', 'params': {'layer_id': l['id']}})
        print(f"  Removida: {l['name']} -> {r.get('status')}")

time.sleep(1)

# 2. Calcular e adicionar colunas area e perimetro
print("\nCalculando area e perimetro (CRS UTM - metros)...")
gdf = gpd.read_file(SRC)
print(f"  CRS: {gdf.crs}")

# Calcular (CRS ja esta em metros - UTM 25S SIRGAS2000)
gdf['area_m2']  = gdf.geometry.area.round(4)
gdf['perim_m']  = gdf.geometry.length.round(4)

print("\nResultados:")
print(f"{'parte_id':>10} {'area_m2':>12} {'perim_m':>12}")
print("-" * 36)
for _, row in gdf.iterrows():
    print(f"{int(row['parte_id']):>10} {row['area_m2']:>12.4f} {row['perim_m']:>12.4f}")

# 3. Salvar
gdf.to_file(SRC, driver='ESRI Shapefile', encoding='utf-8')
print(f"\nArquivo salvo: {SRC}")
print(f"Colunas: {[c for c in gdf.columns if c != 'geometry']}")

# 4. Recarregar no QGIS
print("\nRecarregando no QGIS...")
r = qgis({
    'type': 'add_vector_layer',
    'params': {
        'path': SRC.replace('\\', '/'),
        'layer_name': 'limites2_utm (SIRGAS2000 UTM 25S)'
    }
})
print(json.dumps(r, indent=2, ensure_ascii=False))

# 5. Zoom
if r.get('status') == 'success':
    lid = r['result']['id']
    z = qgis({'type': 'zoom_to_layer', 'params': {'layer_id': lid}})
    print(f"Zoom: {z.get('status')}")
