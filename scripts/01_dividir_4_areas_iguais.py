"""
Divide limites.shp em 4 polígonos de área igual -> limites2.shp
Estratégia: 2 bisseções em cascata (horizontal, depois vertical)
"""

import geopandas as gpd
from shapely.geometry import LineString
from shapely.ops import split, unary_union

SRC = r"C:\Users\USUARIO\Downloads\limites.shp"
DST = r"C:\Users\USUARIO\Downloads\limites2.shp"

# ── 1. Leitura ───────────────────────────────────────────────────────────────
print("Lendo limites.shp ...")
gdf = gpd.read_file(SRC)
print(f"  CRS: {gdf.crs}  |  Feicoes: {len(gdf)}")

poly = unary_union(gdf.geometry)
total_area = poly.area
print(f"  Area total: {total_area:.12f}")

# ── 2. Função de bisseção ────────────────────────────────────────────────────
def bisect_horizontal(geom):
    """Divide geom em duas partes de área igual com linha horizontal."""
    minx, miny, maxx, maxy = geom.bounds
    lo, hi = miny, maxy
    for _ in range(80):
        mid = (lo + hi) / 2
        blade = LineString([(minx - 1, mid), (maxx + 1, mid)])
        parts = list(split(geom, blade).geoms)
        area_baixo = sum(p.area for p in parts if p.centroid.y <= mid)
        target = geom.area / 2
        if abs(area_baixo - target) < geom.area * 1e-9:
            break
        if area_baixo < target:
            lo = mid
        else:
            hi = mid
    y_cut = (lo + hi) / 2
    blade = LineString([(minx - 1, y_cut), (maxx + 1, y_cut)])
    parts = list(split(geom, blade).geoms)
    baixo = sorted([p for p in parts if p.centroid.y <= y_cut], key=lambda g: g.area, reverse=True)
    cima  = sorted([p for p in parts if p.centroid.y >  y_cut], key=lambda g: g.area, reverse=True)
    return baixo[0], cima[0], y_cut

def bisect_vertical(geom):
    """Divide geom em duas partes de área igual com linha vertical."""
    minx, miny, maxx, maxy = geom.bounds
    lo, hi = minx, maxx
    for _ in range(80):
        mid = (lo + hi) / 2
        blade = LineString([(mid, miny - 1), (mid, maxy + 1)])
        parts = list(split(geom, blade).geoms)
        area_esq = sum(p.area for p in parts if p.centroid.x <= mid)
        target = geom.area / 2
        if abs(area_esq - target) < geom.area * 1e-9:
            break
        if area_esq < target:
            lo = mid
        else:
            hi = mid
    x_cut = (lo + hi) / 2
    blade = LineString([(x_cut, miny - 1), (x_cut, maxy + 1)])
    parts = list(split(geom, blade).geoms)
    esq   = sorted([p for p in parts if p.centroid.x <= x_cut], key=lambda g: g.area, reverse=True)
    dir_  = sorted([p for p in parts if p.centroid.x >  x_cut], key=lambda g: g.area, reverse=True)
    return esq[0], dir_[0], x_cut

# ── 3. Duas bisseções em cascata ─────────────────────────────────────────────
minx, miny, maxx, maxy = poly.bounds
largura = maxx - minx
altura  = maxy - miny

print("\nBissecao 1 (divide polígono original ao meio)...")
if altura >= largura:
    A, B, corte1 = bisect_horizontal(poly)
    print(f"  Horizontal -> y = {corte1:.10f}")
    print(f"  Parte A: {A.area/total_area*100:.4f}%  |  Parte B: {B.area/total_area*100:.4f}%")
    print("\nBissecao 2 (divide cada metade verticalmente)...")
    Q1, Q2, cx1 = bisect_vertical(A)
    Q3, Q4, cx2 = bisect_vertical(B)
    print(f"  Parte A -> x = {cx1:.10f}  |  Parte B -> x = {cx2:.10f}")
else:
    A, B, corte1 = bisect_vertical(poly)
    print(f"  Vertical -> x = {corte1:.10f}")
    print(f"  Parte A: {A.area/total_area*100:.4f}%  |  Parte B: {B.area/total_area*100:.4f}%")
    print("\nBissecao 2 (divide cada metade horizontalmente)...")
    Q1, Q2, cy1 = bisect_horizontal(A)
    Q3, Q4, cy2 = bisect_horizontal(B)
    print(f"  Parte A -> y = {cy1:.10f}  |  Parte B -> y = {cy2:.10f}")

quadrantes = [Q1, Q2, Q3, Q4]

# ── 4. Validação ─────────────────────────────────────────────────────────────
print("\nValidacao das areas:")
for i, q in enumerate(quadrantes):
    pct = q.area / total_area * 100
    print(f"  Q{i+1}: {q.area:.12f}  ({pct:.4f}%)")

soma = sum(q.area for q in quadrantes)
print(f"  Soma total: {soma:.12f}  (esperado: {total_area:.12f})")
print(f"  Diferenca: {abs(soma - total_area):.2e}")

# ── 5. Salvar limites2.shp ───────────────────────────────────────────────────
rows = []
base_attrs = dict(gdf.iloc[0]) if len(gdf) > 0 else {}

for i, q in enumerate(quadrantes):
    row = {k: v for k, v in base_attrs.items() if k != 'geometry'}
    row['geometry'] = q
    row['parte_id'] = i + 1
    rows.append(row)

gdf_out = gpd.GeoDataFrame(rows, crs=gdf.crs)
gdf_out.to_file(DST, driver="ESRI Shapefile", encoding="utf-8")

print(f"\nSalvo em: {DST}")
print(f"Total de feicoes: {len(gdf_out)}")
print("Concluido com sucesso!")
