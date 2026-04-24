import csv
import time
import pyautogui
import os
from pathlib import Path

# ==================== CONFIGURAÇÕES ====================
DIRETORIO = Path(r'\\192.168.70.250\hd\csv')
MONITORADOS_PATH = Path(r'\\192.168.70.250\hd\monitorados\monitorados.csv')
DELAY_INICIAL = 3
DELAY_ACAO = 0
print("="*80)
print("   AUTOMACAO DE DISTRIBUIÇÃO - INICIANDO")
print("="*80)

# ==================== CARREGA ITENS MONITORADOS ====================
monitorados = set()
try:
    with open(MONITORADOS_PATH, newline='', encoding='latin1') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            try:
                lj = int(row['Loja'].strip())
                item = int(row['Item'].strip())
                monitorados.add((item, lj))
            except:
                continue
    print(f"✅ Carregados {len(monitorados)} itens monitorados do arquivo monitorados.csv\n")
except Exception as e:
    print(f"⚠️  Não foi possível carregar monitorados.csv: {e}")
    print("   → A automação continuará sem verificação de monitorados.\n")
    monitorados = set()

# ==================== CARREGA ARQUIVO DE ALTERAÇÕES ====================
arquivos = sorted(DIRETORIO.glob("alteracoes_paletes_*.csv"), key=os.path.getctime, reverse=True)
if not arquivos:
    print("❌ Nenhum arquivo de alterações encontrado!")
    input("Pressione Enter para sair...")
    exit()

arquivo = arquivos[0]
print(f"Usando arquivo: {arquivo.name}\n")

print(f"Posicione o cursor no MENU INICIAL.")
print(f"Você tem {DELAY_INICIAL} segundos...")
time.sleep(DELAY_INICIAL)

with open(arquivo, newline='', encoding='latin1') as f:
    reader = csv.DictReader(f, delimiter=';')
    linhas = list(reader)

print(f"Total de {len(linhas)} linhas para processar.\n")

item_anterior = None
ident_anterior = None
data_anterior = None

for idx, linha in enumerate(linhas, 1):
    try:
        item = int(linha['Item'])
        lj = int(linha['Lj'])
        identificacao = linha['Identificacao'].strip().upper()
        data_original = linha['Data'].strip()
        qtd = int(linha['Quantidade_Nova'])

        # Corrige data para DDMMYY
        if '/' in data_original:
            dia, mes, ano = data_original.split('/')
            data_str = f"{dia}{mes}{ano[-2:]}"
        else:
            data_str = data_original[-6:]

        # Define atalho
        if identificacao in ['OFERTA', 'O']:
            atalho = 'o'
        elif identificacao in ['URGENCIA', 'U']:
            atalho = 'u'
        elif identificacao in ['EXTRA/DIARIO', 'E']:
            atalho = 'e'
        elif identificacao in ['PERIODO', 'P']:
            atalho = 'p'
        else:
            break

        print(f"\n[{idx}/{len(linhas)}] Item {item} | Lj {lj} | {identificacao} | Data {data_str} | Qtd {qtd}")

        # ==================== NOVA TRATATIVA DE TRANSIÇÃO (após linha anterior) ====================
        if idx == 1 or identificacao != ident_anterior:
            # Caso 4: Outro identificador (ou primeira linha) → processo completo de ESC + atalho + data
            if idx > 1 and item_anterior is not None:
                esc_count = 3 if ident_anterior in ['P', 'PERIODO'] else 2
                print(f"   → Outro identificador → Voltando ao menu inicial (ESC x{esc_count})")
                pyautogui.press('esc', presses=esc_count)
                time.sleep(0.5)

            print(f"   → Digitando atalho: {atalho.upper()}")
            pyautogui.write(atalho)
            time.sleep(DELAY_ACAO)

            if atalho == 'p':
                pyautogui.press('down')
                time.sleep(DELAY_ACAO)
                pyautogui.press('enter', presses=4)
            else:
                pyautogui.press('enter', presses=3)

            time.sleep(DELAY_ACAO)

            print(f"   → Digitando Data: {data_str}")
            pyautogui.write(data_str)
            time.sleep(DELAY_ACAO)

            print("   → ENTER x3")
            pyautogui.press('enter', presses=3)
            time.sleep(DELAY_ACAO)

        elif data_str != data_anterior:
            # Caso 2: Item igual + Data diferente (mesmo identificador) → 3 setas para cima + nova data
            print("   → Item igual, Data diferente → 3 setas para cima + nova Data")
            pyautogui.press('up', presses=3)
            time.sleep(0.4)

            print(f"   → Digitando nova Data: {data_str}")
            pyautogui.write(data_str)
            time.sleep(DELAY_ACAO)

            print("   → ENTER x3")
            pyautogui.press('enter', presses=3)
            time.sleep(DELAY_ACAO)

        elif item != item_anterior:
            # Caso 3: Mesmo identificador + mesma Data + Item diferente → 1 seta para cima + começa no Item
            print("   → Mesmo Identificador e Data, Item diferente → 1 seta para cima")
            pyautogui.press('up', presses=1)
            time.sleep(0.4)

        else:
            # Caso 1: Mesmo Item + mesma Data + mesmo Identificador → direto para etapa da Loja
            print("   → Mesmo Item, Data e Identificador → direto para etapa da Loja (sem navegação extra)")

        # ==================== DIGITA ITEM + LOJA (com otimização quando tudo é igual) ====================
        if not (idx > 1 and item == item_anterior and data_str == data_anterior and identificacao == ident_anterior):
            print(f"   → Digitando Item: {str(item).zfill(6)}")
            pyautogui.write(str(item).zfill(6))
            time.sleep(DELAY_ACAO)
        else:
            print("   → Item igual ao anterior → pulando digitação do Item (cursor já na Loja)")

        print(f"   → Digitando Loja: {str(lj).zfill(2)}")
        pyautogui.write(str(lj).zfill(2))
        time.sleep(DELAY_ACAO)

        # ==================== TRATATIVA CORRIGIDA PARA ITENS MONITORADOS ====================
        # Agora TODOS os itens (monitorados ou não) fazem A A B para chegar no campo de quantidade
        # + os monitorados fazem o passo extra F3 F3 ESC (exatamente como você pediu)
        if (item, lj) in monitorados:
            print("   → ITEM MONITORADO: F3 F3 ESC + A A B")
            pyautogui.press('a')
            pyautogui.press('a')
            pyautogui.press('b')
            pyautogui.press('f3', presses=2)
            pyautogui.press('esc')
            time.sleep(DELAY_ACAO)
        else:
            print("   → Digitando A A B")
            pyautogui.press('a')
            pyautogui.press('a')
            pyautogui.press('b')
            time.sleep(DELAY_ACAO)

        # ==================== DIGITA QUANTIDADE ====================
        print(f"   → Digitando Quantidade: {qtd}")
        pyautogui.write(str(qtd))
        time.sleep(DELAY_ACAO)

        print("   → Pressionando DOWN")
        pyautogui.press('down')
        time.sleep(DELAY_ACAO)

        print("   → Pressionando S x5")
        pyautogui.press('S', presses=5, interval=0.08)

        # Atualiza controles para próxima linha
        item_anterior = item
        ident_anterior = identificacao
        data_anterior = data_str

    except Exception as e:
        print(f"❌ Erro na linha {idx}: {e}")
        continue

print("\n✅ Automação concluída com sucesso!")

try:
    os.remove(arquivo)
    print("Arquivo de alterações excluído.")
except:
    print("Não foi possível excluir o arquivo.")

input("\nPressione Enter para fechar...")