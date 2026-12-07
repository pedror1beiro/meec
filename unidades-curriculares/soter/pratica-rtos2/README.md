# Prática RTOS 2 — Mutex e semáforos

SOTER · MEEC (ISEP) · STM32F103RB a 72 MHz · FreeRTOS V10.4.6 · projeto STM32CubeIDE 1.19 ·
placa 3S0 rev. 1.2

Objetivo do enunciado: estudar os mecanismos de exclusão mútua e sincronização do FreeRTOS
(mutexes, semáforos binários, semáforos binários libertados por interrupções e semáforos de
contagem), em 6 exercícios.

## Estrutura

```
pratica-rtos2/
├── README.md                      # este ficheiro: organização, como testar e resultados
├── .clang-format-ignore           # código de terceiros fora da verificação de formatação
└── firmware/3SO_FreeRTOS/         # projeto STM32CubeIDE
    ├── src/main.c                 # todos os exercícios (1 a 6), a partir do main_mutex.c
    ├── inc/exercicio.h            # escolha do exercício a compilar
    ├── inc/FreeRTOSConfig.h       # + configUSE_COUNTING_SEMAPHORES 1
    ├── src/stm32f10x_it.c         # EXTI1_IRQHandler vazio comentado (passa para o main.c)
    └── ...                        # FreeRTOS, StdPeriph, CMSIS, LCD, startup (base do docente)
```

O exercício escolhe-se em `inc/exercicio.h` (`#define EXERCICIO 1..6`). O exercício 1 é o
`main_mutex.c` fornecido, com a correção pedida; os seguintes partem dele, como no enunciado.

Alterações fora do `main.c`:

| Ficheiro | Alteração | Porquê |
|---|---|---|
| `inc/FreeRTOSConfig.h` | `configUSE_COUNTING_SEMAPHORES 1` | `xSemaphoreCreateCounting()` (ex. 5 e 6); por omissão está a 0 |
| `src/stm32f10x_it.c` | `EXTI1_IRQHandler` vazio passa a comentário | a ISR do botão é definida no `main.c` (ex. 3–6); o `USART2_IRQHandler` já vinha comentado |

### Hardware usado (esquema da placa 3S0 rev. 1.2)

| Recurso | Pino | Notas |
|---|---|---|
| LED de utilizador | PB0, PB1 | ativo a 1 |
| LED RGB vermelho / verde / azul | PB6 / PB7 / PB8 | ânodo comum a 3V3: acende com o pino a 0 |
| Botão SW5 | PA1 | liga a GND: entrada com pull-up interno, pressionado = 0 |
| USART2 | PA2 (TX), PA3 (RX) | 115200 bps, 8N1 |
| LCD ST7735 | SPI1 | driver `lcd.c` do docente |

### Interrupções e FreeRTOS

