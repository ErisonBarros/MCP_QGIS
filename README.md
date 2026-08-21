# Automação QGIS com Agente de IA via MCP

Este repositório contém os scripts, dados e o histórico das etapas realizadas para integrar e operar o QGIS diretamente através de um Agente de Inteligência Artificial usando o **Model Context Protocol (MCP)**.

## 📂 Estrutura do Repositório

- `/scripts`: Contém os scripts Python e PyQGIS gerados durante a interação para manipulação geoespacial e integração com a interface do QGIS.
- `/dados`: Contém os arquivos shapefile originais e os processados (cópias, divisões, reprojeções), além do Layout em PDF.

---

## 💬 Histórico de Interação (Prompts e Ações da IA)

A automação foi guiada diretamente por linguagem natural pelo usuário. Abaixo listamos os prompts (comandos) fornecidos pelo usuário e exatamente o que a IA fez em resposta para cumpri-los utilizando Python e MCP.

### Prompt 1
> *"Criar uma copia limites.shp com o nome Limites2.shp"*
* **Ação da IA:** Localizou o shapefile original, fez uma cópia exata no sistema de arquivos incluindo todos os arquivos auxiliares (`.dbf`, `.shx`, `.prj`) e carregou o novo `Limites2.shp` no QGIS utilizando a chamada MCP `add_vector_layer`.

### Prompt 2
> *"Dividir shapefile Limites2.shp em dois poligonos de áreas iguais.. Chamar este novo shapefile de limites3.shp."*
* **Ação da IA:** Escreveu o script `02_dividir_2_areas_iguais.py`. Utilizou `geopandas` e `shapely` para implementar um algoritmo iterativo (bisseção binária geométrica) que determinou a exata coordenada "X" de corte vertical que dividisse a área pela metade perfeita. 

### Prompts 3 e 4
> *"Dividir shapefile limites.shp em quatro poligonos de áreas iguais.. Chamar este novo shapefile de limites2.shp."*
* **Ação da IA:** Aprimorou o código anterior (agora no script `01_dividir_4_areas_iguais.py`) para aplicar a bisseção de forma recursiva (primeiro um corte em X, em seguida um corte em Y para cada sub-metade), garantindo 4 lotes de exatamente ~41 m² (25% cada).

### Prompt 5
> *"reprojetar para utm e relança na tela"*
* **Ação da IA:** O sistema original estava em Geográfico (EPSG:4326). A IA o converteu para UTM 25S (`EPSG:31985`) via `geopandas`, permitindo cálculos exatos de métricas em metros. Salvou como `limites2_utm.shp` e recarregou a visualização.

### Prompt 6
> *"Apargar todas as colunas do limites2 utm.shp e deixar apenas a coluna id"*
* **Ação da IA:** Modificou a tabela de atributos do DBF, fazendo um drop em 12 colunas antigas, mantendo apenas a chave primária que identificava os novos 4 lotes gerados (`parte_id`).

### Prompts 7, 8, 9 e 10
> *"Criar uma coluna área e outra perimetro de cada registro." / "Usar 2 casas decimais" / "Trucar com apenas 2 casas" / "Colocar apenas 2 registro depois da vigula."*
* **Ação da IA:** A IA calculou o perímetro (.length) e a área (.area) usando a projeção UTM (scripts `04_calcular_area_perimetro.py`). Ao enfrentar flutuações nativas do Shapefile (que arredondava números), a IA criou uma solução (script `03_precisao_2_decimais.py`) utilizando a biblioteca de baixo nível `fiona` para injetar o **schema estrutural `"float:10.2"`**, forçando o arquivo `DBF` a gravar fisicamente o limite exato de duas casas decimais no disco.

### Prompt 11
> *"Abrir o serviço de imagem da Google satelite pelo Plugin QuickMapServices."*
* **Ação da IA:** Para obter o melhor resultado no QGIS de forma nativa e programática, a IA gerou o script `05_google_satellite_xyz.py`, injetando diretamente o código `PyQGIS` (via `execute_code`) na API do software para construir e montar a camada raster a partir da URL oficial do Google (Tile XYZ).

### Prompts 12 e 13
> *"Criar um repositório explicando todos os paços realizados no Readm.md" e "Subir para o repositório https://github.com/ErisonBarros/MCP_QGIS.git"*
* **Ação da IA:** Criou as pastas lógicas (`scripts/` e `dados/`), organizou todo o histórico de códigos e mapas e orquestrou os comandos git locais para fazer o *push* (commit) inicial na branch principal.

### Prompts 14, 15 e 16
> *"1,2 e 3" e "Fazer outras operações"*
* **Ação da IA:** Quando o usuário solicitou novas features para o repo, a IA:
   1. Escreveu `06_gerar_centroides.py` para extrair as posições centrais de cada lote.
   2. Ofereceu múltipla escolha de análises espaciais avançadas (ex: Layouts, Buffers).
   3. Baseado na escolha do usuário, escreveu `07_exportar_mapa_pdf.py` para automatizar o QGIS Print Layout (título, legenda, escala, norte, renderização de satélite) exportando automaticamente o arquivo `mapa_layout_automatico.pdf`.

---

## 🛠️ Tecnologias Envolvidas
- **QGIS & PyQGIS**
- **Model Context Protocol (MCP)** via Plugin do QGIS (`nkarasiak/qgis-mcp`).
- **Python Data Stack:** `geopandas`, `shapely`, `fiona`.
- **Comunicação por Sockets TCP.**
