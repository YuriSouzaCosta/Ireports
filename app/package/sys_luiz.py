import numpy  as np 
#nan, positive, emath

from IPython.display import display

import requests
from datetime import date, datetime
import json, time
import pandas as pd
import os

from pathlib import Path




import operator

import package.consulta_tabelas_prod as cs_tb
import package.consulta_tabelas_ite as cs_ite
import package.consulta_tabelas_cab as cs_cab
import package.consulta_dbe as cs_dbe
import package.work_js as wk_js


# CONECTA NA API
def connectApiBling(codigo):
    url = f"https://api.bling.com.br/Api/v3/produtos?{codigo}"
    payload = {}
    headers = {
        'Authorization': 'Bearer b508c339a9bb233298c5c439e637194dfc0984ee',
        'Cookie': 'PHPSESSID=trdtulpnoq0lihlm4c048g3p8q'
    }

    response = requests.request("GET", url, headers=headers, data=payload)
    
    if response.status_code == 429:
        print("API sobrecarregada, aguardando 20 segundos...")
        time.sleep(20)
        return connectApiBling(codigo)
    
    try:
        response_json = response.json()
        # Novo formato - extrai apenas os IDs dos produtos
        produtos = response_json.get("data", [])
        ids = [str(produto.get("id")) for produto in produtos if produto.get("id")]
        return ids if ids else ["ntem"]
    except Exception as e:
        print(f"Erro ao processar resposta: {e}")
        return ["ntem"]
    
