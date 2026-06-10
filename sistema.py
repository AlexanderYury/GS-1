
# ==========================================
# SISTEMA INTELIGENTE DA COLÔNIA AURORA
# ==========================================
#
# CONTEXTO HISTÓRICO — EVOLUÇÃO DA COMPUTAÇÃO
# -----------------------------------------------
# O pensamento computacional começou com Ada Lovelace (1843), que escreveu
# o primeiro algoritmo para a Máquina Analítica de Babbage.
# Alan Turing (1936) formalizou o conceito de algoritmo e computação universal.
# Os primeiros computadores (ENIAC, 1945) ocupavam salas inteiras e usavam
# válvulas termiônicas. Com o transistor (1947) e o circuito integrado (1958),
# os sistemas foram miniaturizados. Hoje, sistemas embarcados como este
# gerenciam colônias espaciais em tempo real — evolução de décadas de inovação.
#
# ÉTICA E SUSTENTABILIDADE
# -----------------------------------------------
# Este sistema foi projetado com os seguintes princípios éticos:
#   1. Prioridade à vida: suporte à vida e comunicação nunca são desligados.
#   2. Transparência: todas as decisões automáticas são registradas e explicadas.
#   3. Sustentabilidade: o sistema monitora e minimiza o desperdício energético,
#      favorece fontes renováveis (solar e eólica) e recomenda racionamento
#      de recursos não renováveis (combustível, medicamentos).
#   4. Responsabilidade: alertas são gerados antes de situações irreversíveis,
#      garantindo tempo hábil para intervenção humana.
#
# EXPRESSÃO BOOLEANA PRINCIPAL DO DIAGNÓSTICO
# -----------------------------------------------
# A decisão de acionar emergência segue a lógica:
#
#   emergencia = energia_baixa AND (tempestade OR consumo_alto)
#
# Ou seja: a emergência só é declarada se a energia estiver baixa E
# houver pelo menos um agravante (tempestade ativa OU consumo alto).
# Apenas energia baixa sem agravante gera alerta, não emergência.
# ==========================================

from collections import deque

# ==========================================
# HIERARQUIA DA MISSÃO
# ==========================================
#
# Representa a estrutura hierárquica dos sistemas da colônia.
# Cada subsistema lista seus componentes e o recurso que monitora.
# Isso facilita entender quais dados pertencem a qual sistema.

hierarquia_missao = {
    "energia": {
        "descricao": "Geração e distribuição de energia",
        "subsistemas": {
            "solar":   {"tipo": "renovavel",     "geracao": 50},
            "eolica":  {"tipo": "renovavel",     "geracao": 30},
            "nuclear": {"tipo": "nao_renovavel",  "geracao": 80},
            "baterias":{"tipo": "armazenamento",  "carga": 20},
            "reserva": {"tipo": "armazenamento",  "carga": 40},
        }
    },
    "habitat": {
        "descricao": "Condições de vida e sobrevivência",
        "subsistemas": {
            "oxigenio":     {"nivel": 3000, "unidade": "unidades", "limiar_critico": 1000},
            "temperatura":  {"valor": -40,  "unidade": "°C",        "limiar_critico": -45},
            "comunicacao":  {"sinal": 87,   "unidade": "%",         "limiar_critico": 60},
            "pressao":      {"valor": 101.3,"unidade": "kPa",       "limiar_critico": 95},
        }
    },
    "suporte_vida": {
        "descricao": "Sistemas essenciais de suporte à tripulação",
        "subsistemas": {
            "agua":        {"nivel": 5000, "unidade": "L",   "limiar_critico": 2000},
            "comida":      {"nivel": 2500, "unidade": "kg",  "limiar_critico": 500},
            "medicamentos":{"nivel": 450,  "unidade": "un.", "limiar_critico": 100},
        }
    },
    "infraestrutura": {
        "descricao": "Módulos físicos e operacionais",
        "subsistemas": {
            "laboratorio":   {"status": True,  "pesquisas_ativas": 12},
            "agricultura":   {"status": True,  "producao_pct": 70},
            "transporte":    {"status": True,  "veiculos_ativos": 4},
            "armazenamento": {"status": False, "motivo": "sensor de pressão offline"},
        }
    }
}

def exibir_hierarquia():
    print("\n=== HIERARQUIA DA MISSÃO ===\n")
    for sistema, dados in hierarquia_missao.items():
        print(f"  [{sistema.upper()}] — {dados['descricao']}")
        for sub, info in dados["subsistemas"].items():
            detalhes = " | ".join(f"{k}: {v}" for k, v in info.items())
            print(f"    ├─ {sub:<15} {detalhes}")
        print()

# ==========================================
# PACOTE DE TELEMETRIA
# ==========================================

# ------------------------------------------------------------------
# 1. STATUS BINÁRIOS — 6 módulos críticos
#    True = operacional | False = falha/inativo
# ------------------------------------------------------------------
modulos = {
    "suporte_vida":  True,
    "energia":       True,
    "comunicacao":   True,
    "habitat":       True,
    "laboratorio":   True,
    "armazenamento": False,  # ← FALHA ATIVA: módulo offline
}

