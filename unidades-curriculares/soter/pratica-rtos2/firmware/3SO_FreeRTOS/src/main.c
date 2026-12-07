/**
 ******************************************************************************
 * @file    main.c
 * @author  Francisco (base: main_mutex.c, 3S0 FreeRTOS - SOTER)
 * @brief   SOTER - Pratica RTOS 2: Mutex/semaforos
 *
 *  O exercicio a compilar escolhe-se em inc/exercicio.h (EXERCICIO 1..6).
 *
 *   1 - main_mutex.c (LCD + Flash1 + Usart) com a USART2 protegida por um mutex
 *   2 - so a tarefa do LCD + duas tarefas de prioridade 2: uma faz polling do botao PA1 e
 *       liberta um semaforo binario; a outra espera pelo semaforo e muda o LED PB1
 *   3 - igual ao 2, mas o semaforo e libertado pela interrupcao externa EXTI1 (PA1)
 *   4 - igual ao 3 + o LED tambem muda quando chega um caracter a USART2 (interrupcao RXNE)
 *   5 - contagem de eventos: semaforo de contagem (max. 10), botao por EXTI1 + semaforo
 *       binario, processamento de um evento a cada 10 s, LED RGB verde/vermelho com mutex
 *   6 - igual ao 5 + tarefa que mostra uxSemaphoreGetCount() no LCD a cada 100 ms
 *
 *  Hardware (placa 3S0 1.2): LEDs PB0/PB1 ativos a 1; LED RGB de anodo comum (ativo a 0):
 *  vermelho PB6, verde PB7, azul PB8; botao SW5 em PA1 (pull-up, pressionado = 0).
 ******************************************************************************
 */

/* Standard includes. */
#include <stdint.h>
#include <stdio.h>
#include <string.h>

/* Scheduler includes. */
#include "FreeRTOS.h"
#include "semphr.h"
#include "task.h"

/* Hardware */
#include "lcd.h"
#include "stm32f10x.h"

/* Escolha do exercicio */
#include "exercicio.h"

#if (EXERCICIO < 1) || (EXERCICIO > 6)
#error "EXERCICIO tem de estar entre 1 e 6 (ver inc/exercicio.h)"
#endif

/*------------------------------- Parametros ---------------------------------*/

/* Prioridades: a tarefa do LCD e a menos prioritaria; as tarefas novas (ex. 2-6) ficam acima. */
#define mainLCD_TASK_PRIORITY (tskIDLE_PRIORITY + 1)
#define mainFLASH_TASK_PRIORITY (tskIDLE_PRIORITY + 1)
#define mainUSART_TASK_PRIORITY (tskIDLE_PRIORITY + 1)
#define mainSIGNAL_TASK_PRIORITY (tskIDLE_PRIORITY + 2)

/* Periodos (main_mutex.c). */
#define mainFLASH_DELAY ((TickType_t)1000 / portTICK_PERIOD_MS)
#define mainLCD_DELAY ((TickType_t)250 / portTICK_PERIOD_MS)
#define mainUSART_DELAY ((TickType_t)1000 / portTICK_PERIOD_MS)

/* Ex. 5/6: capacidade do sistema, tempo de processamento e refrescamento do LCD. */
#define mainMAX_EVENTS 10
#define mainPROCESS_DELAY ((TickType_t)10000 / portTICK_PERIOD_MS)
#define mainLCD_COUNT_DELAY ((TickType_t)100 / portTICK_PERIOD_MS)

/* Ex. 3-6: eventos do botao mais proximos do que isto sao ressaltos mecanicos e sao
   ignorados na ISR (o filtro RC da placa e de apenas ~10 us). */
#define mainDEBOUNCE_TICKS ((TickType_t)50 / portTICK_PERIOD_MS)

/* Prioridade NVIC das interrupcoes que usam a API ...FromISR. Tem de ser numericamente
   >= configMAX_SYSCALL_INTERRUPT_PRIORITY (0xB0 -> 11 nos 4 bits do STM32F1). */
#define mainISR_NVIC_PRIORITY 12

/* Tarefas que usam snprintf precisam de mais stack. */
#define mainBIG_STACK_SIZE (configMINIMAL_STACK_SIZE * 2)

/* LED RGB: anodo comum ligado a 3V3, o LED acende com o pino a 0. */
#define mainRGB_RED GPIO_Pin_6
#define mainRGB_GREEN GPIO_Pin_7
#define mainRGB_BLUE GPIO_Pin_8

/*------------------------------ Prototipos ----------------------------------*/

