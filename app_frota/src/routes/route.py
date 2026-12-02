import requests

api_url = "http://10.116.17.155:5006"

def logar_user(email,senha):
    url = f"{api_url}/login"

    dados = {
        "email": email,
        "senha": senha
    }

    result = requests.post(url=url,json=dados)

    return result.json(), result.status_code


def get_viaturas():
    url = f"{api_url}/get_viaturas"

    result = requests.get(url=url)

    return result.json()

def get_count_check(var_id):
    url = f"{api_url}/get_count_check/{var_id}"

    result = requests.get(url)

    return result.json()

def get_dados_check(var_id):
    url = f"{api_url}/get_dados_check/{var_id}"

    result = requests.get(url)

    return result.json(), result.status_code


def post_checklist(dados):
    url = f"{api_url}/post_checklist"

    result = requests.post(url,json=dados)

    print('result',result.status_code)

    return result.status_code



def pesquisar_viatura(prefixo):
    url = f"{api_url}/pesquisar_viatura"

    dados = {
        "prefixo": prefixo
    }

    result = requests.post(url, json=dados)

    return result.json(), result.status_code