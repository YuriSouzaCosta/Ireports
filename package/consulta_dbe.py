import requests
import json


def consulta_deb_ipi(codprod):
    url = f"http://exclusiva.intranet:8080/ApiSankhya/consultaProduto.php?ref={codprod}"
    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)
    response = requests.request("GET", url)
    response = json.loads(response.text)
    dataset = {}
    try:
        dataset = {
            "valorIpi": response[0]["CUSTO_IPI"],
            "valor_limpo": response[0]["CUSTO_S_IPI"],
        }
    except:
        dataset = {
            "valorIpi": 0,
            "valor_limpo": 0,
        }

    return dataset
