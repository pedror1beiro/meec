# Prática RTOS 1 — Gestão de tarefas com FreeRTOS

SOTER · MEEC (ISEP) · STM32F103RB a 72 MHz (HSE 12 MHz × 6) · FreeRTOS V10.4.6 ·
projeto STM32CubeIDE 1.19 · tick de 1 ms (`configTICK_RATE_HZ = 1000`)

Objetivos do enunciado: criação/suspensão de tarefas, controlo de ciclo, escalonador
preemptivo e não preemptivo, *starvation* e API do FreeRTOS (12 exercícios).

## Estrutura

```
pratica-rtos1/
├── README.md                      # este ficheiro: organização, como testar e resultados
├── .clang-format-ignore           # código de terceiros fora da verificação de formatação
└── firmware/3SO_FreeRTOS/         # projeto STM32CubeIDE
    ├── src/main.c                 # todos os exercícios (1 a 12)
    ├── inc/exercicio.h            # escolha do exercício a compilar
    ├── inc/FreeRTOSConfig.h       # alterado (ver abaixo)
    └── ...                        # FreeRTOS, StdPeriph, CMSIS, LCD, startup (base do docente)
```

Todos os exercícios estão num único `main.c`. O exercício escolhe-se em `inc/exercicio.h`:

```c
#define EXERCICIO 12 /* 1 a 12 */
```

Cada exercício parte do anterior, como pede o enunciado: a tarefa de suspensão só existe no
exercício 3 (equivale a comentar o seu `xTaskCreate`), o ciclo `for` só existe nos exercícios
4 e 5, e a tarefa de *starvation* só no 9.

Alterações ao `FreeRTOSConfig.h`:

| Parâmetro | Valor | Porquê |
|---|---|---|
| `configUSE_PREEMPTION` | `0` no ex. 8, `1` nos restantes | escalonador não preemptivo (ex. 8) |
| `configUSE_TRACE_FACILITY` | `1` | `uxTaskGetSystemState()` (ex. 11) e `vTaskList()` (ex. 12) |
| `configUSE_STATS_FORMATTING_FUNCTIONS` | `1` | `vTaskList()` (ex. 12) |

O `FreeRTOSConfig.h` inclui o `exercicio.h`, por isso a troca para não preemptivo é automática.

## Como testar

1. No STM32CubeIDE: *File → Import → Existing Projects into Workspace* e escolher
   `firmware/3SO_FreeRTOS`.
2. Editar `inc/exercicio.h` com o número do exercício.
3. *Project → Clean* e *Build* (necessário ao mudar de exercício, porque o `FreeRTOSConfig.h`
   também depende dele) e programar a placa.
4. Exercícios 6–9 e 12: abrir um terminal série (Cutecom, Realterm, …) a 115200 bps, 8N1.

Os 12 exercícios foram compilados e linkados com `arm-none-eabi-gcc` (mesmas flags do projeto:
`-mcpu=cortex-m3 -Os`, newlib-nano) sem avisos. O maior (ex. 12) ocupa ≈ 12,7 KB de flash e
cabe nos 20 KB de RAM (17 KB são o heap do FreeRTOS).

> Os resultados abaixo são o comportamento esperado, deduzido do código, do assembly gerado e
> da taxa de transmissão da USART. Os tempos (≈ 15 ms do ciclo `for`, tempos de envio) devem ser
> confirmados na placa, por exemplo com um osciloscópio nos LED.

## Criação de tarefas

### 1. Projeto exemplo

`main()` configura o relógio (HSE 12 MHz → PLL × 6 = 72 MHz, 2 wait states na flash),
configura PB0 como saída push-pull, cria a tarefa `Flash1` (prioridade 1) e arranca o
escalonador com `vTaskStartScheduler()`, que cria também a tarefa IDLE (prioridade 0). A tarefa
bloqueia 1000 ms com `vTaskDelay` e troca o estado do LED, por isso o LED muda a cada 1 s:
período de 2 s, ou seja **0,5 Hz**. Enquanto a tarefa está bloqueada corre a IDLE.

