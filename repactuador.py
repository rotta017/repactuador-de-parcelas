from datetime import datetime
from math import pow
import csv

def converter_taxa_aa_para_am(taxa_aa):
    return pow(1 + taxa_aa, 1 / 12) - 1

def converter_taxa_am_para_aa(taxa_am):
    return pow(1 + taxa_am, 12) - 1

def calcular_novo_valor(valor_original, dias, taxa_am):
    fator = pow(1 + taxa_am, dias / 30)
    return round(valor_original * fator, 2)

def repactuar_parcelas(parcelas_txt, novo_dia, taxa_am):
    resultado = []

    for linha in parcelas_txt:
        try:
            partes = linha.split('|')
            numero = int(partes[0].strip())
            data = datetime.strptime(partes[1].strip(), "%d/%m/%Y")
            valor_str = partes[2].strip().replace("R$", "").replace(".", "").replace(",", ".")
            valor = float(valor_str)

            novo_dia_temp = novo_dia
            while True:
                try:
                    nova_data = data.replace(day=novo_dia_temp)
                    break
                except ValueError:
                    novo_dia_temp -= 1

            dias_diferenca = (nova_data - data).days
            novo_valor = calcular_novo_valor(valor, dias_diferenca, taxa_am)

            resultado.append({
                'Parcela': numero,
                'Vencimento Original': data.strftime("%d/%m/%Y"),
                'Novo Vencimento': nova_data.strftime("%d/%m/%Y"),
                'Valor Original': valor,
                'Novo Valor': novo_valor
            })
        except Exception as e:
            print(f"Erro na linha '{linha.strip()}': {e}")
            continue

    return resultado

def salvar_em_csv(dados, nome_arquivo="parcelas_recalculadas.csv"):
    with open(nome_arquivo, mode='w', newline='', encoding='utf-8') as arquivo:
        escritor = csv.writer(arquivo, delimiter=';')
        escritor.writerow(["Parcela", "Novo Vencimento", "Novo Valor (R$)"])
        for item in dados:
            escritor.writerow([
                item['Parcela'],
                item['Novo Vencimento'],
                f"{item['Novo Valor']:.2f}".replace('.', ',')
            ])
    print(f"\nArquivo CSV salvo como: {nome_arquivo}")

parcelas_txt = """
3 | 13/02/2025 | R$ 2.989,59
4 | 13/03/2025 | R$ 2.989,59
5 | 13/04/2025 | R$ 2.989,59
6 | 13/05/2025 | R$ 2.989,59
7 | 13/06/2025 | R$ 2.989,59
"""

novo_dia = 20
taxa = 0.0191
tipo_taxa = 'am'

if tipo_taxa == "am":
    taxa_am = taxa
    taxa_aa = converter_taxa_am_para_aa(taxa_am)
elif tipo_taxa == "aa":
    taxa_aa = taxa
    taxa_am = converter_taxa_aa_para_am(taxa_aa)
else:
    raise ValueError("Tipo de taxa inválido. Use 'am' ou 'aa'.")

linhas = [linha for linha in parcelas_txt.strip().split('\n') if linha.strip()]
resultado = repactuar_parcelas(linhas, novo_dia, taxa_am)

print(f"\nTaxa utilizada: {taxa_am*100:.2f}% a.m. | {taxa_aa*100:.2f}% a.a.\n")
print("RESULTADO DA REPACTUAÇÃO:\n")

for r in resultado:
    print(f"Parcela {r['Parcela']:02d}: {r['Vencimento Original']} → {r['Novo Vencimento']} | "
          f"R$ {r['Valor Original']:.2f} → R$ {r['Novo Valor']:.2f}")

print("\nPARCELAS AJUSTADAS:\n")
for r in resultado:
    print(f"{r['Parcela']} | {r['Novo Vencimento']} | R$ {r['Novo Valor']:,.2f}".replace(".", "#").replace(",", ".").replace("#", ","))

salvar_em_csv(resultado)