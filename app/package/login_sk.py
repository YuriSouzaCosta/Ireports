from operator import truediv
import requests
import json

def conexaoEstabelecida(data):
    conexaoSucess =   {
      "serviceName": "MobileLoginSP.login",
      "status": "1",
      "pendingPrinting": "false"
    }
    if(data == conexaoSucess):
      return True
    else:
      return False


def conectarApiSankhya():
  url = "http://exclusiva.duckdns.org:18011/"
  servico = "mge/service.sbr?serviceName=MobileLoginSP.login&outputType=json"
  url = url + servico  

  payload = json.dumps({
    "serviceName": "MobileLoginSP.login",
    "requestBody": {
      "NOMUSU": {
        "$": "API_SITE"
      },
      "INTERNO": {
        "$": "api5762831"
      },
      "KEEPCONNECTED": {
        "$": "S"
      }
    }
  })
  headers = {
    'Content-Type': 'application/json',
    'Cookie': 'JSESSIONID=wHeUMBprdbtQaFG2Dnc3Auo1-eT9hWxG09rQRtJS.master'
  }
  response = requests.request("GET", url, headers=headers, data=payload)
  if(response.status_code == 200):
    print('conexao bem sucedida')
    return json.loads(response.content)
  else:
    return print('conexao mal sucedida')