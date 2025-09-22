import json, time, pickle

#CARREGA DADOS PARA O ARQUIVO JSON
def fConsulta_salva(data):
    with open('data_dia.json', 'w') as fp:
        return json.dump(data, fp, indent=4 ,sort_keys=True)

def log_prod_erro(data):
    with open('log_prod_erro.json', 'w') as fp:
        return json.dump(data, fp, indent=4 ,sort_keys=True)

#TRAZ DADOS DO ARQUIVO JSON
def fConsulta_ler(arquivo):
    with open(arquivo +'.json', 'r') as fp:
        return json.load(fp)
    
def fConsulta_salva_pedido(data):
    with open('data_dia_pedido.json', 'w') as fp:
        return json.dump(data, fp, indent=4 ,sort_keys=True)

def fConsulta_salva_fields(data):
    with open('data_fields.json', 'w') as fp:
        return json.dump(data, fp, indent=4 ,sort_keys=True)
    
def fConsulta_salva_dy(arq,data):
    with open(arq+'.json', 'w') as fp:
        return json.dump(data, fp, indent=4 ,sort_keys=True)