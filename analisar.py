"""Analisa eventos locais de autenticação. Horários normalizados em UTC."""
import csv
from collections import defaultdict, deque
from datetime import datetime, timedelta
from pathlib import Path

JANELA = timedelta(minutes=5)
LIMITE = 4


def analisar(eventos):
    historico = defaultdict(deque)
    contas_alertadas = set()
    origens_alertadas = set()
    alertas = []
    for data, servico, origem, conta, resultado in sorted(eventos):
        chave = servico, origem
        fila = historico[chave]
        while fila and data - fila[0][0] > JANELA:
            fila.popleft()
        usuarios = [usuario for _, usuario in fila]
        contas_alertadas = {item for item in contas_alertadas
                            if item[:2] != chave or usuarios.count(item[2]) >= LIMITE}
        if len(set(usuarios)) < LIMITE:
            origens_alertadas.discard(chave)
        prefixo = f"{data:%H:%M:%S} | {servico} | {origem} | "
        if resultado == "sucesso":
            if usuarios.count(conta) >= LIMITE:
                alertas.append(prefixo + f"sucesso após falhas | {conta}")
            continue
        if resultado != "falha":
            raise ValueError(f"Resultado desconhecido: {resultado}")
        fila.append((data, conta))
        usuarios.append(conta)
        if usuarios.count(conta) >= LIMITE and (*chave, conta) not in contas_alertadas:
            alertas.append(prefixo + f"falhas repetidas | {conta}")
            contas_alertadas.add((*chave, conta))
        if len(set(usuarios)) >= LIMITE and chave not in origens_alertadas:
            alertas.append(prefixo + "falhas em várias contas | possível spraying")
            origens_alertadas.add(chave)
    return alertas


def relatorio(arquivo):
    with arquivo.open(encoding="utf-8", newline="") as entrada:
        eventos = [(datetime.fromisoformat(r["utc"]), r["servico"], r["origem"],
                    r["conta"], r["resultado"]) for r in csv.DictReader(entrada)]
    alertas = analisar(eventos)
    return "\n".join([f"{len(eventos)} eventos sintéticos | {len(alertas)} alertas", *alertas])


if __name__ == "__main__":
    print(relatorio(Path(__file__).with_name("eventos.csv")))