# ------------------------------------------------------------------
# 2. LEITURAS ENERGÉTICAS — 6 horários (geração, consumo, reserva)
#
#  ⚠ INCONSISTÊNCIA PROPOSITAL:
#    No horário 04:00, a geração é 210u. A capacidade máxima é 160u
#    (solar=50 + eólica=30 + nuclear=80). Valor impossível fisicamente
#    — indica sensor de telemetria corrompido.
# ------------------------------------------------------------------
leituras_energia = [
    {"horario": "00:00", "geracao": 155, "consumo": 172, "reserva": 65},
    {"horario": "04:00", "geracao": 210, "consumo": 168, "reserva": 72},  # ⚠ INCONSISTÊNCIA
    {"horario": "08:00", "geracao": 160, "consumo": 180, "reserva": 60},
    {"horario": "12:00", "geracao": 158, "consumo": 175, "reserva": 55},
    {"horario": "16:00", "geracao": 162, "consumo": 178, "reserva": 50},
    {"horario": "20:00", "geracao": 156, "consumo": 182, "reserva": 45},
]

GERACAO_MAXIMA = 160  # limite físico dos geradores instalados

# ------------------------------------------------------------------
# 3. VARIÁVEIS AMBIENTAIS
# ------------------------------------------------------------------
ambiente = {
    "temperatura_externa": -40,
    "temperatura_interna": 21,
    "nivel_radiacao":      3.2,
    "qualidade_sinal":     87,
    "velocidade_vento":    12,
    "umidade_interna":     45,
    "pressao_atmosferica": 101.3,
}

# ------------------------------------------------------------------
# 4. LOG DE EVENTOS — 10 registros
# ------------------------------------------------------------------
log_eventos_inicial = [
    {"id": 1,  "tipo": "INICIALIZAÇÃO",      "mensagem": "Sistema Aurora inicializado. Todos os módulos em verificação."},
    {"id": 2,  "tipo": "FALHA",              "mensagem": "Módulo de armazenamento offline. Sensor de pressão não responde."},
    {"id": 3,  "tipo": "ALERTA",             "mensagem": "Consumo energético acima da geração. Déficit detectado às 00:00."},
    {"id": 4,  "tipo": "SENSOR_CORROMPIDO",  "mensagem": "Leitura de geração anômala às 04:00: 210u (máx. permitido: 160u)."},
    {"id": 5,  "tipo": "REINICIALIZAÇÃO",    "mensagem": "Subsistema de comunicação reiniciado após queda de sinal temporária."},
    {"id": 6,  "tipo": "MUDANÇA_PRIORIDADE", "mensagem": "Suporte à vida elevado para prioridade máxima. Laboratório reduzido."},
    {"id": 7,  "tipo": "MODO_ECONOMIA",      "mensagem": "Modo economia ativado às 20:00 — reserva abaixo de 50 unidades."},
    {"id": 8,  "tipo": "ALERTA",             "mensagem": "Reserva energética em declínio contínuo. Tendência crítica em 12h."},
    {"id": 9,  "tipo": "FALHA_SENSOR",       "mensagem": "Sensor de radiação externa sem leitura por 2 ciclos consecutivos."},
    {"id": 10, "tipo": "ALERTA",             "mensagem": "Temperatura interna subiu 3°C acima do nominal. Verificar HVAC."},
]

# ------------------------------------------------------------------
# DADOS ENERGÉTICOS (estado atual)
# ------------------------------------------------------------------
energia = {
    "solar":           50,
    "eolica":          30,
    "nuclear":         80,
    "baterias":        20,
    "reserva_energia": 40,
}

clima = {
    "temperatura":    ambiente["temperatura_externa"],
    "vento":          ambiente["velocidade_vento"],
    "umidade":        ambiente["umidade_interna"],
    "tempestade":     False,
    "radiacao_solar": 70,
}

consumo = {
    "habitacao":    35,
    "laboratorio":  40,
    "agricultura":  25,
    "comunicacao":  10,
    "suporte_vida": 50,
    "transporte":   20,
}

reservas = {
    "agua":         5000,
    "oxigenio":     3000,
    "comida":       2500,
    "combustivel":  1200,
    "medicamentos":  450,
}

setores = {
    "habitacao":    {"status": "ativo",      "ocupacao": 85},
    "laboratorio":  {"status": "ativo",      "pesquisas": 12},
    "agricultura":  {"status": "ativo",      "producao": 70},
    "comunicacao":  {"status": "ativo",      "sinal": 95},
    "suporte_vida": {"status": "essencial",  "eficiencia": 100},
    "transporte":   {"status": "manutencao", "veiculos_ativos": 4},
}

# ==========================================
# ESTRUTURAS DE DADOS
# ==========================================

# FILA — eventos em ordem de chegada (FIFO)
# Por que fila? Porque queremos processar o primeiro evento registrado
# antes dos seguintes — como uma fila de atendimento.
fila_eventos = deque()