def get_gtin_embalagem(id_produto):
    """Função para obter o gtinEmbalagem de um produto específico"""
    url = f"https://api.bling.com.br/Api/v3/produtos/{id_produto}"
    headers = {
        'Authorization': 'Bearer b508c339a9bb233298c5c439e637194dfc0984ee',
        'Cookie': 'PHPSESSID=trdtulpnoq0lihlm4c048g3p8q'
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 429:
            print("Rate limit atingido, aguardando 20 segundos...")
            time.sleep(20)
            return get_gtin_embalagem(id_produto)
            
        response.raise_for_status()
        produto = response.json().get("data", {})
        return produto.get("gtinEmbalagem", "ntem")
        
    except Exception as e:
        print(f"Erro ao buscar GTIN para ID {id_produto}: {str(e)}")
        return "ntem"



def get_planilha():
    caminho_main = os.path.abspath(__file__)
    base_dir = Path(caminho_main).parent.parent
    caminho_arquivo = base_dir / "prod_bling.xlsx"

    # Carrega a planilha mantendo todas as colunas originais
    workSheet = pd.read_excel(caminho_arquivo, dtype={"SKU BLING": str})
    display(workSheet)
    
    # Lista original mantendo todos os SKUs na ordem exata
    lista_original = workSheet["SKU BLING"].tolist()
    
    # Dicionário para cache de SKUs já processados
    cache_skus = {}
    
    # Lista para armazenar os GTINs na ordem correta
    lista_gtin = []
    
    # Processa cada SKU individualmente, mantendo a ordem original
    for i, sku in enumerate(lista_original, 1):
        sku_str = str(sku).strip()
        
        # Trata casos de SKU zero ou vazio
        if sku_str.lower() == "0" or not sku_str:
            lista_gtin.append("0")
            continue
            
        print(f"\nProcessando item {i}/{len(lista_original)} - SKU: {sku_str}")
        
        # Verifica se já processamos este SKU anteriormente
        if sku_str in cache_skus:
            print(f"SKU {sku_str} encontrado no cache")
            lista_gtin.append(cache_skus[sku_str])
            continue
            
        # Primeira requisição para obter o ID do produto
        print(f"Buscando ID para SKU {sku_str}")
        parametros = f"codigos[]%3D={sku_str}"
        ids = connectApiBling(parametros)
        time.sleep(1)
        
        if not ids or ids[0] == "ntem":
            print(f"ID não encontrado para SKU {sku_str}")
            cache_skus[sku_str] = "ntem"
            lista_gtin.append("ntem")
            continue
            
        id_produto = ids[0]
        print(f"ID encontrado: {id_produto}")
        
        # Segunda requisição para obter o GTIN
        print(f"Buscando GTIN para ID {id_produto}")
        gtin = get_gtin_embalagem(id_produto)
        time.sleep(1)
        
        print(f"GTIN encontrado: {gtin}")
        cache_skus[sku_str] = gtin
        lista_gtin.append(gtin)
    
    # Adiciona a nova coluna com os GTINs, mantendo todas as colunas originais
    workSheet["SKU REAL"] = lista_gtin
    display(workSheet)
    
    # Salva a planilha com todas as colunas originais + a nova
    caminho_saida = base_dir / "prod_bling_skuReal.xlsx"
    workSheet.to_excel(caminho_saida, index=False)
    
    print("Planilha salva com sucesso mantendo todos os dados originais!")
    return workSheet

def codigo_sankhya():
    lista_prod_sk = []
    lista_marca_sk = []
    workSheet = pd.read_excel("prod_bling_skuReal.xlsx")

    lista_cod_bar = []
    lista_cod = []
    lista_cod_bar = workSheet["SKU REAL"].to_list()
    for i in lista_cod_bar:
        print(i)
        if i == "ntem" or i == "":
            lista_cod.append(0)
        else:
            try:
                # Tenta converter para inteiro
                valor_inteiro = int(i)
                lista_cod.append(valor_inteiro)
            except ValueError:
                # Se não for possível converter para inteiro, verifica se é NaN
                if np.isnan(float(i)):
                    lista_cod.append(0)
                else:
                    # Se não for NaN e não puder ser convertido para inteiro, trata como necessário
                    print(f"Valor não é NaN nem pode ser convertido para inteiro: {i}")
                    lista_cod.append(0)

    for i in lista_cod:
        print(i)
        if i != 0:
            dados = cs_tb.consulta_tabela(i)
            lista_prod_sk.append(dados["CODIGO"])
            lista_marca_sk.append(dados["MARCA"])
        else:
            lista_prod_sk.append("SEM CODIGO")
            lista_marca_sk.append("SEM MARCA")

    workSheet["CODIGO SK"] = lista_prod_sk
    workSheet["MARCA"] = lista_marca_sk
    display(workSheet)
    workSheet.to_excel("prod_fullData.xlsx")


def consulta_db():
    lista_dados = []
    workSheet = pd.read_excel("prod_fullData.xlsx", dtype={"SKU REAL": str})
    lista_cod = []
    lista_cod = workSheet["SKU REAL"].to_list()
    precoIpi = []
    preco = []
    for i in lista_cod:
        print(i)
        if i != "0":
            data = cs_dbe.consulta_deb_ipi(i)
            precoIpi.append(data["valorIpi"])
            preco.append(data["valor_limpo"])
        else:
            precoIpi.append(0)
            preco.append(0)

    workSheet["CUSTO SEM IPI"] = preco
    workSheet["CUSTO COM IPI"] = precoIpi
    workSheet.to_excel("prod_full.xlsx")
    display(workSheet)

import pandas as pd
import requests
import json

def processar_produtos():
    # Lê o arquivo original (com SKU_BLING)
    workSheet = pd.read_excel("prod_bling_skuReal.xlsx", dtype={"SKU BLING": str})
    
    # Listas para armazenar os dados
    lista_sku_real = []  # CODIGO_BARRA da API
    lista_codprod = []    # CODPROD da API
    lista_marca = []      # MARCA da API
    lista_preco = []      # preco da API
    lista_custo_s_ipi = []  # CUSTO_S_IPI da API
    lista_custo_c_ipi = []  # CUSTO (com IPI) da API
    lista_percentual_ipi = []  # Calculado
    
    # Itera sobre cada SKU BLING
    for sku_bling in workSheet["SKU BLING"]:
        print(f"Processando SKU BLING: {sku_bling}")
        
        if pd.isna(sku_bling) or sku_bling in ["", "ntem"]:
            # Se SKU inválido, adiciona valores padrão
            lista_sku_real.append("SEM CODIGO")
            lista_codprod.append("SEM CODIGO")
            lista_marca.append("SEM MARCA")
            lista_preco.append(0)
            lista_custo_s_ipi.append(0)
            lista_custo_c_ipi.append(0)
            lista_percentual_ipi.append(0)
        else:
            try:
                # Faz a requisição para a API usando SKU_BLING
                url = f"http://exclusiva.intranet:3000/produtos_full/{sku_bling}"
                response = requests.get(url)
                
                if response.status_code == 200:
                    dados = response.json()
                    
                    # Extrai os dados do JSON
                    codprod = dados.get("CODPROD", "SEM CODIGO")
                    codigo_barra = dados.get("CODIGO_BARRA", "SEM CODIGO")  # SKU_REAL
                    marca = dados.get("MARCA", "SEM MARCA")
                    preco = float(dados.get("preco", 0))
                    custo_s_ipi = float(dados.get("CUSTO_S_IPI", 0))
                    custo_c_ipi = float(dados.get("CUSTO", 0))
                    
                    # Calcula o percentual do IPI
                    if custo_s_ipi > 0:
                        percentual_ipi = ((custo_c_ipi - custo_s_ipi) / custo_s_ipi) * 100
                    else:
                        percentual_ipi = 0
                    
                    # Adiciona aos arrays
                    lista_sku_real.append(codigo_barra)
                    lista_codprod.append(codprod)
                    lista_marca.append(marca)
                    lista_preco.append(preco)
                    lista_custo_s_ipi.append(custo_s_ipi)
                    lista_custo_c_ipi.append(custo_c_ipi)
                    lista_percentual_ipi.append(round(percentual_ipi, 2))
                else:
                    # Se a requisição falhar, adiciona valores padrão
                    lista_sku_real.append("SEM CODIGO")
                    lista_codprod.append("SEM CODIGO")
                    lista_marca.append("SEM MARCA")
                    lista_preco.append(0)
                    lista_custo_s_ipi.append(0)
                    lista_custo_c_ipi.append(0)
                    lista_percentual_ipi.append(0)
                    
            except Exception as e:
                print(f"Erro ao processar SKU BLING {sku_bling}: {str(e)}")
                lista_sku_real.append("ERRO")
                lista_codprod.append("ERRO")
                lista_marca.append("ERRO")
                lista_preco.append(0)
                lista_custo_s_ipi.append(0)
                lista_custo_c_ipi.append(0)
                lista_percentual_ipi.append(0)
    
    # Atualiza o DataFrame
    workSheet["SKU REAL"] = lista_sku_real  # CODIGO_BARRA da API
    workSheet["CODIGO SK"] = lista_codprod  # CODPROD da API
    workSheet["MARCA"] = lista_marca
    workSheet["PREÇO"] = lista_preco
    workSheet["CUSTO SEM IPI"] = lista_custo_s_ipi
    workSheet["CUSTO COM IPI"] = lista_custo_c_ipi
    workSheet["PERCENTUAL IPI"] = lista_percentual_ipi
    
    # Exibe e salva o resultado
    display(workSheet)
    workSheet.to_excel("prod_full_final.xlsx", index=False)
    print("Processamento concluído! Arquivo salvo como 'prod_full_final.xlsx'")

# def nota_sankhya(jsseionId):
#     lista_prod_sk = []
#     workSheet = pd.read_excel('prod_fullData.xlsx')
#     lista_cod = []
#     lista_cod = workSheet['CODIGO SK'].to_list()

#     tabela = "ItemNota"
#     campos = "NUNOTA,VLRIPI,VLRUNIT"

#     for i in lista_cod:
#         if(i != "Sem Cadastro"):
#             lista_prod_sk.append(cs_ite.consulta_tabela(jsseionId,i,tabela,campos))

#     tabela = "CabecalhoNota"
#     campos = "DTNEG,CODTIPOPER"
#     list_full = []

#     for j in lista_prod_sk:
#         data = j
#         doc = 0
#         lista_completa = []

#         if(type(data['NUNOTA']) == list):
#             for k in j['NUNOTA']:
#                 lista_dados_full = cs_cab.consulta_tabela(jsseionId,k,tabela,campos)
#                 lista_completa.append({"nunota" : k, "vlrunit" : data['VLRUNIT'][doc], "vlripi" : data['VLRIPI'][doc], "status" : lista_dados_full['status'], "dtneg" : lista_dados_full['dtneg']})
#                 doc += 1
#         else:
#             lista_dados_full = cs_cab.consulta_tabela(jsseionId,j['NUNOTA'],tabela,campos)
#             lista_completa.append({"nunota" : j['NUNOTA'], "vlrunit" : data['VLRUNIT'], "vlripi" : data['VLRIPI'], "status" : lista_dados_full['status'], "dtneg" : lista_dados_full['dtneg']})
#         list_full.append({"codigo" : data['codprod'], "notas" : lista_completa})
#         print ('*************************************')


#     wk_js.fConsulta_salva_fields(list_full)

# def organizar_dados():
#     arq = 'data_fields'
#     dados = wk_js.fConsulta_ler(arq)
#     dataset = []

#     for i in dados:
#         dado_n = []
#         if(len(i['notas']) > 1):
#             for j in i['notas']:
#                 if(j['status'] == "S"):
#                     dado_n.append(j)
#         elif(i['notas'][0]['status'] == "S"):
#             dado_n.append(i['notas'])
#         dataset.append({"codigo" : i['codigo'], 'notas' : dado_n})

#     obj_filter = []
#     posicao = 0
#     for i in dataset:
#         dia_max = []
#         dados = i['notas']
#         print(len(dados))
#         if(len(dados) > 1):
#             for x in dados:
#                 data = datetime.strptime(x['dtneg'],  '%d/%m/%Y').date()
#                 data = time_to_int(data)
#                 dia_max.append(data)
#                 posicao+= 1
#             dia_max = max(dia_max)
#             obj_filter.append({'codigo' : i['codigo'], 'dtneg' : dados[posicao]['dtneg'], 'vlrunit' : dados[posicao]['nunota'], 'vlripi' : dados[posicao]['vlripi'], 'vlr_c_ipi' : dados[posicao]['nunota']+ dados[posicao]['vlripi']})

#         else:
#             if(len(dados) == 1):
#                 try:
#                     print(dados[0][0]['dtneg'])
#                 except:
#                     print(dados[0]['dtneg'])


#         print("*******************************************")
