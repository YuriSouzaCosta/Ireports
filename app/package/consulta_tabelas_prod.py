import requests
import json


def consulta_tabela(codigo):
    url = f"http://exclusiva.intranet:8080/ApiSankhya/consultaProduto.php?ref={codigo}"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)

    json_data = response.text
    return trata_dados(json_data)


def trata_dados(response):
    dados = json.loads(response)
    print((dados))
    values = {
        "CODIGO": (dados[0]["CODPROD"]),
        "MARCA": (dados[0]["MARCA"]),
    }

    print(values)

    return values