def registrar_evento(mensagem):
    fila_eventos.append(mensagem)

def processar_eventos():
    print("\n=== FILA DE EVENTOS — FIFO (ordem de chegada) ===\n")
    while fila_eventos:
        print(" >>", fila_eventos.popleft())

# PILHA — alertas ordenados por severidade (CRÍTICO > ALERTA > outros)
# Por que pilha com ordenação? O mais recente e mais grave deve ser visto primeiro.
# A ordenação por severidade garante que o operador veja o pior caso imediatamente.
pilha_alertas = []

SEVERIDADE = {"CRÍTICO": 0, "SENSOR": 1, "MÓDULO": 1, "ALERTA": 2, "OUTROS": 3}

def _nivel_severidade(alerta):
    for chave, nivel in SEVERIDADE.items():
        if chave in alerta.upper():
            return nivel
    return SEVERIDADE["OUTROS"]

def empilhar_alerta(alerta):
    pilha_alertas.append(alerta)

def exibir_alertas():
    # Ordena por severidade: críticos primeiro, depois alertas
    # Por que ordenar? Para que o operador veja o problema mais grave primeiro,
    # sem precisar ler toda a lista para encontrar o que requer ação imediata.
    ordenados = sorted(pilha_alertas, key=_nivel_severidade)
    print("\n=== PILHA DE ALERTAS — ORDENADOS POR SEVERIDADE ===\n")
    for alerta in ordenados:
        prefixo = "🔴" if _nivel_severidade(alerta) == 0 else "🟡"
        print(f" {prefixo} {alerta}")

# MATRIZ — dependência setor x recurso
nomes_setores  = ["habitacao", "laboratorio", "agricultura", "comunicacao", "suporte_vida", "transporte"]
nomes_recursos = ["energia", "agua", "oxigenio", "comida"]

matriz_dependencia = [
    [1, 1, 1, 1],  # habitacao
    [1, 1, 1, 0],  # laboratorio
    [1, 1, 0, 1],  # agricultura
    [1, 0, 1, 0],  # comunicacao
    [1, 1, 1, 1],  # suporte_vida
    [1, 0, 0, 0],  # transporte
]

def exibir_matriz():
    print("\n=== MATRIZ DE DEPENDÊNCIA SETOR x RECURSO ===\n")
    cabecalho = f"  {'Setor':<15}" + "".join(f"{r:<12}" for r in nomes_recursos)
    print(cabecalho)
    print("  " + "-" * (15 + 12 * len(nomes_recursos)))
    for i, linha in enumerate(matriz_dependencia):
        valores = "".join(f"{'Sim':<12}" if v else f"{'Não':<12}" for v in linha)
        print(f"  {nomes_setores[i]:<15}{valores}")

# ==========================================
# TELEMETRIA — EXIBIÇÃO DO PACOTE COMPLETO
# ==========================================

def exibir_telemetria():
    print("\n=== PACOTE DE TELEMETRIA ===")

    print("\n  [1] STATUS DOS MÓDULOS\n")
    print(f"  {'Módulo':<20} {'Binário':<10} {'Status'}")
    print("  " + "-" * 40)
    for modulo, ativo in modulos.items():
        # Usamos 1/0 além de True/False para demonstrar representação binária
        binario = 1 if ativo else 0
        status  = "OPERACIONAL" if ativo else "FALHA ⚠"
        print(f"  {modulo:<20} {binario:<10} {status}")

    print("\n  [2] LEITURAS ENERGÉTICAS POR HORÁRIO\n")
    print(f"  {'Horário':<10} {'Geração':<12} {'Consumo':<12} {'Reserva':<12} {'Observação'}")
    print("  " + "-" * 70)
    for l in leituras_energia:
        if l["geracao"] > GERACAO_MAXIMA:
            obs = f"⚠ INCONSISTÊNCIA: geração {l['geracao']} > máx {GERACAO_MAXIMA}"
        elif l["consumo"] > l["geracao"]:
            obs = "déficit"
        else:
            obs = "normal"
        print(f"  {l['horario']:<10} {l['geracao']:<12} {l['consumo']:<12} {l['reserva']:<12} {obs}")

    print("\n  [3] VARIÁVEIS AMBIENTAIS\n")
    for chave, valor in ambiente.items():
        print(f"  {chave:<25}: {valor}")

    print("\n  [4] LOG DE EVENTOS\n")
    print(f"  {'ID':<5} {'Tipo':<22} {'Mensagem'}")
    print("  " + "-" * 80)
    for evento in log_eventos_inicial:
        print(f"  {evento['id']:<5} {evento['tipo']:<22} {evento['mensagem']}")

# ==========================================
# DIAGNÓSTICO DE INCONSISTÊNCIAS
# ==========================================

