import package.consulta_tabelas_prod
import package.work_js
import package.objects_api

from datetime import date,datetime
import requests
import json


def fazerPedidos(jessesionId,dia,prods):
  url = "http://exclusiva.duckdns.org:18011/mgecom/service.sbr?serviceName=CACSP.incluirNota&mgeSession="+str(jessesionId)+"&outputType=json"

  payload = json.dumps({
    "serviceName": "CACSP.incluirNota",
    "requestBody": {
      "nota": {
        "cabecalho": {
          "NUNOTA": {},
          "CODPARC": {
            "$": "1"
          },
          "DTNEG": {
            "$": dia
          },
          "CODTIPOPER": {
            "$": "3300"
          },
          "CODTIPVENDA": {
            "$": "81"
          },
          "CODVEND": {
            "$": "36"
          },
          "CODEMP": {
            "$": "555"
          },
          "TIPMOV": {
            "$": "V"
          },
          "CODCENCUS": {
            "$": "700000"
          },
          "PENDENTE": {
            "$": "N"
          }
        },
        "itens": {
          "INFORMARPRECO": "True",
          "item": prods
        }
      }
    }
  })
  headers = {
    'Content-Type': 'application/json'
  }
  response = requests.request("POST", url, headers=headers, data=payload)
  response_json = (response.content)
  response_json = response_json.decode('unicode_escape')
  response_json = json.loads(response_json)
  return response_json

def call_ped_sankhya(chave,itens,dados):
  data = datetime.strptime(dados['DataSaida'],  '%Y-%m-%d').date()
  data_new = data.strftime('%d/%m/%Y')
  #fazer o pedido com todas as variaveis ate aqui
  pd_bck = fazerPedidos(chave,data_new,itens) 

  return pd_bck
  
def fx_go_carry(dataset_json,keys_sk):
    #inicia uma variavel para capturar todos os erros que existem 
    dados_error = []
    pedido = []
    #inicio um loop percorrendo todos os pedidos que sao importados do bling
    for dados in dataset_json:
        #inicio variaveis para serem baldes de dados
        itens_pd = []
        itens_err = []
        #variavel que ira contar todas as info dos produtos dos pedidos
        itens = dados['Itens']   
        #inicio um vetor com todos os itens
        for iten in itens:
            #entro no subnivel do produto achando o codigo barra dele
            codbar = iten['Gtin']
            #tabela que desejo consultar no sankhya
            tabela = 'Produto'
            #campos da tabela que desejo consultar no sankhya
            dados2 = 'CODPROD'
            #chamada para comparar e retornar os dados que desejo em minha tabela
            codbarra = package.consulta_tabelas_prod.consulta_tabela(tabela,dados2,codbar,keys_sk.jsessionid['$'])
            #comparo se existe cadastro do produto do pedidos ou se a nota ja foi alterado
            if(codbarra['CODPROD'] != 'Sem Cadastro' and dados['STATUS'] != 2): 
                print(iten['Gtin'])
                #recebe o codigo interno se existir 
                iten['Gtin'] = codbarra['CODPROD']
                #altera o status para falar que tem codprod
                dados['STATUS'] = 1
                #cria iten de modelo para fazer o pedido
                buck = package.objects_api.var_itens(iten['Gtin'],iten['Qtd_vendida'],iten['vlr_Unitario'])
                #adiciona a lista de itens do pedido
                itens_pd.append(buck.iten)
            else:
                #se produto n tiver cadastro fazer o acumulo do iten no pedido
                dados['STATUS'] = 2
                #ACUMULAR OS ITENS ERRADOS
                itens_err.append(iten)

        #verifica se o pedido tem todos os itens cadastrados
        if (dados['STATUS'] == 1):
            #inicia o processo de criação de pedido           
            pedido.append(call_ped_sankhya(keys_sk.jsessionid['$'],itens_pd,dados))      
        #adiciona o pedido independete se o prod ou nao tiver com codigo errado
        elif(dados['STATUS'] == 2):
            #acumula os itens errados
            dados['Itens'] = itens_err
            dados_error.append(dados)
    
    package.work_js.log_prod_erro(dados_error)
    package.work_js.fConsulta_salva_pedido(pedido)