static void prvSetupRCC(void);
static void prvSetupGPIO(void);
static void prvSetupUSART2(void);
static void prvSendMessageUSART2(char *message) __attribute__((unused));
static void prvToggleLED(uint16_t GPIO_Pin) __attribute__((unused));

#if EXERCICIO <= 4
static void prvLcdTask(void *pvParameters);
#endif
#if EXERCICIO == 1
static void prvFlashTask1(void *pvParameters);
static void prvUsartTask(void *pvParameters);
#endif
#if EXERCICIO == 2
static void prvButtonPollTask(void *pvParameters);
#endif
#if (EXERCICIO >= 2) && (EXERCICIO <= 4)
static void prvLedTask(void *pvParameters);
#endif
#if EXERCICIO >= 3
static void prvSetupEXTI1(void);
#endif
#if EXERCICIO == 4
static void prvSetupUSART2RxInterrupt(void);
#endif
#if EXERCICIO >= 5
static void prvEventTask(void *pvParameters);
static void prvProcessTask(void *pvParameters);
static void prvUpdateRGB(void);
#endif
#if EXERCICIO == 6
static void prvLcdCountTask(void *pvParameters);
#endif

/*------------------------ Handles e objetos do kernel -----------------------*/

TaskHandle_t HandleTask1 = NULL;
TaskHandle_t HandleTask2 = NULL;
TaskHandle_t HandleTask3 = NULL;

#if EXERCICIO == 1
/* Mutex que protege a USART2 (recurso partilhado pelas tarefas Flash1 e Usart). */
static SemaphoreHandle_t xMutexUSART = NULL;
#endif

#if EXERCICIO >= 2
/* Semaforo binario: sinal "botao pressionado" (ex. 4: tambem "caracter recebido"). */
static SemaphoreHandle_t xSemaphoreSignal = NULL;
#endif

#if EXERCICIO >= 3
/* Instante do ultimo evento aceite do botao (debounce na ISR). */
static volatile TickType_t xLastButtonTick = 0;
#endif

#if EXERCICIO >= 5
/* Semaforo de contagem: numero de eventos pendentes (0..10). */
static SemaphoreHandle_t xSemaphoreCount = NULL;
/* Mutex que protege o LED RGB, acedido pelas duas tarefas. */
static SemaphoreHandle_t xMutexLED = NULL;
#endif

/*-----------------------------------------------------------*/

int main(void) {
    /* Setup the hardware, RCC, GPIO, etc... */
    prvSetupRCC();
    prvSetupGPIO();
    prvSetupUSART2();

    /* Todos os bits de prioridade NVIC como preempcao (recomendado pelo FreeRTOS em Cortex-M). */
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_4);

    /* Objetos do kernel criados antes das tarefas e das interrupcoes que os usam. */
#if EXERCICIO == 1
    xMutexUSART = xSemaphoreCreateMutex();
#endif
#if EXERCICIO >= 2
    /* Um semaforo binario e criado "vazio": o primeiro Take bloqueia ate haver um Give. */
    xSemaphoreSignal = xSemaphoreCreateBinary();
#endif
#if EXERCICIO >= 5
    /* Maximo 10 eventos, comeca com 0 eventos pendentes. */
    xSemaphoreCount = xSemaphoreCreateCounting(mainMAX_EVENTS, 0);
    xMutexLED = xSemaphoreCreateMutex();
#endif

#if EXERCICIO >= 3
    prvSetupEXTI1();
#endif
#if EXERCICIO == 4
    prvSetupUSART2RxInterrupt();
#endif

    /* Create the tasks */
#if EXERCICIO <= 4
    xTaskCreate(prvLcdTask, "Lcd", configMINIMAL_STACK_SIZE, NULL, mainLCD_TASK_PRIORITY,
                &HandleTask1);
#endif

#if EXERCICIO == 1
    xTaskCreate(prvFlashTask1, "Flash1", configMINIMAL_STACK_SIZE, NULL, mainFLASH_TASK_PRIORITY,
                &HandleTask2);
    xTaskCreate(prvUsartTask, "Usart", configMINIMAL_STACK_SIZE, NULL, mainUSART_TASK_PRIORITY,
                &HandleTask3);
#endif

#if EXERCICIO == 2
    /* Ex. 2: as tarefas Flash1 e Usart do exercicio 1 deixam de ser criadas. */
    xTaskCreate(prvButtonPollTask, "Botao", configMINIMAL_STACK_SIZE, NULL,
                mainSIGNAL_TASK_PRIORITY, &HandleTask2);