def diagnosticar_inconsistencias():
    print("\n=== DIAGNÓSTICO DE INCONSISTÊNCIAS ===\n")
    inconsistencias = []

    for l in leituras_energia:
        if l["geracao"] > GERACAO_MAXIMA:
            msg = (f"Horário {l['horario']}: geração {l['geracao']}u "
                   f"excede capacidade máxima ({GERACAO_MAXIMA}u). "
                   f"Provável falha no sensor de telemetria.")
            inconsistencias.append(msg)
            empilhar_alerta(f"SENSOR CORROMPIDO — {msg}")
            registrar_evento(f"INCONSISTÊNCIA: {msg}")

    if not modulos["armazenamento"]:
        msg = "Módulo de armazenamento offline — reserva física pode estar desatualizada."
        inconsistencias.append(msg)
        empilhar_alerta(f"MÓDULO OFFLINE — {msg}")
        registrar_evento(f"FALHA DE MÓDULO: {msg}")

    if inconsistencias:
        for inc in inconsistencias:
            print(f"  ⚠ {inc}")
    else:
        print("  Nenhuma inconsistência detectada.")

# ==========================================
# PORTAS LÓGICAS
# ==========================================
#
# Regra 1 — AND: energia_baixa AND consumo_alto
#   Por quê? Se os dois problemas ocorrem juntos, o risco é dobrado:
#   pouca geração com alto gasto esgota as reservas rapidamente.
#
# Regra 2 — OR: energia_baixa OR tempestade_ativa
#   Por quê? Qualquer um dos dois já é motivo de atenção independente.
#   Uma tempestade pode derrubar painéis solares, mesmo com energia ok.
#
# Regra 3 — NOT: NOT tempestade_ativa
#   Por quê? Se NÃO há tempestade, a geração solar é confiável e podemos
#   planejar recarga de baterias com segurança.
#
# Regra combinada (expressão booleana principal):
#   emergencia = energia_baixa AND (tempestade OR consumo_alto)
#   → Emergência só se declara com energia baixa + pelo menos um agravante.

def porta_AND(a, b): return a and b
def porta_OR(a, b):  return a or b
def porta_NOT(a):    return not a

def demonstrar_portas_logicas():
    print("\n=== PORTAS LÓGICAS ===\n")

    energia_baixa    = energia["solar"] + energia["eolica"] + energia["nuclear"] < 120
    tempestade_ativa = clima["tempestade"]
    consumo_alto     = sum(consumo.values()) > 150

    print(f"  Variáveis:")
    print(f"    energia_baixa    = {energia_baixa}  (geração < 120u?)")
    print(f"    tempestade_ativa = {tempestade_ativa}")
    print(f"    consumo_alto     = {consumo_alto}   (consumo > 150u?)")

    r_and = porta_AND(energia_baixa, consumo_alto)
    r_or  = porta_OR(energia_baixa, tempestade_ativa)
    r_not = porta_NOT(tempestade_ativa)

    print(f"\n  Regra 1 — AND(energia_baixa, consumo_alto)    = {r_and}")
    print(f"    → {'Risco duplo: gerar pouco e gastar muito!' if r_and else 'Sem risco duplo.'}")

    print(f"\n  Regra 2 — OR(energia_baixa, tempestade_ativa) = {r_or}")
    print(f"    → {'Atenção: pelo menos um problema ativo.' if r_or else 'Nenhum dos dois problemas ativo.'}")

    print(f"\n  Regra 3 — NOT(tempestade_ativa)               = {r_not}")
    print(f"    → {'Geração solar confiável para recarga.' if r_not else 'Tempestade ativa — evitar recarga solar.'}")

    emergencia = porta_AND(energia_baixa, porta_OR(tempestade_ativa, consumo_alto))
    print(f"\n  Expressão principal:")
    print(f"    emergencia = AND(energia_baixa, OR(tempestade, consumo_alto)) = {emergencia}")
    print(f"    → {'EMERGÊNCIA DETECTADA' if emergencia else 'Operação dentro do esperado'}")

# ==========================================
# BUSCA LINEAR E BINÁRIA
# ==========================================

def busca_linear(lista_setores, alvo):
    # Percorre do início ao fim, um por um
    # Por quê usar? Lista não está ordenada — única opção é checar cada item
    for i, (setor, valor) in enumerate(lista_setores):
        if setor == alvo:
            return i, valor
    return -1, None

def busca_binaria(lista_ordenada, alvo_valor):
    # Divide o espaço ao meio a cada passo — muito mais rápido em listas grandes
    # Por quê usar? Lista está ordenada por consumo — podemos pular metade dos itens
    esquerda, direita = 0, len(lista_ordenada) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        setor, valor = lista_ordenada[meio]
        if valor == alvo_valor:   return meio, setor
        elif valor < alvo_valor:  esquerda = meio + 1
        else:                     direita  = meio - 1
    return -1, None

