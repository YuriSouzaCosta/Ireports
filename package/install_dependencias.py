import os
import re
import sys
import subprocess
import importlib.metadata
import importlib.util

def instalar_modulos_pendentes():
    """Verifica e instala módulos ausentes baseando-se nos arquivos Python do diretório atual."""
    
    # Diretório onde o script está salvo
    pasta_scripts = os.path.dirname(os.path.abspath(__file__))

    # Coletar todos os arquivos .py no diretório
    arquivos_python = [os.path.join(pasta_scripts, f) for f in os.listdir(pasta_scripts) if f.endswith(".py")]

    # Identificar módulos importados nos arquivos .py
    imported_modules = set()
    for arquivo in arquivos_python:
        with open(arquivo, "r", encoding="utf-8") as f:
            linhas = f.readlines()
            imported_modules.update(re.findall(r"^\s*(?:import|from) (\w+)", "\n".join(linhas), re.MULTILINE))

    # Obter lista de pacotes instalados
    installed_packages = {pkg.metadata["Name"].lower() for pkg in importlib.metadata.distributions()}

    # Filtrar módulos ausentes
    missing_modules = {mod for mod in imported_modules if mod.lower() not in installed_packages and importlib.util.find_spec(mod) is None}

    # Instalar módulos ausentes
    if missing_modules:
        print(f"📦 Instalando módulos pendentes: {missing_modules}")
        subprocess.run([sys.executable, "-m", "pip", "install", *missing_modules], check=True)
        print("✅ Todos os módulos foram instalados com sucesso!")
    else:
        print("✅ Todos os módulos necessários já estão instalados.")

# Permite rodar como script ou ser chamado de outro arquivo
if __name__ == "__main__":
    instalar_modulos_pendentes()
