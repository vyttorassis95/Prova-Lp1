import ast
import csv
import os

ARQUIVO_DOACOES = "doacoes.txt"
ARQUIVO_EXPORTACAO = "doacoex.txt"
GRUPOS_SANGUINEOS = ["A", "B", "AB", "O"]


def carregar_doacoes():
    if not os.path.exists(ARQUIVO_DOACOES):
        return []
    try:
        with open(ARQUIVO_DOACOES, encoding="utf-8") as arquivo:
            conteudo = arquivo.read()
        if not conteudo.strip():
            return []
        if conteudo.lstrip().startswith("["):
            dados = ast.literal_eval(conteudo)
            return [{"numero": str(d["numero"]), "idade": d.get("idade", ""), "grupo": d["grupo"]}
                    for d in dados if isinstance(d, dict) and d.get("numero") is not None
                    and d.get("grupo") in GRUPOS_SANGUINEOS] if isinstance(dados, list) else []
        return [{"numero": r["numero"].strip(), "idade": (r.get("idade") or "").strip(),
                 "grupo": r["grupo"].strip()}
                for r in csv.DictReader(conteudo.splitlines(), delimiter=";")
                if (r.get("numero") or "").strip().isdigit()
                and (r.get("grupo") or "").strip() in GRUPOS_SANGUINEOS]
    except (OSError, SyntaxError, ValueError, TypeError, KeyError) as erro:
        print("Não foi possível carregar as doações: {}".format(erro))
        return []


def salvar_doacoes(doacoes):
    try:
        with open(ARQUIVO_DOACOES, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(["numero", "idade", "grupo"])
            escritor.writerows([[d.get(c, "") for c in ("numero", "idade", "grupo")]
                                for d in doacoes])

        with open(ARQUIVO_EXPORTACAO, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(["grupo", "quantidade"])
            for grupo in GRUPOS_SANGUINEOS:
                quantidade = sum(d.get("grupo") == grupo for d in doacoes)
                escritor.writerow([grupo, quantidade])
        return True
    except (OSError, TypeError) as erro:
        print("Não foi possível salvar as doações: {}".format(erro))
        return False


def ler_opcao(mensagem):
    try:
        return input(mensagem).strip()
    except (KeyboardInterrupt, EOFError):
        print("\nOperação interrompida.")
        return None


def cadastrar_doacao(doacoes):
    print("\n===== CADASTRO DE DOAÇÃO =====")
    while True:
        numero = ler_opcao("Número do doador: ")
        if numero is None:
            print("Cadastro cancelado.")
            return
        if numero.isdigit() and not any(d.get("numero") == numero for d in doacoes):
            break
        print("Número inválido ou já cadastrado.")
    while True:
        idade = ler_opcao("Idade do doador: ")
        if idade is None:
            print("Cadastro cancelado.")
            return
        if idade.isdigit() and 16 <= int(idade) <= 69:
            break
        print("Idade inválida. O doador deve ter entre 16 e 69 anos.")
    print("\n===== ESCOLHA O GRUPO SANGUÍNEO =====")
    for i, grupo in enumerate(GRUPOS_SANGUINEOS, 1):
        print("{} - {}".format(i, grupo))
    print("0 - Cancelar cadastro")
    while True:
        opcao = ler_opcao("Escolha uma opção: ")
        if opcao is None or opcao == "0":
            print("Cadastro cancelado.")
            return
        if opcao.isdigit() and 1 <= int(opcao) <= len(GRUPOS_SANGUINEOS):
            grupo = GRUPOS_SANGUINEOS[int(opcao) - 1]
            break
        print("Opção inválida. Escolha de 1 a 4 ou 0 para cancelar.")
    doacoes.append({"numero": numero, "idade": int(idade), "grupo": grupo})
    if salvar_doacoes(doacoes):
        print("Doação do doador {} cadastrada e salva (grupo {}).".format(numero, grupo))


def listar_doacoes(doacoes):
    print("\n===== DOAÇÕES CADASTRADAS =====")
    if not doacoes:
        print("Ainda não há doações cadastradas.")
        return
    for i, d in enumerate(doacoes, 1):
        idade = "{} anos".format(d["idade"]) if d.get("idade") not in (None, "") else "Idade não informada"
        print("{}. Doador {} | Idade: {} | Grupo {}".format(i, d.get("numero", "?"), idade, d.get("grupo", "?")))


def consultar_estatistica(doacoes):
    print("\n===== ESTATÍSTICAS =====")
    print("Total de doações cadastradas: {}".format(len(doacoes)))
    for grupo in GRUPOS_SANGUINEOS:
        print("{}: {} doação(ões)".format(grupo, sum(d.get("grupo") == grupo for d in doacoes)))
    validos = []
    for d in doacoes:
        try:
            validos.append((int(d.get("idade")), d))
        except (TypeError, ValueError):
            pass
    for rotulo, doador in (("mais novo", min(validos, key=lambda x: x[0]) if validos else None),
                           ("mais velho", max(validos, key=lambda x: x[0]) if validos else None)):
        if doador:
            idade, d = doador
            print("Doador {}: {} anos | Número {} | Grupo {}".format(
                rotulo, idade, d.get("numero", "?"), d.get("grupo", "?")))
    if not validos:
        print("Não há idades válidas cadastradas para identificar os doadores mais novo e mais velho.")


def menu_principal():
    doacoes = carregar_doacoes()
    opcoes = {"1": cadastrar_doacao, "2": listar_doacoes, "3": consultar_estatistica}
    while True:
        print("\n===== SISTEMA DE DOAÇÕES DO HEMOCENTRO =====")
        print("1 - Cadastrar doação\n2 - Listar doações\n3 - Consultar estatísticas\n4 - Sair")
        opcao = ler_opcao("Escolha uma opção: ")
        if opcao is None or opcao == "4":
            if salvar_doacoes(doacoes):
                print("\nTodos os registros foram salvos em '{}'. Até logo!".format(ARQUIVO_DOACOES))
            else:
                print("\nNão foi possível confirmar o salvamento dos registros. Até logo!")
            break
        if opcao in opcoes:
            opcoes[opcao](doacoes)
        else:
            print("Erro: opção inválida. Digite um número de 1 a 4.")


if __name__ == "__main__":
    menu_principal()
