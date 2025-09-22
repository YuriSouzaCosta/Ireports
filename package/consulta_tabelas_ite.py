import requests
import json

def consulta_tabela(jsseionId,codigo,tabela,campos):
    url = "http://exclusiva.duckdns.org:18011/mge/service.sbr?serviceName=CRUDServiceProvider.loadRecords&outputType=json"

    payload = json.dumps({
    "serviceName": "CRUDServiceProvider.loadRecords",
    "requestBody": {
            "dataSet": {
            "rootEntity": ""+tabela+"",
            "includePresentationFields": "S",
            "criteria": {
                "expression": {
                "$": "this.CODPROD = "+str(codigo)+""
                }
            },
            "entity": {
                "fieldset": {
                "list": ""+campos+""
                }
            }
        }
    }
    })
    headers = {
    'Content-Type': 'application/json',
    'Cookie': 'JSESSIONID='+jsseionId+'.master'
    }

    response = requests.request("GET", url, headers=headers, data=payload)

    json_data = response.text

    return trata_dados(json_data,codigo)

def trata_dados(response,codigo):
    dados = json.loads(response)
    fields_bk = []

    fields_bk = (dados['responseBody']['entities']['metadata']['fields']['field'])
    data = (dados['responseBody']['entities']['entity'])

    if(type(data) == list):
        nunota = []
        vlripi = []
        vlrtot = []
        
        for i in data : 
            nunota.append(i['f0']['$'])
            vlripi.append(i['f1']['$'])
            vlrtot.append(i['f2']['$'])
        
        dict_dados = ({'codprod' : codigo, fields_bk[0]['name'] : nunota, fields_bk[1]['name'] : vlripi, fields_bk[2]['name'] : vlrtot})

        return dict_dados
    else:
        return ({'codprod' : codigo, fields_bk[0]['name'] : data['f0']['$'], fields_bk[1]['name'] : data['f1']['$'], fields_bk[2]['name'] : data['f2']['$']})
    