### 2. Segunda tarefa (LED PB1 a 0,5 Hz)

`prvFlashTask2` é criada com `xTaskCreate` e é igual à tarefa 1, mas sobre PB1 (acrescentado
ao `prvSetupGPIO`). Os dois LED piscam a 0,5 Hz praticamente em fase, porque as tarefas são
criadas no mesmo instante e têm o mesmo período.

### 3. Suspender/retomar a tarefa 1 de 10 em 10 s

A tarefa `SuspRes` faz `vTaskDelay(10 s)` → `vTaskSuspend(HandleTask1)` →
`vTaskDelay(10 s)` → `vTaskResume(HandleTask1)`.

**Resultado:** durante 10 s o LED PB0 pisca; nos 10 s seguintes fica congelado no estado em que
estava, e o LED PB1 continua sempre a piscar. Uma tarefa suspensa sai das listas do escalonador
e só volta com `vTaskResume`. Como a tarefa 1 é suspensa enquanto está bloqueada no
`vTaskDelay`, ao ser retomada passa logo a *Ready* (o atraso pendente é descartado), e o LED
muda de estado logo a seguir ao `vTaskResume`.

## Controlo de ciclo

### 4. Ciclo `for` na tarefa 1 com `vTaskDelay`

No assembly gerado, cada iteração do ciclo (variável `volatile`, lida e escrita na stack) tem
≈ 10 instruções; com os wait states da flash dá ≈ 15–20 ciclos, ou seja **≈ 15 ms de CPU** por
execução da tarefa 1.

**Resultado:** os LED começam em fase mas desfasam-se progressivamente. O `vTaskDelay` é
**relativo**: bloqueia 1000 ms a contar da chamada, que na tarefa 1 só acontece depois do ciclo.
O período real da tarefa 1 passa a 1000 ms + tempo de execução (≈ 1015 ms), enquanto a tarefa 2
mantém 1000 ms. O erro acumula-se a cada ciclo: em cerca de meio minuto o desfasamento chega a
0,5 s e em pouco mais de um minuto os LED ficam em oposição de fase. Com `vTaskDelay`, o período
depende do tempo de execução da tarefa (e de eventuais preempções), o que não serve para tarefas
periódicas.

### 5. `vTaskDelayUntil` nas tarefas 1 e 2

As duas tarefas guardam `xLastExecutionTime = xTaskGetTickCount()` e usam
`vTaskDelayUntil(&xLastExecutionTime, 1000 ms)`.

**Resultado:** mesmo com o ciclo `for`, os LED ficam sincronizados indefinidamente. O
`vTaskDelayUntil` bloqueia até um instante **absoluto** (último despertar + período) e atualiza
a referência, por isso o tempo gasto pela tarefa não se soma ao período: a tarefa acorda a cada
1000 ticks exatos. O tempo de execução só desloca o instante em que o LED muda *dentro* de cada
período (jitter), sem acumular erro. É o mecanismo correto para tarefas periódicas, desde que o
tempo de execução seja menor que o período.

## Escalonador do FreeRTOS

O ciclo `for` foi removido, as tarefas 1 e 2 passaram a 10 ms e `prvSetupUSART2()` passa a ser
chamada no `main()`. Tempos de envio a 115200 bps, 8N1 (10 bits/carácter ≈ 86,8 µs):

| Mensagem | Caracteres | Tempo na USART |
|---|---|---|
| Tarefa 1 — ex. 6 | 35 | ≈ 3,0 ms |
| Tarefa 2 — ex. 6 | 44 | ≈ 3,8 ms |
| Tarefa 1 — ex. 7/8 | 78 | ≈ 6,8 ms |
| Tarefa 2 — ex. 7/8 | 86 | ≈ 7,5 ms |

Atenção: `prvSendMessageUSART2` espera por *polling* da flag TXE. A tarefa ocupa o CPU durante
todo o envio, não fica bloqueada.

### 6. Tarefas 1 e 2 a cada 10 ms com mensagens