def demonstrar_busca():
    print("\n=== ALGORITMOS DE BUSCA ===\n")
    lista_setores  = list(consumo.items())
    lista_ordenada = sorted(lista_setores, key=lambda x: x[1])

    alvo_linear = "laboratorio"
    idx, valor  = busca_linear(lista_setores, alvo_linear)
    print(f"  Busca Linear  → alvo: '{alvo_linear}' (lista original, não ordenada)")
    print(f"    Encontrado na posição {idx} | Consumo: {valor}")
    print(f"    Por quê linear? A lista de setores não tem ordem garantida.")

    alvo_bin    = 40
    idx2, setor = busca_binaria(lista_ordenada, alvo_bin)
    print(f"\n  Busca Binária → alvo consumo: {alvo_bin} (lista ordenada por consumo)")
    if idx2 != -1:
        print(f"    Encontrado na posição {idx2} | Setor: '{setor}'")
    print(f"    Por quê binária? A BST ordenou os setores — podemos dividir e conquistar.")

# ==========================================
# SISTEMAS OPERACIONAIS — ESCALONAMENTO
# ==========================================
#
# Por que simular escalonamento?
# Em um SO real, várias tarefas competem pelo processador ao mesmo tempo.
# O algoritmo de prioridade garante que tarefas críticas (como monitorar
# o suporte à vida) nunca esperem por tarefas secundárias (como calcular
# rotas de transporte). Aqui simulamos esse comportamento na colônia.

tarefas_so = [
    {"nome": "Monitorar suporte à vida", "prioridade": 1, "duracao": 5},
    {"nome": "Verificar comunicação",    "prioridade": 2, "duracao": 3},
    {"nome": "Analisar energia solar",   "prioridade": 3, "duracao": 4},
    {"nome": "Atualizar logs agrícolas", "prioridade": 4, "duracao": 6},
    {"nome": "Calcular rota transporte", "prioridade": 5, "duracao": 2},
]

def escalonamento_prioridade():
    print("\n=== SISTEMAS OPERACIONAIS — ESCALONAMENTO POR PRIORIDADE ===\n")
    ordenadas       = sorted(tarefas_so, key=lambda t: t["prioridade"])
    tempo_acumulado = 0
    print(f"  {'Ordem':<6} {'Tarefa':<35} {'Prior.':<8} {'Dur.':<8} {'Início':<8} {'Fim'}")
    print("  " + "-" * 72)
    for i, tarefa in enumerate(ordenadas, 1):
        inicio = tempo_acumulado
        fim    = tempo_acumulado + tarefa["duracao"]
        print(f"  {i:<6} {tarefa['nome']:<35} {tarefa['prioridade']:<8} {tarefa['duracao']:<8} {inicio:<8} {fim}")
        tempo_acumulado = fim
    print(f"\n  Tempo total: {tempo_acumulado} unidades")

# ==========================================
# BST — SETORES ORDENADOS POR CONSUMO
# ==========================================

class Node:
    def __init__(self, setor, valor):
        self.setor    = setor
        self.valor    = valor
        self.esquerda = None
        self.direita  = None

def inserir(raiz, setor, valor):
    if raiz is None:
        return Node(setor, valor)
    if valor < raiz.valor:
        raiz.esquerda = inserir(raiz.esquerda, setor, valor)
    else:
        raiz.direita  = inserir(raiz.direita, setor, valor)
    return raiz

def em_ordem(raiz):
    if raiz is not None:
        em_ordem(raiz.esquerda)
        print(f"  {raiz.setor:<15} -> Consumo: {raiz.valor}")
        em_ordem(raiz.direita)

def printBST():
    raiz = None
    for setor, valor in consumo.items():
        raiz = inserir(raiz, setor, valor)
    print("\n=== SETORES ORDENADOS POR CONSUMO (BST) ===\n")
    em_ordem(raiz)

# ==========================================
# CLASSIFICAÇÃO UNIFICADA DE STATUS
# ==========================================
#
# Por que usar faixas de segurança?
# Cada variável tem dois limiares: alerta (aviso antecipado) e crítico (ação imediata).
# Isso evita que o sistema só reaja quando já é tarde demais.
# O parâmetro "inverso" inverte a lógica para variáveis onde valores ALTOS são ruins
# (ex.: consumo alto é ruim, geração alta é boa).

def classificar_status(valor, limiar_critico, limiar_alerta, inverso=False):
    if not inverso:
        # Valores ALTOS são bons (ex.: geração de energia, nível de oxigênio)
        if valor <= limiar_critico:  return "CRÍTICO"
        elif valor <= limiar_alerta: return "ALERTA"
        else:                        return "NORMAL"
    else:
        # Valores ALTOS são ruins (ex.: consumo, temperatura extrema)
        if valor >= limiar_critico:  return "CRÍTICO"
        elif valor >= limiar_alerta: return "ALERTA"
        else:                        return "NORMAL"

