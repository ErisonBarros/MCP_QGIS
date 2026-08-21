# Automação QGIS com Agente de IA via MCP

Este repositório contém os scripts, dados e o histórico das etapas realizadas para integrar e operar o QGIS diretamente através de um Agente de Inteligência Artificial usando o **Model Context Protocol (MCP)**.

## 📂 Estrutura do Repositório

- `/scripts`: Contém os scripts Python e PyQGIS gerados durante a interação para manipulação geoespacial e integração com a interface do QGIS.
- `/dados`: Contém os arquivos shapefile originais e os processados (cópias, divisões, reprojeções).

## 🚀 Etapas Realizadas

Abaixo está o detalhamento de todas as operações realizadas em sequência pelo Agente na base de dados geográficos e no QGIS.

### 1. Estabelecimento da Conexão e Descoberta do Protocolo
- O servidor `qgis-mcp-server` foi iniciado utilizando a porta `9876`.
- Foi verificado que o QGIS estava com a porta TCP aberta.
- O protocolo de comunicação foi descoberto por tentativa e erro até verificar que o servidor aceitava payloads JSON com um "length prefix" em formato Big Endian (prefixando o tamanho da mensagem na comunicação de sockets).
- Um teste de ping bem-sucedido validou a conexão: `{"status": "success", "result": {"pong": true}}`.

### 2. Duplicação do Arquivo Shapefile
- Busca no disco pelo arquivo `limites.shp`.
- O arquivo original (`C:\Users\USUARIO\Downloads\limites.shp`) foi duplicado para `Limites2.shp`, incluindo todos os arquivos auxiliares (`.dbf`, `.shx`, `.prj`, `.cpg`).
- A nova camada foi carregada no QGIS dinamicamente usando a requisição `{"type": "add_vector_layer", ...}` do MCP.

### 3. Divisão do Polígono (Bisseção Geográfica)
- Foi instalada a biblioteca `geopandas`, `shapely` e `fiona`.
- O polígono foi analisado e, utilizando um algoritmo de busca binária, o agente determinou uma linha de corte para gerar 2 áreas idênticas (script `02_dividir_2_areas_iguais.py`).
- Posteriormente, o script foi generalizado para duas divisões sucessivas (uma vertical, outra horizontal) no arquivo `limites.shp`, dividindo a área original em 4 polígonos exatamente com a mesma proporção (25% cada) no arquivo `limites2.shp` (script `01_dividir_4_areas_iguais.py`).

### 4. Reprojeção de Coordenadas (UTM)
- O CRS original estava em EPSG:4326 (graus decimais).
- Os limites foram convertidos para SIRGAS 2000 UTM Zona 25S (`EPSG:31985`) para permitir cálculos métricos corretos.
- O resultado gerou o arquivo `limites2_utm.shp`, adicionado automaticamente no QGIS.

### 5. Edição de Tabela de Atributos e Cálculo Geométrico
- Foram removidas 12 colunas desnecessárias do DBF original, mantendo apenas um ID único (`parte_id`).
- Foram calculadas as colunas `area_m2` e `perim_m` (área e perímetro em metros/metros quadrados) usando Geopandas.
- As camadas antigas do QGIS foram descarregadas e o mapa recarregado automaticamente focando a exibição via `zoom_to_layer` no novo shapefile.

### 6. Correção de Precisão de Casas Decimais (DBF Schema)
- Na etapa de arredondamento e truncagem (para 2 casas decimais), foi notado que formatar o Float em memória e salvar em `.shp` gerava casas flutuantes internas.
- Solução: Utilização da biblioteca `fiona` com schema explícito `"float:10.2"` para forçar a truncagem estrutural no arquivo DBF do shapefile (`03_precisao_2_decimais.py`).

### 7. Carregamento de Imagem de Satélite Base (Google)
- O Agente utilizou o plugin do QGIS (MCP Server) para rodar o comando `execute_code`.
- Este comando submeteu um script nativo de `PyQGIS` que adidionou uma camada Raster de servidor de blocos ("XYZ Tiles") apontando para o Google Maps Satellite (`https://mt1.google.com/vt/...`).
- O código fez com que a imagem de fundo aparecesse abaixo das camadas vetoriais.

### 8. Extração de Centróides
- Escrito e executado um novo script (`06_gerar_centroides.py`) capaz de iterar pela geometria dividida (`limites2_utm.shp`).
- Cálculo do centróide (ponto médio) de cada uma das 4 áreas recém geradas usando as primitivas do `geopandas`.
- Exportação para um shapefile de pontos separado (`centroides_utm.shp`) e carregamento como nova camada de destaque no QGIS.

## 🛠️ Tecnologias Envolvidas
- **QGIS & PyQGIS**
- **Model Context Protocol (MCP)** via Plugin do QGIS (`nkarasiak/qgis-mcp`).
- **Python Data Stack:** `geopandas`, `shapely`, `fiona`.
- **Comunicação por Sockets TCP.**