**Resultado esperado:** as mensagens aparecem **misturadas**, por exemplo
`Mensagen envO segundo LED miada ao fim de...`. As duas tarefas têm a mesma prioridade e acordam
no mesmo tick; com preempção e *time slicing* (ativo por omissão), o escalonador alterna entre
elas a cada tick (1 ms), ≈ 11 caracteres por fatia. A USART é um recurso partilhado sem exclusão
mútua, por isso o texto intercala-se. A carga (≈ 6,9 ms em cada 10 ms) cabe no período: ambas
cumprem os 10 ms e a IDLE corre no resto. O LED PB1 muda de estado a cada 10 ms e parece sempre
aceso. Para mensagens íntegras seria preciso um *mutex* ou uma tarefa *gatekeeper* da USART.

### 7. Tarefa 2 com prioridade superior

Tarefa 1: `tskIDLE_PRIORITY + 1`; tarefa 2: `tskIDLE_PRIORITY + 2`; mensagens alteradas.

**Resultado:**

- A mensagem da tarefa 2 aparece **sempre completa**: quando acorda, preempta imediatamente a
  tarefa 1, e nada a interrompe a ela.
- A mensagem da tarefa 1 aparece **cortada**, com mensagens completas da tarefa 2 no meio.
- A carga passa a ≈ 7,5 + 6,8 = 14,3 ms por cada 10 ms (> 100 %). A tarefa 2 cumpre sempre o
  período. A tarefa 1 só tem ≈ 2,5 ms livres por período, precisa de ≈ 3 períodos por mensagem
  e **falha os prazos**. Como está sempre atrasada, o `vTaskDelayUntil` regressa sem bloquear,
  a tarefa 1 fica sempre *Ready* e a IDLE deixa de correr.

É o escalonamento preemptivo por prioridades fixas: a tarefa mais prioritária tem latência
mínima e determinística, à custa das menos prioritárias.

### 8. Escalonador não preemptivo (`configUSE_PREEMPTION 0`)

**Resultado:** as mensagens passam a aparecer **sempre inteiras**. No modo cooperativo o tick
continua a contar, mas só há troca de tarefa quando a tarefa em execução bloqueia ou cede o CPU
(`vTaskDelayUntil`, `taskYIELD`), por isso um envio nunca é interrompido.

Diferenças em relação ao exercício 7:

- A prioridade deixa de garantir resposta imediata. Se a tarefa 2 acorda com a tarefa 1 a meio
  de um envio, espera até ≈ 6,8 ms: a latência da tarefa prioritária depende da menos
  prioritária, aparece jitter e os 10 ms deixam de estar garantidos. A prioridade só decide quem
  corre a seguir quando o CPU é libertado.
- Como a tarefa 2 se atrasa, o `vTaskDelayUntil` regressa logo e, sendo ela a *Ready* mais
  prioritária, por vezes envia várias mensagens seguidas para recuperar; a tarefa 1 envia ainda
  menos vezes.
- Vantagem: não há acesso concorrente à USART a meio de uma mensagem. Desvantagem: perde-se
  determinismo temporal, e uma tarefa que nunca bloqueie bloqueia todas, sejam quais forem as
  prioridades.

## *Starvation* de uma tarefa

### 9. Tarefa de prioridade máxima com ciclo infinito

Escalonador de novo preemptivo, configuração do exercício 7 e mais a tarefa `Starve` com
prioridade `tskIDLE_PRIORITY + 3` (acima de todas), com apenas `for(;;){ while(1); }`.

**Resultado:** todas as outras tarefas deixam de correr. Os LED param no estado em que estavam,
a USART deixa de enviar e nem a IDLE volta a executar. O SysTick continua e o tick count
continua a subir, mas o escalonador escolhe sempre a *Ready* de maior prioridade, que nunca
bloqueia.

**Sobre o *polling*:** num RTOS uma tarefa não deve ficar em espera ativa por uma variável ou
porto de I/O. Gasta CPU sem trabalho útil e, se tiver prioridade elevada, impede todas as de
menor prioridade de correr. As alternativas são mecanismos bloqueantes: semáforos, filas,
*task notifications* ou *event groups* sinalizados a partir de uma ISR. No limite, um *polling*
periódico com `vTaskDelay`/`vTaskDelayUntil` entre leituras, para a tarefa ficar *Blocked*
entre verificações. A própria `prvSendMessageUSART2` mostra o problema: o *polling* da flag TXE
explica a carga de CPU alta dos exercícios 6–8. Com interrupção ou DMA, o CPU ficaria livre
durante a transmissão.