def classificar_todos():
    print("\n=== CLASSIFICAÇÃO DE STATUS DA COLÔNIA ===\n")
    print(f"  {'Variável':<25} {'Valor':<10} {'Status':<10} {'Regra aplicada'}")
    print("  " + "-" * 72)

    geracao       = energia["solar"] + energia["eolica"] + energia["nuclear"]
    consumo_total = sum(consumo.values())
    eficiencia    = round((geracao / consumo_total) * 100, 1)

    # (nome, valor, limiar_critico, limiar_alerta, inverso, explicação da regra)
    variaveis = [
        ("Geração total",    geracao,                   100,  130, False, "crítico se < 100, alerta se < 130"),
        ("Eficiência (%)",   eficiencia,                 80,  100, False, "crítico se < 80%, alerta se < 100%"),
        ("Reserva energia",  energia["reserva_energia"],  20,   35, False, "crítico se < 20, alerta se < 35"),
        ("Oxigênio",         reservas["oxigenio"],      1000, 2000, False, "crítico se < 1000, alerta se < 2000"),
        ("Água",             reservas["agua"],          2000, 3500, False, "crítico se < 2000, alerta se < 3500"),
        ("Consumo total",    consumo_total,              190,  170, True,  "crítico se > 190, alerta se > 170"),
        ("Temperatura (°C)", abs(clima["temperatura"]),   45,   42, True,  "crítico se > 45°C, alerta se > 42°C"),
        ("Radiação (mSv/h)", ambiente["nivel_radiacao"],  5.0,  3.5, True, "crítico se > 5.0, alerta se > 3.5"),
        ("Sinal (%)",        ambiente["qualidade_sinal"],  60,   75, False, "crítico se < 60%, alerta se < 75%"),
    ]

    for nome, valor, lc, la, inv, regra in variaveis:
        status = classificar_status(valor, lc, la, inv)
        registrar_evento(f"{nome}: {valor} → {status}")
        if status in ("CRÍTICO", "ALERTA"):
            empilhar_alerta(f"{status} — {nome} (valor: {valor})")
        print(f"  {nome:<25} {str(valor):<10} {status:<10} {regra}")

    return geracao, consumo_total

# ==========================================
# PREVISÃO — REGRESSÃO LINEAR
# ==========================================
#
# Por que regressão linear?
# Temos dados históricos de vento e energia gerada. Ao ajustar uma reta
# entre esses pontos, conseguimos estimar quanto energia será gerada
# para qualquer velocidade de vento — sem precisar de bibliotecas externas.
#
# Metodologia:
#   1. Organizar dados em listas (vento_hist, energia_hist)
#   2. Calcular os coeficientes m e b pelo método dos mínimos quadrados
#   3. Aplicar y = m*x + b para o vento atual
#
# A previsão influencia a decisão do sistema:
#   → Se energia eólica prevista + solar + nuclear < consumo estimado,
#     o sistema recomenda pré-carregamento das baterias.

def prever_energia_eolica(vento_atual):
    vento_hist   = [8, 10, 12]
    energia_hist = [20, 25, 30]

    n       = len(vento_hist)
    soma_x  = sum(vento_hist)
    soma_y  = sum(energia_hist)
    soma_xy = sum(vento_hist[i] * energia_hist[i] for i in range(n))
    soma_x2 = sum(v**2 for v in vento_hist)

    m = (n * soma_xy - soma_x * soma_y) / (n * soma_x2 - soma_x**2)
    b = (soma_y - m * soma_x) / n

    eolica_prevista = round(m * vento_atual + b)

    print(f"\n=== PREVISÃO DE ENERGIA EÓLICA (REGRESSÃO LINEAR) ===\n")
    print(f"  Dados históricos → vento: {vento_hist} | energia: {energia_hist}")
    print(f"  Metodologia:       mínimos quadrados → y = m*x + b")
    print(f"  Coeficiente (m):   {round(m, 2)}  |  Intercepto (b): {round(b, 2)}")
    print(f"  Fórmula ajustada:  y = {round(m,2)}x + {round(b,2)}")
    print(f"  Vento atual:       {vento_atual} m/s")
    print(f"  Energia prevista:  {eolica_prevista} unidades")

    # DECISÃO BASEADA NA PREVISÃO
    # Se a eólica prevista for menor que o valor atual registrado,
    # há risco de queda de geração — recomenda-se pré-carregar baterias.
    geracao_prevista = energia["solar"] + eolica_prevista + energia["nuclear"]
    consumo_estimado = sum(consumo.values())

    print(f"\n  Impacto na decisão:")
    print(f"    Geração prevista total: {geracao_prevista}u  |  Consumo estimado: {consumo_estimado}u")

    if geracao_prevista < consumo_estimado:
        deficit_previsto = consumo_estimado - geracao_prevista
        msg = (f"PREVISÃO: déficit energético de {deficit_previsto}u esperado. "
               f"Recomenda-se pré-carregar baterias e reduzir consumo não essencial.")
        print(f"    ⚠ {msg}")
        empilhar_alerta(f"ALERTA — {msg}")
        registrar_evento(msg)
    else:
        excedente = geracao_prevista - consumo_estimado
        print(f"    ✓ Geração prevista suficiente. Excedente de {excedente}u pode ser armazenado.")

    return eolica_prevista