#endif

#if (EXERCICIO >= 2) && (EXERCICIO <= 4)
    xTaskCreate(prvLedTask, "Led", configMINIMAL_STACK_SIZE, NULL, mainSIGNAL_TASK_PRIORITY,
                &HandleTask3);
#endif

#if EXERCICIO >= 5
    xTaskCreate(prvEventTask, "Eventos", configMINIMAL_STACK_SIZE, NULL, mainSIGNAL_TASK_PRIORITY,
                &HandleTask2);
    xTaskCreate(prvProcessTask, "Processa", configMINIMAL_STACK_SIZE, NULL,
                mainSIGNAL_TASK_PRIORITY, &HandleTask3);
#endif

#if EXERCICIO == 6
    xTaskCreate(prvLcdCountTask, "LcdCount", mainBIG_STACK_SIZE, NULL, mainLCD_TASK_PRIORITY,
                &HandleTask1);
#endif

    /* Start the scheduler. */
    vTaskStartScheduler();

    /* Will only get here if there was not enough heap space to create the idle task. */
    return 0;
}
/*-----------------------------------------------------------*/

static void prvToggleLED(uint16_t GPIO_Pin) {
    GPIO_WriteBit(GPIOB, GPIO_Pin, (BitAction)(1 - GPIO_ReadOutputDataBit(GPIOB, GPIO_Pin)));
}
/*-----------------------------------------------------------*/

/*========================== Exercicio 1: mutex ==============================*/

#if EXERCICIO == 1
/* Muda o LED PB0 a cada 1 s e avisa pela USART2.
   O envio fica entre Take e Give do mutex: so uma tarefa de cada vez escreve na USART2. */
static void prvFlashTask1(void *pvParameters) {
    TickType_t xLastExecutionTime;

    (void)pvParameters;
    xLastExecutionTime = xTaskGetTickCount();

    for (;;) {
        vTaskDelayUntil(&xLastExecutionTime, mainFLASH_DELAY);
        GPIO_WriteBit(GPIOB, GPIO_Pin_0,
                      (BitAction)(1 - GPIO_ReadOutputDataBit(GPIOB, GPIO_Pin_0)));

        /* Bloqueia (sem gastar CPU) ate a USART2 estar livre. */
        if (xSemaphoreTake(xMutexUSART, portMAX_DELAY) == pdTRUE) {
            prvSendMessageUSART2("The LED was toggled...\r\n");
            xSemaphoreGive(xMutexUSART);
        }
    }
}
/*-----------------------------------------------------------*/

/* Mensagem periodica de 1 em 1 s, tambem protegida pelo mutex. */
static void prvUsartTask(void *pvParameters) {
    TickType_t xLastExecutionTime;

    (void)pvParameters;
    xLastExecutionTime = xTaskGetTickCount();

    for (;;) {
        vTaskDelayUntil(&xLastExecutionTime, mainUSART_DELAY);

        if (xSemaphoreTake(xMutexUSART, portMAX_DELAY) == pdTRUE) {
            prvSendMessageUSART2("This is just a periodic message...\r\n");
            xSemaphoreGive(xMutexUSART);
        }
    }
}
/*-----------------------------------------------------------*/
#endif

#if EXERCICIO <= 4
/* Tarefa de "atividade" no LCD (main_mutex.c): um cursor que roda a cada 250 ms.
   Se o cursor parar, esta tarefa (a de menor prioridade) deixou de correr. */
static void prvLcdTask(void *pvParameters) {
    TickType_t xLastExecutionTime;
    char run_id[] = "-\\|/-\\|/";
    uint8_t running_var = 0;

    (void)pvParameters;
    lcd_init();

    xLastExecutionTime = xTaskGetTickCount();
    for (;;) {
        vTaskDelayUntil(&xLastExecutionTime, mainLCD_DELAY);
        lcd_draw_char(63 - (5 * 4) / 2, 79 - (7 * 4) / 2, run_id[running_var], 0xFFFF, 4);

        running_var++;
        if (running_var == 8) running_var = 0;
    }
}
/*-----------------------------------------------------------*/
#endif

/*===================== Exercicio 2: semaforo binario ========================*/

#if EXERCICIO == 2
/* Faz polling do botao PA1, como pede o enunciado, e liberta o semaforo binario.
   Esta tarefa nunca bloqueia: enquanto espera pelo botao ocupa o CPU e, como tem prioridade
   superior, a tarefa do LCD deixa de correr (starvation). Tambem nao espera que o botao seja
   largado, por isso enquanto esta pressionado volta a sinalizar continuamente. */