## API do FreeRTOS

O LCD (ST7735, 128×160) é inicializado no `main()` antes do escalonador (`lcd_init()` usa
atrasos por *polling*). Só uma tarefa escreve no LCD, por isso não há conflitos no SPI. As
strings são preenchidas com espaços para apagar dígitos antigos (`lcd_draw_char` também pinta o
fundo).

### 10. Tick count e número de tarefas no display

- `flash` (prioridade 1): LED PB0 a 0,5 Hz com `vTaskDelayUntil` de 1000 ms.
- `LCD` (prioridade 1, stack de 256 palavras por causa do `snprintf`): a cada 500 ms escreve
  `xTaskGetTickCount()` e `uxTaskGetNumberOfTasks()`.

**Resultado:** o tick aumenta ≈ 500 em cada atualização (1 tick = 1 ms) e o número de tarefas é
**3**: `flash`, `LCD` e `IDLE` (não há tarefa de timers, `configUSE_TIMERS = 0`).

### 11. Nome e prioridade das tarefas

A tarefa do LCD chama `uxTaskGetSystemState()`, que preenche um array de `TaskStatus_t` com o
nome (`pcTaskName`) e a prioridade (`uxCurrentPriority`) de cada tarefa. A lista é ordenada pelo
número da tarefa para não mudar de ordem entre atualizações. Esta função exige
`configUSE_TRACE_FACILITY = 1` (estava a 0; sem isso a ligação falha). Em alternativa, podiam
usar-se `pcTaskGetName(handle)` e `uxTaskPriorityGet(handle)` sobre os *handles* das duas
tarefas.

```
Tick:   12345
Tarefas: 3
Nome        Prio
flash       1
LCD         1
IDLE        0
```

### 12. `vTaskList` pela USART

- Tarefa 1 `flash`: LED PB0 a 0,5 Hz.
- Tarefa 2 `task2`: tick count no LCD a cada 500 ms.
- Tarefa 3 `task3`: a cada 2 s chama `vTaskList()` para um buffer estático de 512 bytes
  (≈ 40 bytes por tarefa) e envia-o pela USART2 com cabeçalho.

```
Name            State   Prio    Stack   Num
-------------------------------------------
task3           X       1       ...     3
IDLE            R       0       ...     4
task2           B       1       ...     2
flash           B       1       ...     1
```

- **State:** `X` = em execução, `R` = Ready, `B` = Blocked, `S` = Suspended, `D` = Deleted.
  Nesta versão (10.x) a tarefa que chama `vTaskList` aparece com `X`; no enunciado, feito com
  uma versão mais antiga, aparece `R`. A `task3` está a correr porque é ela que gera a lista; a
  IDLE está *Ready*; `flash` e `task2` estão *Blocked* no `vTaskDelayUntil`.
- **Prio:** prioridade atual.
- **Stack:** *high water mark*, o mínimo de stack livre (palavras de 4 bytes) desde a criação.
  Serve para dimensionar as stacks; um valor perto de 0 indica risco de *stack overflow*.
- **Num:** número atribuído na criação. A IDLE tem o 4 porque só é criada em
  `vTaskStartScheduler()`, depois das três tarefas da aplicação.

## Origem do código

O projeto base (`3SO_FreeRTOS`, configuração da placa, driver do LCD e funções da USART) foi
fornecido pelo docente de SOTER. O kernel FreeRTOS (licença MIT), a ST Standard Peripheral
Library e o CMSIS mantêm as licenças e os avisos originais e estão listados em
`.clang-format-ignore` para não serem reformatados. O trabalho desta prática está em
`src/main.c`, `inc/exercicio.h` e nas alterações ao `inc/FreeRTOSConfig.h`. Os enunciados em
PDF não estão incluídos.