# ==========================================
# ANÁLISE ENERGÉTICA
# ==========================================
#
# Por que comparar geração com consumo?
# A colônia precisa de energia contínua. Se o consumo superar a geração,
# as baterias começam a drenar. Se a reserva também for insuficiente,
# sistemas críticos podem falhar — incluindo o suporte à vida.

def analise_de_energia(geracao_total, consumo_total):
    reserva_total = energia["baterias"] + energia["reserva_energia"]
    diferenca     = geracao_total - consumo_total
    eficiencia    = round((geracao_total / consumo_total) * 100, 1)

    print("\n=== ANÁLISE ENERGÉTICA ===\n")
    print(f"  Solar:          {energia['solar']}")
    print(f"  Eólica:         {energia['eolica']}")
    print(f"  Nuclear:        {energia['nuclear']}")
    print(f"  Geração total:  {geracao_total}")
    print(f"  Consumo total:  {consumo_total}")
    print(f"  Reserva:        {reserva_total}")

    print("\n  Consumo por setor:")
    for setor, valor in consumo.items():
        print(f"    {setor:<15}: {valor}")

    print("\n  Diagnóstico:")
    if consumo_total > geracao_total:
        # Regra: se consumo > geração → há déficit
        # Ação: verificar se a reserva cobre; caso contrário, situação crítica
        deficit = abs(diferenca)
        print(f"  ALERTA: consumo maior que geração! Déficit: {deficit}")
        if reserva_total >= deficit:
            print(f"  Reserva suficiente para cobrir o déficit.")
        else:
            print(f"  CRÍTICO: reserva insuficiente! Faltam {deficit - reserva_total}u.")
    elif geracao_total > consumo_total:
        # Regra: se geração > consumo → há excedente
        # Ação: armazenar para evitar desperdício de energia renovável
        print(f"  SUGESTÃO: armazenar excedente ({diferenca}u disponíveis).")
    else:
        print("  Energia equilibrada.")

    print(f"\n  Eficiência geração/consumo: {eficiencia}%")
    if eficiencia < 80:
        # Crítico: geração muito abaixo do necessário — risco iminente
        print("  STATUS: situação crítica.")
    elif eficiencia < 100:
        # Alerta: ainda deficitário, mas reservas cobrem por ora
        print("  STATUS: atenção necessária.")
    elif eficiencia < 130:
        # Normal: geração cobre consumo com margem razoável
        print("  STATUS: operação estável.")
    else:
        # Excedente alto: oportunidade de expandir reservas
        print("  STATUS: geração excedente — expandir reservas.")

# ==========================================
# DECISÃO AUTOMÁTICA
# ==========================================
#
# Por que desligar sistemas não essenciais no modo economia?
# Quando a energia total cai abaixo de 40u, manter todos os sistemas
# ativos esgotaria as reservas em poucos ciclos. Desligar laboratório,
# agricultura e transporte reduz o consumo sem colocar vidas em risco.
# Suporte à vida e comunicação são mantidos por serem inegociáveis.

def modo_economia(energia_total, consumo_total):
    print("\n=== DECISÃO AUTOMÁTICA ===\n")

    transporte = comunicacao = suporte_vida = agricultura = laboratorio = habitacao = True

    # Regra com AND: energia baixa E consumo alto → alerta combinado
    # Por quê AND? Os dois juntos criam risco maior do que cada um separado.
    if energia_total <= 40:
        agricultura = laboratorio = transporte = False
        print("  MODO ECONOMIA ATIVADO — sistemas não essenciais desligados.")
        print("  Motivo: energia total ≤ 40u — reservas em risco iminente.")
        registrar_evento("Modo economia ativado automaticamente.")
        empilhar_alerta("CRÍTICO — Modo economia ativado por energia ≤ 40u!")
    elif energia_total <= 50 and consumo_total >= 50:
        # AND: os dois problemas ocorrem juntos — risco elevado
        print("  ALERTA: energia baixa (≤50u) E consumo alto (≥50u) — reduza o consumo!")
        print("  Motivo: combinação de pouca geração com alto gasto acelera o esvaziamento das reservas.")
    elif energia_total <= 75:
        # Apenas energia baixa, sem agravante de consumo
        print("  Energia baixa (≤75u) — monitore os sistemas.")
        print("  Motivo: geração abaixo do ideal, mas consumo ainda controlável.")
    else:
        print("  Energia estável — operação normal.")

    print("\n  Status dos sistemas:")
    print(f"    Comunicação:    {'Ligado' if comunicacao  else 'Desligado'}")
    print(f"    Suporte à vida: {'Ligado' if suporte_vida else 'Desligado'}")
    print(f"    Agricultura:    {'Ligado' if agricultura  else 'Desligado'}")
    print(f"    Laboratório:    {'Ligado' if laboratorio  else 'Desligado'}")
    print(f"    Habitação:      {'Ligado' if habitacao    else 'Desligado'}")
    print(f"    Transporte:     {'Ligado' if transporte   else 'Desligado'}")

