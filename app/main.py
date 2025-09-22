
import package.install_dependencias  as inst_dep# Importa o script como módulo 
inst_dep.instalar_modulos_pendentes()  # Chama a função

# importando bibliotecas de dados que esta no diretorio modulos
import package.login_sk
import package.objects_api
import package.sys_luiz as sys_luiz




def systemCustoSite():
    # SYSTEM
    sys_luiz.get_planilha()
    sys_luiz.processar_produtos()
    sys_luiz.consulta_db()

# TELA
systemCustoSite()