static void prvButtonPollTask(void *pvParameters) {
    (void)pvParameters;

    for (;;) {
        /* Espera que o botao seja pressionado (nivel 0). */
        while (GPIO_ReadInputDataBit(GPIOA, GPIO_Pin_1) == SET);

        xSemaphoreGive(xSemaphoreSignal);
    }
}
/*-----------------------------------------------------------*/
#endif

#if (EXERCICIO >= 2) && (EXERCICIO <= 4)
/* Fica bloqueada no semaforo binario e muda o LED PB1 cada vez que ele e libertado
   (pela tarefa de polling no ex. 2, pelas ISR nos ex. 3 e 4). */
static void prvLedTask(void *pvParameters) {
    (void)pvParameters;

    for (;;) {
        if (xSemaphoreTake(xSemaphoreSignal, portMAX_DELAY) == pdTRUE) {
            prvToggleLED(GPIO_Pin_1);
        }
    }
}
/*-----------------------------------------------------------*/
#endif

/*================= Exercicios 3 e 4: semaforos com interrupcoes =============*/

#if EXERCICIO >= 3
/* PA1 -> linha EXTI1, interrupcao no flanco descendente (botao pressionado). */
static void prvSetupEXTI1(void) {
    EXTI_InitTypeDef EXTI_InitStructure;
    NVIC_InitTypeDef NVIC_InitStructure;

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO, ENABLE);
    GPIO_EXTILineConfig(GPIO_PortSourceGPIOA, GPIO_PinSource1);

    EXTI_InitStructure.EXTI_Line = EXTI_Line1;
    EXTI_InitStructure.EXTI_Mode = EXTI_Mode_Interrupt;
    EXTI_InitStructure.EXTI_Trigger = EXTI_Trigger_Falling;
    EXTI_InitStructure.EXTI_LineCmd = ENABLE;
    EXTI_Init(&EXTI_InitStructure);
    EXTI_ClearITPendingBit(EXTI_Line1);

    NVIC_InitStructure.NVIC_IRQChannel = EXTI1_IRQn;
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = mainISR_NVIC_PRIORITY;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 0;
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&NVIC_InitStructure);
}
/*-----------------------------------------------------------*/

/* ISR do botao: liberta o semaforo binario.
   Nota: o exemplo do enunciado usa uma variavel static e taskYIELD(). Aqui a variavel e local
   e inicializada a pdFALSE em cada interrupcao (a API so a poe a pdTRUE, nunca a limpa), e usa-se
   portYIELD_FROM_ISR, que nesta port do Cortex-M3 faz o mesmo que taskYIELD (pede o PendSV). */
void EXTI1_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    TickType_t xNow;

    if (EXTI_GetITStatus(EXTI_Line1) != RESET) {
        EXTI_ClearITPendingBit(EXTI_Line1);

        /* Debounce: ignora flancos a menos de 50 ms do ultimo evento aceite. */
        xNow = xTaskGetTickCountFromISR();
        if ((TickType_t)(xNow - xLastButtonTick) >= mainDEBOUNCE_TICKS) {
            xLastButtonTick = xNow;
            xSemaphoreGiveFromISR(xSemaphoreSignal, &xHigherPriorityTaskWoken);
        }
    }

    /* Se a tarefa acordada tiver prioridade superior a interrompida, muda de contexto ja a
       saida da ISR, em vez de esperar pelo proximo tick. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
/*-----------------------------------------------------------*/
#endif

#if EXERCICIO == 4
/* Ativa a interrupcao de rececao (RXNE) da USART2. */
static void prvSetupUSART2RxInterrupt(void) {
    NVIC_InitTypeDef NVIC_InitStructure;

    USART_ITConfig(USART2, USART_IT_RXNE, ENABLE);

    NVIC_InitStructure.NVIC_IRQChannel = USART2_IRQn;
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = mainISR_NVIC_PRIORITY;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 0;
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&NVIC_InitStructure);
}
/*-----------------------------------------------------------*/

/* ISR da USART2: cada caracter recebido liberta o mesmo semaforo binario que o botao, por isso
   a tarefa do LED nao precisa de saber de onde veio o evento. */
