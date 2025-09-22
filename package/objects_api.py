class va_snk():
    def __init__(self,data):
        rpBody = data['responseBody']
        callId = rpBody['callID']
        jssesionId = rpBody['jsessionid']
        kId = rpBody['kID']

        self.responseBody = rpBody
        self.callID = callId
        self.jsessionid = jssesionId
        self.kID = kId

    def ver_chaves(self):

        print(self.callID)
        print(self.jsessionid)
        print(self.kID)

class var_itens(): 
    def __init__(self,codprod,qtd_neg,valr_vend):
        self.iten = {
                "NUNOTA": {},
                "NUMNOTA": {},
                "CODPROD": {
                    "$": ""+codprod+""
                },
                "QTDNEG": {
                    "$": ""+qtd_neg+""
                },
                "CODLOCALORIG": {
                    "$": "110000"
                },
                "CODVOL": {
                    "$": "UN"
                },
                "PERCDESC": {
                    "$": "0"
                },
                "VLRUNIT": {
                    "$": ""+valr_vend+""
                }
            }