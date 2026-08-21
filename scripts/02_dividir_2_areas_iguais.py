"""
Divide Limites2.shp em dois polígonos de área igual -> limites3.shp
Estratégia: bisseção binária com linha horizontal para encontrar
a latitude y* que divide o polígono em duas áreas iguais.
"""

import geopandas as gpd
import shapely
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.ops import split, unary_union
import os

SRC = r"C:\Users\USUARIO\Downloads\Limites2.shp"
DST = r"C:\Users\USUARIO\Downloads\limites3.shp"

# ── 1. Leitura ──────────────────────────────────────────────────────────────
print("Lendo Limites2.shp ...")
gdf = gpd.read_file(SRC)
print(f"  CRS: {gdf.crs}  |  Feicoes: {len(gdf)}")

# Une todas as feições em um único polígono (caso haja mais de uma)
poly = unary_union(gdf.geometry)
total_area = poly.area
print(f"  Area total: {total_area:.10f} unidades²")

# ── 2. Bisseção binária ──────────────────────────────────────────────────────
minx, miny, maxx, maxy = poly.bounds
print(f"  Bounds: x=[{minx:.6f}, {maxx:.6f}]  y=[{miny:.6f}, {maxy:.6f}]")

# Direção: tenta horizontal (por y). Se o polígono for mais largo que alto,
# usa divisão vertical (por x) — escolhe a que minimiza a excentricidade.
largura = maxx - minx
altura  = maxy - miny

if altura >= largura:
    # Divide por linha HORIZONTAL (y*)
    print("  Estrategia: linha HORIZONTAL")
    lo, hi = miny, maxy

    def area_abaixo(y_cut):
        blade = LineString([(minx - 1, y_cut), (maxx + 1, y_cut)])
        parts = split(poly, blade)
        geoms = list(parts.geoms)
        # área da parte com menor y (abaixo da linha)
        baixo = [g for g in geoms if g.centroid.y <= y_cut]
        return sum(g.area for g in baixo)

    # Busca binária para encontrar y* onde area_abaixo ≈ total/2
    for _ in range(60):
        mid = (lo + hi) / 2
        a = area_abaixo(mid)
        if abs(a - total_area / 2) < total_area * 1e-9:
            break
        if a < total_area / 2:
            lo = mid
        else:
            hi = mid

    y_cut = (lo + hi) / 2
    blade = LineString([(minx - 1, y_cut), (maxx + 1, y_cut)])
    print(f"  Linha de corte: y = {y_cut:.10f}")

else:
    # Divide por linha VERTICAL (x*)
    print("  Estrategia: linha VERTICAL")
    lo, hi = minx, maxx

    def area_esquerda(x_cut):
        blade = LineString([(x_cut, miny - 1), (x_cut, maxy + 1)])
        parts = split(poly, blade)
        geoms = list(parts.geoms)
        esq = [g for g in geoms if g.centroid.x <= x_cut]
        return sum(g.area for g in esq)

    for _ in range(60):
        mid = (lo + hi) / 2
        a = area_esquerda(mid)
        if abs(a - total_area / 2) < total_area * 1e-9:
            break
        if a < total_area / 2:
            lo = mid
        else:
            hi = mid

    x_cut = (lo + hi) / 2
    blade = LineString([(x_cut, miny - 1), (x_cut, maxy + 1)])
    print(f"  Linha de corte: x = {x_cut:.10f}")

# ── 3. Divisão ───────────────────────────────────────────────────────────────
result = split(poly, blade)
parts  = list(result.geoms)
print(f"\nPartes geradas: {len(parts)}")

for i, p in enumerate(parts):
    pct = p.area / total_area * 100
    print(f"  Parte {i+1}: area={p.area:.10f}  ({pct:.4f}%)")

if len(parts) < 2:
    raise RuntimeError("A linha de corte nao dividiu o poligono. Verifique a geometria.")

# ── 4. Salvar limites3.shp ───────────────────────────────────────────────────
rows = []
for i, p in enumerate(parts):
    row = gdf.iloc[0].copy() if len(gdf) > 0 else {}
    row_dict = dict(row) if hasattr(row, 'items') else {}
    row_dict['geometry'] = p
    row_dict['parte_id'] = i + 1
    rows.append(row_dict)

gdf_out = gpd.GeoDataFrame(rows, crs=gdf.crs)
gdf_out.to_file(DST, driver="ESRI Shapefile", encoding="utf-8")
print(f"\nSalvo em: {DST}")
print("Concluido com sucesso!")
