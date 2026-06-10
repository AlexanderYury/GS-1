# Sistema Inteligente da Colônia Aurora

O código simula um sistema de gerenciamento de uma colônia espacial. Ele organiza dados, analisa energia, faz previsões e toma decisões automáticas.


1. RESUMO DO PROBLEMA
O código simula um sistema inteligente de monitoramento e tomada de decisão para a Colônia Aurora.
Seu objetivo é acompanhar o estado dos recursos da colônia (energia, água, oxigênio, comunicação,
temperatura e infraestrutura), detectar falhas, identificar inconsistências em sensores, prever a
geração de energia e recomendar ações para garantir a segurança e a sustentabilidade da missão.

2. ESTRUTURAS DE DADOS USADAS
- Dicionários (dict): armazenam informações de energia, clima, reservas, módulos, setores e hierarquia.
- Listas (list): armazenam leituras históricas, tarefas, eventos e dados de consumo.
- Fila (deque): utilizada para processar eventos em ordem FIFO (First In, First Out).
- Pilha (list): utilizada para armazenar alertas e exibi-los por severidade.
- Matriz (lista bidimensional): representa dependências entre setores e recursos.
- Árvore Binária de Busca (BST): organiza os setores de acordo com o consumo energético.

3. REGRAS LÓGICAS PRINCIPAIS
- AND: energia_baixa AND consumo_alto.
  Indica risco elevado quando há pouca geração e alto consumo simultaneamente.

- OR: energia_baixa OR tempestade.
  Gera atenção quando pelo menos um problema relevante ocorre.

- NOT: NOT tempestade.
  Indica condições seguras para geração solar.

- Expressão principal:
  emergencia = energia_baixa AND (tempestade OR consumo_alto)

  A emergência só é declarada quando a energia está baixa e existe pelo menos um agravante.

4. TÉCNICA DE PREVISÃO
O sistema utiliza Regressão Linear Simples pelo método dos mínimos quadrados.
São usados dados históricos de velocidade do vento e energia gerada para calcular uma reta:

y = m*x + b

Com essa equação, o sistema estima a geração futura de energia eólica e verifica se a produção
prevista será suficiente para atender ao consumo esperado.

5. COMO EXECUTAR O CÓDIGO
1. Instale o Python 3.
2. Salve o código em um arquivo, por exemplo:
   colonia_aurora.py
3. Abra um terminal na pasta do arquivo.
4. Execute o comando:

   python sistema.py

5. O sistema exibirá relatórios, diagnósticos, previsões, alertas e recomendações automaticamente.

6. EXEMPLO DE ENTRADA E SAÍDA

Entrada:
- Velocidade do vento atual: 12 m/s
- Geração solar: 50
- Geração eólica: 30
- Geração nuclear: 80
- Consumo total: 180

Saída (resumida):
- Detecção de inconsistência no sensor de geração às 04:00.
- Classificação dos recursos da colônia.
- Previsão de energia eólica por regressão linear.
- Análise energética indicando déficit ou excedente.
- Recomendações técnicas priorizadas.
- Alertas organizados por severidade.
- Processamento dos eventos registrados.