void USART2_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (USART_GetITStatus(USART2, USART_IT_RXNE) != RESET) {
        /* Ler o dado limpa a flag RXNE (o valor do caracter nao interessa aqui). */
        (void)USART_ReceiveData(USART2);
        xSemaphoreGiveFromISR(xSemaphoreSignal, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
/*-----------------------------------------------------------*/
#endif

/*================== Exercicios 5 e 6: semaforo de contagem ==================*/

#if EXERCICIO >= 5
/* Acende verde se ainda ha espaco para eventos (contagem < 10), senao vermelho.
   O LED RGB e escrito pelas duas tarefas, por isso o acesso e protegido pelo mutex: a leitura
   da contagem e a escrita dos dois pinos ficam atomicas em relacao a outra tarefa. */
static void prvUpdateRGB(void) {
    if (xSemaphoreTake(xMutexLED, portMAX_DELAY) == pdTRUE) {
        if (uxSemaphoreGetCount(xSemaphoreCount) < mainMAX_EVENTS) {
            GPIO_SetBits(GPIOB, mainRGB_RED);     /* vermelho apagado */
            GPIO_ResetBits(GPIOB, mainRGB_GREEN); /* verde aceso */
        } else {
            GPIO_SetBits(GPIOB, mainRGB_GREEN);
            GPIO_ResetBits(GPIOB, mainRGB_RED);
        }
        xSemaphoreGive(xMutexLED);
    }
}
/*-----------------------------------------------------------*/

/* Tarefa que regista eventos: espera pelo sinal do botao (semaforo binario libertado pela
   EXTI1) e incrementa o semaforo de contagem. Com 10 eventos pendentes o Give falha (nao
   bloqueia) e o evento e descartado. */
static void prvEventTask(void *pvParameters) {
    (void)pvParameters;

    prvUpdateRGB(); /* estado inicial: 0 eventos -> verde */

    for (;;) {
        if (xSemaphoreTake(xSemaphoreSignal, portMAX_DELAY) == pdTRUE) {
            (void)xSemaphoreGive(xSemaphoreCount); /* pdFALSE se ja estiver em 10 */
            prvUpdateRGB();
        }
    }
}
/*-----------------------------------------------------------*/

/* Tarefa que processa eventos: retira um evento (bloqueia se nao houver nenhum) e demora
   10 s a processa-lo (simulado com vTaskDelay). */
static void prvProcessTask(void *pvParameters) {
    (void)pvParameters;

    for (;;) {
        if (xSemaphoreTake(xSemaphoreCount, portMAX_DELAY) == pdTRUE) {
            prvUpdateRGB(); /* libertou-se um lugar -> verde */
            vTaskDelay(mainPROCESS_DELAY);
        }
    }
}
/*-----------------------------------------------------------*/
#endif

#if EXERCICIO == 6
/* Mostra no LCD, a cada 100 ms, o valor atual do semaforo de contagem. */
static void prvLcdCountTask(void *pvParameters) {
    TickType_t xLastExecutionTime;
    char buffer[24];
    UBaseType_t uxCount;
    const uint8_t xBar = 4, yBar = 60, wSlot = 12;

    (void)pvParameters;
    lcd_init();
    set_background_color(color_black);
    lcd_draw_fillrect(0, 0, LCD_WIDTH, LCD_HEIGHT, color_black);
    lcd_draw_string(4, 4, (unsigned char *)"Semaforo de contagem", color_yellow, 1);

    xLastExecutionTime = xTaskGetTickCount();
    for (;;) {
        vTaskDelayUntil(&xLastExecutionTime, mainLCD_COUNT_DELAY);

        uxCount = uxSemaphoreGetCount(xSemaphoreCount);

        snprintf(buffer, sizeof(buffer), "Eventos: %2lu/%d", (unsigned long)uxCount,
                 mainMAX_EVENTS);
        lcd_draw_string(4, 24, (unsigned char *)buffer, color_white, 1);
        lcd_draw_string(4, 40,
                        (unsigned char *)(uxCount < mainMAX_EVENTS ? "Livre   " : "Cheio   "),
                        uxCount < mainMAX_EVENTS ? color_green : color_red, 1);

        /* Barra com 10 casas: preenchidas = eventos pendentes. */
        for (UBaseType_t i = 0; i < mainMAX_EVENTS; i++) {
            lcd_draw_fillrect(xBar + i * wSlot, yBar, wSlot - 2, 12,
                              i < uxCount ? color_white : color_grey);
        }
    }
}
/*-----------------------------------------------------------*/
#endif

/*============================ Configuracao HW ===============================*/

static void prvSetupRCC(void) {
    /* RCC configuration - 72 MHz */
    ErrorStatus HSEStartUpStatus;

    RCC_DeInit();
    /*Enable the HSE*/
    RCC_HSEConfig(RCC_HSE_ON);
    /* Wait untill HSE is ready or time out */
    HSEStartUpStatus = RCC_WaitForHSEStartUp();
    if (HSEStartUpStatus == SUCCESS) {
        /* Enable The Prefetch Buffer */
        FLASH_PrefetchBufferCmd(FLASH_PrefetchBuffer_Enable);
        /* 72 MHZ - 2 wait states */
        FLASH_SetLatency(FLASH_Latency_2);

        /* No division HCLK = SYSCLK */
        RCC_HCLKConfig(RCC_SYSCLK_Div1);
        /* PCLK1 = HCLK/2 (36MHz) */
        RCC_PCLK1Config(RCC_HCLK_Div2);
        /* PCLK2 = HCLK (72MHz)*/
        RCC_PCLK2Config(RCC_HCLK_Div1);

        /* Use PLL with HSE=12MHz */
        RCC_PLLConfig(RCC_PLLSource_HSE_Div1, RCC_PLLMul_6);
        /* Enable the PLL */
        RCC_PLLCmd(ENABLE);
        /* Wait for PLL ready */
        while (RCC_GetFlagStatus(RCC_FLAG_PLLRDY) == RESET);

        /* Select the PLL as system clock source */
        RCC_SYSCLKConfig(RCC_SYSCLKSource_PLLCLK);
        /* Wait until PLL is used as system clock */
        while (RCC_GetSYSCLKSource() != 0x08);
    } else {
        while (1);
    }
}
/*-----------------------------------------------------------*/

static void prvSetupGPIO(void) {
    GPIO_InitTypeDef GPIO_InitStructure;

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA | RCC_APB2Periph_GPIOB, ENABLE);

    /* LED RGB apagado antes de configurar os pinos como saida (ativo a 0). */
    GPIO_SetBits(GPIOB, mainRGB_RED | mainRGB_GREEN | mainRGB_BLUE);

    /* PB0, PB1 (LEDs) e PB6/PB7/PB8 (LED RGB) como saidas push-pull. */
    GPIO_InitStructure.GPIO_Pin =
        GPIO_Pin_0 | GPIO_Pin_1 | mainRGB_RED | mainRGB_GREEN | mainRGB_BLUE;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOB, &GPIO_InitStructure);

    /* PA1 (botao SW5) como entrada com pull-up: o botao liga o pino a GND. */
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_1;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;
    GPIO_Init(GPIOA, &GPIO_InitStructure);
}
/*-----------------------------------------------------------*/