# ==========================================
# RECOMENDAÇÕES TÉCNICAS
# ==========================================
#
# Cada recomendação tem um nível de severidade explícito e uma ação clara.
# As recomendações são ordenadas por severidade antes de serem exibidas,
# garantindo que o operador veja primeiro o que exige ação imediata.

def recomendacoes_tecnicas(geracao_total, consumo_total):
    print("\n=== RECOMENDAÇÕES TÉCNICAS (ordenadas por severidade) ===\n")

    eficiencia    = round((geracao_total / consumo_total) * 100, 1)
    reserva_total = energia["baterias"] + energia["reserva_energia"]

    # Cada recomendação: (nivel_severidade, texto)
    # 0 = crítico, 1 = alerta, 2 = manutenção/normal
    recomendacoes = []

    # Energia
    if eficiencia < 80:
        recomendacoes.append((0, "CRÍTICO    | Energia: ativar protocolos de emergência e redistribuir carga."))
    elif eficiencia < 100:
        recomendacoes.append((1, "ALERTA     | Energia: reduzir consumo do laboratório e transporte em até 30%."))
    else:
        recomendacoes.append((2, "NORMAL     | Energia: estável — armazenar excedente nas baterias."))

    # Reserva
    if reserva_total < 30:
        recomendacoes.append((0, "CRÍTICO    | Reserva: baterias abaixo do mínimo — recarga imediata."))
    elif reserva_total < 50:
        recomendacoes.append((1, "ALERTA     | Reserva: programar recarga na próxima janela solar."))

    # Oxigênio
    if reservas["oxigenio"] < 1000:
        recomendacoes.append((0, "CRÍTICO    | Oxigênio: nível perigoso — acionar gerador de backup."))
    elif reservas["oxigenio"] < 2000:
        recomendacoes.append((1, "ALERTA     | Oxigênio: baixo — ativar sistemas de reciclagem."))

    # Água
    if reservas["agua"] < 2000:
        recomendacoes.append((0, "CRÍTICO    | Água: crítica — acionar protocolo de racionamento."))
    elif reservas["agua"] < 3500:
        recomendacoes.append((1, "ALERTA     | Água: abaixo do ideal — inspecionar captação."))

    # Temperatura
    if abs(clima["temperatura"]) > 45:
        recomendacoes.append((0, "CRÍTICO    | Temperatura: extrema — reforçar isolamento térmico."))
    elif abs(clima["temperatura"]) > 42:
        recomendacoes.append((1, "ALERTA     | Temperatura: elevada — monitorar aquecimento."))

    # Módulo offline
    if not modulos["armazenamento"]:
        recomendacoes.append((1, "FALHA      | Armazenamento: módulo offline — verificar sensor e reinicializar."))

    # Transporte em manutenção
    if setores["transporte"]["status"] == "manutencao":
        recomendacoes.append((2, "MANUTENÇÃO | Transporte: concluir reparos antes da próxima missão externa."))

    # Eólica
    if energia["eolica"] < 20:
        recomendacoes.append((1, "ALERTA     | Eólica: geração baixa — verificar turbinas."))

    # Sustentabilidade
    total_renovavel = energia["solar"] + energia["eolica"]
    total_geracao   = total_renovavel + energia["nuclear"]
    pct_renovavel   = round(total_renovavel / total_geracao * 100, 1)
    recomendacoes.append((2,
        f"SUSTENTABILIDADE | {pct_renovavel}% da geração é renovável. "
        + ("Meta atingida." if pct_renovavel >= 40 else "Aumentar participação renovável.")
    ))

    # Ordenar por severidade: 0 (crítico) → 1 (alerta) → 2 (normal)
    recomendacoes.sort(key=lambda x: x[0])

    for _, rec in recomendacoes:
        print(f"  → {rec}")
        registrar_evento(rec)

# ==========================================
# EXECUÇÃO PRINCIPAL
# ==========================================

def executar_colonia():
    print("=" * 55)
    print("   SISTEMA INTELIGENTE DA COLÔNIA AURORA")
    print("=" * 55)

    exibir_hierarquia()                                         # Hierarquia explícita
    exibir_telemetria()                                         # Pacote de telemetria
    diagnosticar_inconsistencias()                              # Anomalias
    printBST()                                                  # BST / ordenação
    exibir_matriz()                                             # Matriz
    demonstrar_portas_logicas()                                 # Portas lógicas + explicações
    demonstrar_busca()                                          # Busca + explicações
    escalonamento_prioridade()                                  # SO
    geracao_total, consumo_total = classificar_todos()          # Status + regras explicadas
    eolica_prevista = prever_energia_eolica(clima["vento"])     # Regressão → influencia decisão
    analise_de_energia(geracao_total, consumo_total)            # Análise + explicações
    modo_economia(geracao_total, consumo_total)                 # Decisão + motivos
    recomendacoes_tecnicas(geracao_total, consumo_total)        # Recomendações ordenadas
    exibir_alertas()                                            # Pilha ordenada por severidade
    processar_eventos()                                         # Fila

executar_colonia()
