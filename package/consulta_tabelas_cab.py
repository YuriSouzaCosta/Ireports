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
                "$": "this.NUNOTA = "+codigo+""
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
    print(response.status_code)

    json_data = response.text
    
    return trata_dados(json_data)

def trata_dados(response):
    data_dados = json.loads(response)
    if(data_dados['responseBody']['entities']['entity']['f1']['$'] == '6'):
        return ({'status' : 'S', 'dtneg' : data_dados['responseBody']['entities']['entity']['f0']['$']})
    else:
        return ({'status' : 'N', 'dtneg' : data_dados['responseBody']['entities']['entity']['f0']['$']})