static void prvSetupUSART2(void) {
    USART_InitTypeDef USART_InitStructure;
    GPIO_InitTypeDef GPIO_InitStructure;

    /* USART2 is configured as follow:
        - BaudRate = 115200 baud
        - Word Length = 8 Bits
        - 1 Stop Bit
        - No parity
        - Hardware flow control disabled (RTS and CTS signals)
        - Receive and transmit enabled */

    /* Enable GPIOA clock */
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

    /* USART Periph clock enable */
    RCC_APB1PeriphClockCmd(RCC_APB1Periph_USART2, ENABLE);

    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_2;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &GPIO_InitStructure);

    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_3;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IN_FLOATING;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &GPIO_InitStructure);

    USART_InitStructure.USART_BaudRate = 115200;
    USART_InitStructure.USART_WordLength = USART_WordLength_8b;
    USART_InitStructure.USART_StopBits = USART_StopBits_1;
    USART_InitStructure.USART_Parity = USART_Parity_No;
    USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
    USART_InitStructure.USART_Mode = USART_Mode_Tx | USART_Mode_Rx;

    /* Configure the USART2 */
    USART_Init(USART2, &USART_InitStructure);
    /* Enable the USART2 */
    USART_Cmd(USART2, ENABLE);
}
/*-----------------------------------------------------------*/

/* Envio bloqueante por polling da flag TXE. Nao e reentrante: duas tarefas a usa-la ao mesmo
   tempo misturam os caracteres, dai o mutex do exercicio 1. */
static void prvSendMessageUSART2(char *message) {
    uint16_t cont_aux = 0;
    uint16_t len = strlen(message);

    while (cont_aux != len) {
        USART_SendData(USART2, (uint8_t)message[cont_aux]);
        while (USART_GetFlagStatus(USART2, USART_FLAG_TXE) == RESET) {
        }
        cont_aux++;
    }
}
/*-----------------------------------------------------------*/