As ISR que chamam a API `...FromISR` têm prioridade NVIC 12. No Cortex-M3 tem de ser
numericamente ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY` (0xB0, ou seja 11 nos 4 bits do
STM32F1); com prioridade mais urgente, a ISR podia corromper as estruturas do kernel. O `main()`
chama `NVIC_PriorityGroupConfig(NVIC_PriorityGroup_4)`, como recomenda o FreeRTOS para Cortex-M,
para todos os bits serem de preempção.

## Como testar

1. No STM32CubeIDE: *File → Import → Existing Projects into Workspace* e escolher
   `firmware/3SO_FreeRTOS`.
2. Editar `inc/exercicio.h` com o número do exercício, fazer *Clean* + *Build* e programar a placa.
3. Exercícios 1 e 4: terminal série a 115200 bps, 8N1.

Os 6 exercícios foram compilados e linkados com `arm-none-eabi-gcc` (flags do projeto, `-Os`,
newlib-nano) sem avisos, e foi verificado que as ISR do `main.c` substituem os handlers por
omissão na tabela de vetores. **Ainda não foram testados na placa**: os resultados abaixo são o
comportamento esperado, deduzido do código e da documentação do FreeRTOS.

## Mutexes

### 1. Proteger a USART2 com um mutex

No `main_mutex.c` original, as tarefas `Flash1` e `Usart` (ambas de prioridade 1, período de
1 s, acordam no mesmo tick) escrevem na USART2 com `prvSendMessageUSART2`, que envia por
*polling* e demora ≈ 2,1 ms (24 caracteres) e ≈ 3,1 ms (36 caracteres). Com *time slicing*, o
escalonador alterna entre elas a cada tick de 1 ms, e as duas mensagens saem misturadas.

**Solução:** um mutex criado no `main()` com `xSemaphoreCreateMutex()`. Cada tarefa faz
`xSemaphoreTake(xMutexUSART, portMAX_DELAY)` antes do envio e `xSemaphoreGive(xMutexUSART)`
logo a seguir.

**Mecanismo:**

- O mutex é um semáforo binário com dono. Só uma tarefa o pode ter de cada vez, e só essa
  tarefa o deve libertar. Uma tarefa que encontra o mutex ocupado passa a *Blocked* (não gasta
  CPU) e é acordada quando ele é libertado.
- Ao contrário do semáforo binário, o mutex do FreeRTOS tem **herança de prioridade**. Se uma
  tarefa de prioridade alta ficar à espera de um mutex na posse de uma de prioridade baixa, esta
  herda temporariamente a prioridade alta, o que limita a inversão de prioridades. Aqui as duas
  tarefas têm a mesma prioridade, por isso a herança não chega a atuar.
- Os mutexes não podem ser usados em ISR (não há dono numa interrupção e uma ISR não pode
  bloquear).
- A secção crítica deve ser curta: só o envio fica protegido, o `vTaskDelayUntil` e o toggle do
  LED ficam de fora.

**Resultado esperado:** cada linha chega inteira ao terminal. Em cada segundo aparecem as duas
mensagens; a ordem entre elas pode variar (depende de qual corre primeiro no tick em que ambas
acordam), mas nunca se misturam. A tarefa do LCD não usa a USART e continua a rodar o cursor.

## Semáforos binários

### 2. Botão por *polling* + semáforo binário

Das tarefas do exercício 1 fica só a do LCD (prioridade 1). Duas tarefas novas, ambas com
prioridade 2:

- `Botao`: `while (GPIO_ReadInputDataBit(GPIOA, GPIO_Pin_1) == SET);` seguido de
  `xSemaphoreGive(xSemaphoreSignal)`, exatamente como no enunciado;
- `Led`: `xSemaphoreTake(xSemaphoreSignal, portMAX_DELAY)` e muda o estado do LED PB1.

O semáforo é criado com `xSemaphoreCreateBinary()`, que o cria vazio: o primeiro Take bloqueia.

**O funcionamento não é o correto:**

- **A tarefa do LCD deixa de correr.** O cursor fica parado. A tarefa `Botao` nunca bloqueia: o
  ciclo `while` é espera ativa e, enquanto o botão não é pressionado, ocupa o CPU a 100 %. Como
  tem prioridade 2, a tarefa do LCD (prioridade 1) e a IDLE nunca são escolhidas pelo
  escalonador: é a *starvation* vista na prática 1.
- **O LED muda várias vezes por cada pressão.** A tarefa não espera que o botão seja largado:
  enquanto está pressionado, o `while` termina logo e volta a fazer `Give`. A `Led` tem a mesma
  prioridade, por isso o `Give` não a põe a correr de imediato (só se troca de tarefa para uma de
  prioridade superior); ela corre no tick seguinte, por *time slicing*, tira o semáforo e muda o
  LED, e o ciclo repete-se. Durante uma pressão de, por exemplo, 200 ms, o LED muda dezenas de
  vezes, e o estado final é imprevisível. Os ressaltos mecânicos do botão agravam isto.
- A tarefa `Led`, enquanto espera, fica corretamente *Blocked*: o problema está todo no
  *polling* da outra tarefa.

### 3. Semáforo binário libertado pela interrupção EXTI1

A tarefa de *polling* desaparece. PA1 é ligado à linha EXTI1 (`GPIO_EXTILineConfig`) com
interrupção no flanco descendente (botão pressionado), e a ISR `EXTI1_IRQHandler` faz
`xSemaphoreGiveFromISR(xSemaphoreSignal, &xHigherPriorityTaskWoken)`, limpa a flag pendente e
termina com `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`.

**Resultado esperado:** o LED PB1 muda uma vez por cada pressão, e o cursor do LCD volta a rodar.
Agora nenhuma tarefa faz espera ativa: a `Led` está *Blocked* no semáforo até haver uma
interrupção, e o CPU fica livre para o LCD e a IDLE.

Pormenores do mecanismo:

- Numa ISR usa-se sempre a versão `...FromISR`, que nunca bloqueia.
- `xHigherPriorityTaskWoken` fica a `pdTRUE` se o `Give` acordar uma tarefa de prioridade
  superior à que foi interrompida. Neste caso (`Led` com prioridade 2, interrompe-se
  normalmente o LCD ou a IDLE), o `portYIELD_FROM_ISR` faz a troca de contexto logo à saída da
  ISR, e a tarefa corre de imediato em vez de esperar pelo tick seguinte. É o padrão de
  *deferred interrupt processing*: a ISR faz o mínimo e o trabalho passa para uma tarefa.
- Diferenças em relação ao exemplo do enunciado: a variável `xHigherPriorityTaskWoken` é local e
  inicializada a `pdFALSE` em cada interrupção (a API só a põe a `pdTRUE`, nunca a limpa, por
  isso uma variável `static` podia ficar presa a `pdTRUE`). Em vez de `taskYIELD()` usa-se
  `portYIELD_FROM_ISR()`, que é a forma documentada; nesta port do Cortex-M3 as duas fazem o
  mesmo (pedem o PendSV).
- **Debounce:** o filtro RC da placa (100 Ω × 100 nF ≈ 10 µs) é curto demais para os ressaltos
  do botão, que podem gerar vários flancos por pressão. A ISR ignora flancos a menos de 50 ms do
  último evento aceite (`xTaskGetTickCountFromISR()`).

### 4. LED também muda a cada carácter recebido na USART2

Mantém-se o exercício 3 e ativa-se a interrupção de receção da USART2
(`USART_ITConfig(USART2, USART_IT_RXNE, ENABLE)` + `USART2_IRQn` no NVIC com prioridade 12). A
ISR `USART2_IRQHandler` lê o dado (o que limpa a flag RXNE) e liberta **o mesmo semáforo
binário**. A tarefa `Led` não muda: não precisa de saber se o evento veio do botão ou da
USART2.

**Resultado esperado:** cada tecla enviada pelo terminal muda o LED, e o botão continua a
funcionar. Notas:

- Muitos terminais enviam `\r\n` ao carregar em Enter: são dois caracteres, duas mudanças de
  estado, e o LED parece não ter mudado.
- Um semáforo binário só guarda um evento. Se chegarem dois eventos antes de a `Led` correr
  (por exemplo, botão e carácter quase ao mesmo tempo), um perde-se. Na prática isto é raro:
  graças ao `portYIELD_FROM_ISR`, a `Led` corre microssegundos depois de cada ISR, e a 115200 bps
  os caracteres chegam com ≈ 87 µs de intervalo. Para contar todos os eventos sem perdas usava-se
  um semáforo de contagem ou uma fila.

## Semáforos de contagem

### 5. Sistema de contagem de eventos

Objetos do kernel:

| Objeto | Criado com | Função |
|---|---|---|
| `xSemaphoreSignal` | `xSemaphoreCreateBinary()` | sinal da ISR do botão para a tarefa `Eventos` |
| `xSemaphoreCount` | `xSemaphoreCreateCounting(10, 0)` | número de eventos pendentes, de 0 a 10 |
| `xMutexLED` | `xSemaphoreCreateMutex()` | protege o LED RGB, escrito pelas duas tarefas |

Tarefas (ambas com prioridade 2):

- `Eventos`: espera pelo semáforo binário (libertado pela `EXTI1_IRQHandler`, com o mesmo
  debounce do exercício 3), faz `xSemaphoreGive(xSemaphoreCount)` e atualiza o LED RGB. Com 10
  eventos pendentes o `Give` falha sem bloquear e o evento é descartado.
- `Processa`: `xSemaphoreTake(xSemaphoreCount, portMAX_DELAY)` (bloqueia se não houver
  eventos), atualiza o LED RGB e simula o processamento com `vTaskDelay(10 s)`; depois repete.

O LED RGB é atualizado por `prvUpdateRGB()`: com o mutex na posse, lê `uxSemaphoreGetCount()` e
acende o verde se a contagem for menor que 10 (há espaço para novos eventos) ou o vermelho se
for 10. O mutex é necessário porque as duas tarefas escrevem nos mesmos pinos: sem ele, uma podia
ler a contagem, ser interrompida pela outra e escrever depois um estado já desatualizado, ou
deixar os dois LED acesos ao mesmo tempo.

**Resultado esperado:**

1. No arranque não há eventos: LED verde.
2. A primeira pressão acorda logo a `Processa`, que estava bloqueada à espera, e esta tira o
   evento: a contagem volta a 0 e o LED fica verde durante os 10 s de processamento.
3. Pressões seguintes acumulam-se. Ao fim de 10 eventos pendentes o LED passa a vermelho e mais
   pressões são ignoradas.
4. A cada 10 s a `Processa` retira um evento: a contagem desce para 9 e o LED volta a verde até
   à próxima pressão.

Aqui o semáforo de contagem funciona como contador de eventos (começa a 0, `Give` = chegou um
evento, `Take` = um evento foi tratado) e o `uxMaxCount = 10` é a capacidade do sistema.

## API FreeRTOS

### 6. Estado do semáforo de contagem no LCD

À aplicação do exercício 5 junta-se a tarefa `LcdCount` (prioridade 1, abaixo das outras duas)
que, a cada 100 ms (`vTaskDelayUntil`), lê `uxSemaphoreGetCount(xSemaphoreCount)` e mostra:

- `Eventos: n/10`;
- `Livre` (verde) ou `Cheio` (vermelho);
- uma barra de 10 casas, com tantas casas preenchidas quantos os eventos pendentes.

**Resultado esperado:** o LCD acompanha o LED RGB. Cada pressão aumenta a contagem, e a cada
10 s diminui uma unidade. `uxSemaphoreGetCount()` devolve o valor naquele instante (é
`uxQueueMessagesWaiting()` sobre o semáforo): serve para mostrar o estado, não para decidir
operações. Para isso usa-se o resultado do próprio `Take`/`Give`.

## Origem do código

O projeto base (`3SO_FreeRTOS`, `main_mutex.c`, configuração da placa, driver do LCD e funções
da USART) foi fornecido pelo docente de SOTER. O kernel FreeRTOS (licença MIT), a ST Standard
Peripheral Library e o CMSIS mantêm as licenças e avisos originais e estão em
`.clang-format-ignore` para não serem reformatados. O trabalho desta prática está em
`src/main.c`, `inc/exercicio.h` e nas pequenas alterações a `inc/FreeRTOSConfig.h` e
`src/stm32f10x_it.c`. A pinagem do LED RGB e do botão vem do esquema da placa 3S0 rev. 1.2. Os
enunciados em PDF não estão incluídos.
