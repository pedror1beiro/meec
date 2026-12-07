/**
 ******************************************************************************
 * @file    main.c
 * @author  Francisco (base: 3S0 FreeRTOS nnd@isep.ipp.pt)
 * @brief   SOTER - Pratica RTOS 1: Gestao de tarefas com FreeRTOS
 *
 *  O exercicio a compilar escolhe-se em inc/exercicio.h (EXERCICIO 1..12).
 *  Cada exercicio parte do anterior, tal como pede o enunciado:
 *
 *   1  - projeto exemplo (LED PB0 a piscar a 0,5 Hz)
 *   2  - + tarefa 2: LED PB1 a piscar a 0,5 Hz
 *   3  - + tarefa 3: suspende/retoma a tarefa 1 de 10 em 10 s
 *   4  - (sem tarefa 3) ciclo for "gasta CPU" na tarefa 1, com vTaskDelay
 *   5  - igual ao 4 mas com vTaskDelayUntil nas tarefas 1 e 2
 *   6  - tarefas 1 e 2 a cada 10 ms, cada uma envia uma mensagem pela USART2
 *   7  - tarefa 2 com prioridade superior a tarefa 1
 *   8  - igual ao 7, escalonador nao preemptivo (FreeRTOSConfig.h)
 *   9  - igual ao 7 + tarefa de prioridade maxima com ciclo infinito
 *   10 - tarefa LCD: tick count e n.o de tarefas a cada 500 ms + LED PB0
 *   11 - igual ao 10 + nome e prioridade das tarefas no LCD
 *   12 - flash (PB0) + task2 (tick no LCD) + task3 (vTaskList pela USART2)
 ******************************************************************************
 */

/* Standard includes. */
#include <stdint.h>
#include <stdio.h>
#include <string.h>

/* Scheduler includes. */
#include "FreeRTOS.h"
#include "task.h"

/* Hardware */
#include "lcd.h"
#include "stm32f10x.h"

/* Escolha do exercicio */
#include "exercicio.h"

#if (EXERCICIO < 1) || (EXERCICIO > 12)
#error "EXERCICIO tem de estar entre 1 e 12 (ver inc/exercicio.h)"
#endif

/*------------------------- Parametros por exercicio -------------------------*/

/* Nota: o enunciado usa portTICK_RATE_MS; no FreeRTOS 10.x o nome atual e portTICK_PERIOD_MS
   (o antigo so existe como alias de compatibilidade). Com tick de 1 kHz ambos valem 1. */

/* Periodo das tarefas 1 e 2: 1000 ms nos exercicios 1-5, 10 ms nos 6-9. */
#if EXERCICIO <= 5
#define mainTASK_PERIOD_MS 1000
#else
#define mainTASK_PERIOD_MS 10
#endif
#define mainTASK_PERIOD ((TickType_t)mainTASK_PERIOD_MS / portTICK_PERIOD_MS)

/* LED de debug a 0,5 Hz (muda de estado a cada 1 s) nos exercicios 10-12. */
#define mainFLASH_PERIOD ((TickType_t)1000 / portTICK_PERIOD_MS)

/* Periodo de atualizacao do LCD (exercicios 10-12). */
#define mainLCD_PERIOD ((TickType_t)500 / portTICK_PERIOD_MS)

/* Periodo de envio da lista de tarefas (exercicio 12). */
#define mainLIST_PERIOD ((TickType_t)2000 / portTICK_PERIOD_MS)

/* Prioridades: a partir do exercicio 7 a tarefa 2 tem prioridade superior. */
#define mainTASK1_PRIORITY (tskIDLE_PRIORITY + 1)
#if (EXERCICIO >= 7) && (EXERCICIO <= 9)
#define mainTASK2_PRIORITY (tskIDLE_PRIORITY + 2)
#else
#define mainTASK2_PRIORITY (tskIDLE_PRIORITY + 1)
#endif
#define mainTASK3_PRIORITY (tskIDLE_PRIORITY + 1)
#define mainSTARVE_PRIORITY (tskIDLE_PRIORITY + 3) /* > todas as outras */

/* Tarefas que usam snprintf/vTaskList precisam de mais stack (256 palavras = 1 KB). */
#define mainBIG_STACK_SIZE (configMINIMAL_STACK_SIZE * 2)

/* Mensagens enviadas pela USART2. */
#if EXERCICIO == 6
#define mainMSG_TASK1 "Mensagen enviada ao fim de 10 ms.\r\n"
#define mainMSG_TASK2 "O segundo LED mudou de estado agora mesmo.\r\n"
#else
#define mainMSG_TASK1 \
    "Mensagen enviada ao fim de 10 ms a partir de uma tarefa de baixa prioridade.\r\n"
#define mainMSG_TASK2 \
    "O segundo LED mudou de estado agora mesmo a partir de uma tarefa de alta prioridade.\r\n"
#endif

/*------------------------------ Prototipos ----------------------------------*/

/* Configure RCC clock at 72 MHz */
static void prvSetupRCC(void);

/* Configure GPIO (PB0 e PB1). */
static void prvSetupGPIO(void);

/* USART2 configuration. */
static void prvSetupUSART2(void) __attribute__((unused));

/* USART2 send message (bloqueante, por polling da flag TXE). */
static void prvSendMessageUSART2(char *message) __attribute__((unused));

static void prvToggleLED(uint16_t GPIO_Pin);

#if EXERCICIO <= 9
static void prvFlashTask1(void *pvParameters);
#endif
#if (EXERCICIO >= 2) && (EXERCICIO <= 9)
static void prvFlashTask2(void *pvParameters);
#endif
#if EXERCICIO == 3
static void prvSuspendResumeTask(void *pvParameters);
#endif
#if EXERCICIO == 9
static void prvStarvationTask(void *pvParameters);
#endif
#if EXERCICIO >= 10
static void prvFlashTask(void *pvParameters);
static void prvLcdTask(void *pvParameters);
#endif
#if EXERCICIO == 12
static void prvTaskListTask(void *pvParameters);
#endif

/*------------------------------- Handles ------------------------------------*/

TaskHandle_t HandleTask1 = NULL;
TaskHandle_t HandleTask2 = NULL;
TaskHandle_t HandleTask3 = NULL;

/*-----------------------------------------------------------*/

int main(void) {
    /* Setup the hardware, RCC, GPIO, etc... */
    prvSetupRCC();
    prvSetupGPIO();

#if (EXERCICIO >= 6)
    prvSetupUSART2();
#endif

#if (EXERCICIO >= 10)
    /* O LCD e inicializado antes do escalonador (lcd_init usa delays por polling). */
    lcd_init();
    set_background_color(color_black);
    lcd_draw_fillrect(0, 0, LCD_WIDTH, LCD_HEIGHT, color_black);
#endif

    /* Create the tasks */
#if EXERCICIO <= 9
    xTaskCreate(prvFlashTask1, "Flash1", configMINIMAL_STACK_SIZE, NULL, mainTASK1_PRIORITY,
                &HandleTask1);
#endif

#if (EXERCICIO >= 2) && (EXERCICIO <= 9)
    xTaskCreate(prvFlashTask2, "Flash2", configMINIMAL_STACK_SIZE, NULL, mainTASK2_PRIORITY,
                &HandleTask2);
#endif

#if EXERCICIO == 3
    /* Nos exercicios seguintes esta linha deixa de ser compilada ("comentada"). */
    xTaskCreate(prvSuspendResumeTask, "SuspRes", configMINIMAL_STACK_SIZE, NULL, mainTASK3_PRIORITY,
                &HandleTask3);
#endif

#if EXERCICIO == 9
    xTaskCreate(prvStarvationTask, "Starve", configMINIMAL_STACK_SIZE, NULL, mainSTARVE_PRIORITY,
                &HandleTask3);
#endif

#if EXERCICIO >= 10
    xTaskCreate(prvFlashTask, "flash", configMINIMAL_STACK_SIZE, NULL, mainTASK1_PRIORITY,
                &HandleTask1);
#if EXERCICIO == 12
    xTaskCreate(prvLcdTask, "task2", mainBIG_STACK_SIZE, NULL, mainTASK2_PRIORITY, &HandleTask2);
    xTaskCreate(prvTaskListTask, "task3", mainBIG_STACK_SIZE, NULL, mainTASK3_PRIORITY,
                &HandleTask3);
#else
    xTaskCreate(prvLcdTask, "LCD", mainBIG_STACK_SIZE, NULL, mainTASK2_PRIORITY, &HandleTask2);
#endif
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

/*============================ Exercicios 1 a 9 ==============================*/

#if EXERCICIO <= 9
/* Tarefa 1 - LED em PB0.
 *  - ex. 1-3: vTaskDelay (atraso relativo) de 1 s -> LED a 0,5 Hz;
 *  - ex. 4:   + ciclo for depois do toggle: como vTaskDelay conta a partir da chamada, o tempo
 *             do ciclo soma-se ao periodo e o LED 1 vai-se desfasando do LED 2;
 *  - ex. 5:   vTaskDelayUntil (instante absoluto): o ciclo deixa de acumular erro;
 *  - ex. 6-9: periodo de 10 ms e envio de mensagem pela USART2. O LED continua a mudar
 *             de estado (a 10 ms parece sempre aceso). */
static void prvFlashTask1(void *pvParameters) {
#if (EXERCICIO == 4) || (EXERCICIO == 5)
    volatile uint16_t i;
#endif
#if EXERCICIO >= 5
    TickType_t xLastExecutionTime;

    xLastExecutionTime = xTaskGetTickCount();
#endif

    (void)pvParameters;

    for (;;) {
#if EXERCICIO >= 5
        /* Controlo de ciclo com instante absoluto: periodo fixo. */
        vTaskDelayUntil(&xLastExecutionTime, mainTASK_PERIOD);
#else
        /* Controlo de ciclo relativo: bloqueia mainTASK_PERIOD a partir de agora. */
        vTaskDelay(mainTASK_PERIOD);
#endif

        /* Toggle the LED */
        prvToggleLED(GPIO_Pin_0);

#if (EXERCICIO == 4) || (EXERCICIO == 5)
        /* Ciclo apenas para gastar tempo de CPU. */
        for (i = 0; i < 65535; i++) {
        }
#endif

#if EXERCICIO >= 6
        /* A USART e partilhada sem mutex: com preempcao/time slicing (ex. 6 e 7) as mensagens
           das duas tarefas podem aparecer misturadas; no ex. 8 (cooperativo) saem inteiras. */
        prvSendMessageUSART2(mainMSG_TASK1);
#endif
    }
}
/*-----------------------------------------------------------*/
#endif

#if (EXERCICIO >= 2) && (EXERCICIO <= 9)
/* Tarefa 2 - LED em PB1 a 0,5 Hz (ex. 2-5) ou a cada 10 ms com mensagem (ex. 6-9).
   Nos ex. 7-9 tem prioridade 2 (> tarefa 1): preempta a tarefa 1 quando acorda. */
static void prvFlashTask2(void *pvParameters) {
#if EXERCICIO >= 5
    TickType_t xLastExecutionTime;

    xLastExecutionTime = xTaskGetTickCount();
#endif

    (void)pvParameters;

    for (;;) {
#if EXERCICIO >= 5
        vTaskDelayUntil(&xLastExecutionTime, mainTASK_PERIOD);
#else
        vTaskDelay(mainTASK_PERIOD);
#endif

        /* Toggle the LED */
        prvToggleLED(GPIO_Pin_1);

#if EXERCICIO >= 6
        prvSendMessageUSART2(mainMSG_TASK2);
#endif
    }
}
/*-----------------------------------------------------------*/
#endif

#if EXERCICIO == 3
/* Tarefa 3 - suspende e retoma a tarefa 1 de 10 em 10 s */
static void prvSuspendResumeTask(void *pvParameters) {
    (void)pvParameters;

    for (;;) {
        vTaskDelay((TickType_t)10000 / portTICK_PERIOD_MS);
        vTaskSuspend(HandleTask1); /* LED PB0 fica parado no estado atual */

        vTaskDelay((TickType_t)10000 / portTICK_PERIOD_MS);
        vTaskResume(HandleTask1); /* LED PB0 volta a piscar */
    }
}
/*-----------------------------------------------------------*/
#endif

#if EXERCICIO == 9
/* Tarefa de prioridade maxima que nunca bloqueia -> starvation das restantes.
   O SysTick continua a contar, mas o escalonador escolhe sempre esta tarefa (a Ready de maior
   prioridade): LEDs e USART param e nem a IDLE volta a correr. Por isso, num RTOS, nao se deve
   fazer polling em espera ativa; usar mecanismos bloqueantes (semaforos, filas, notificacoes). */
static void prvStarvationTask(void *pvParameters) {
    (void)pvParameters;

    for (;;) {
        while (1);
    }
}
/*-----------------------------------------------------------*/
#endif

/*=========================== Exercicios 10 a 12 =============================*/

#if EXERCICIO >= 10
/* LED de debug em PB0 a 0,5 Hz */
static void prvFlashTask(void *pvParameters) {
    TickType_t xLastExecutionTime = xTaskGetTickCount();

    (void)pvParameters;

    for (;;) {
        vTaskDelayUntil(&xLastExecutionTime, mainFLASH_PERIOD);
        prvToggleLED(GPIO_Pin_0);
    }
}
/*-----------------------------------------------------------*/

/* Tarefa do LCD: tick count e numero de tarefas a cada 500 ms
   (ex. 11: tambem nome e prioridade das tarefas). */
static void prvLcdTask(void *pvParameters) {
    TickType_t xLastExecutionTime = xTaskGetTickCount();
    char buffer[24];

#if EXERCICIO == 11
    static TaskStatus_t xTaskStatus[6];
    UBaseType_t uxCount, x;
    uint8_t y;
#endif

    (void)pvParameters;

    lcd_draw_string(4, 4, (unsigned char *)"SOTER - FreeRTOS", color_yellow, 1);

    for (;;) {
        vTaskDelayUntil(&xLastExecutionTime, mainLCD_PERIOD);

        /* Padding com espacos para apagar os digitos anteriores. */
        snprintf(buffer, sizeof(buffer), "Tick:   %-10lu", (unsigned long)xTaskGetTickCount());
        lcd_draw_string(4, 20, (unsigned char *)buffer, color_white, 1);

        snprintf(buffer, sizeof(buffer), "Tarefas: %-4lu", (unsigned long)uxTaskGetNumberOfTasks());
        lcd_draw_string(4, 30, (unsigned char *)buffer, color_white, 1);

#if EXERCICIO == 11
        /* Nome e prioridade de todas as tarefas (precisa de configUSE_TRACE_FACILITY = 1). */
        lcd_draw_string(4, 46, (unsigned char *)"Nome        Prio", color_green, 1);

        uxCount =
            uxTaskGetSystemState(xTaskStatus, sizeof(xTaskStatus) / sizeof(xTaskStatus[0]), NULL);

        /* Ordenar por numero da tarefa para a lista nao "saltar" entre atualizacoes. */
        for (x = 1; x < uxCount; x++) {
            TaskStatus_t xTmp = xTaskStatus[x];
            UBaseType_t j = x;

            while ((j > 0) && (xTaskStatus[j - 1].xTaskNumber > xTmp.xTaskNumber)) {
                xTaskStatus[j] = xTaskStatus[j - 1];
                j--;
            }
            xTaskStatus[j] = xTmp;
        }

        y = 56;
        for (x = 0; x < uxCount; x++) {
            snprintf(buffer, sizeof(buffer), "%-12s%-4lu", xTaskStatus[x].pcTaskName,
                     (unsigned long)xTaskStatus[x].uxCurrentPriority);
            lcd_draw_string(4, y, (unsigned char *)buffer, color_white, 1);
            y += 10;
        }
#endif
    }
}
/*-----------------------------------------------------------*/
#endif

#if EXERCICIO == 12
/* Tarefa 3 - envia o resultado de vTaskList() pela USART2 a cada 2 s.
   vTaskList precisa de configUSE_TRACE_FACILITY e configUSE_STATS_FORMATTING_FUNCTIONS = 1.
   Colunas: nome, estado (X=a correr, R=Ready, B=Blocked, S=Suspended, D=Deleted), prioridade,
   stack minima livre desde a criacao (high water mark, em palavras) e numero da tarefa. */
static void prvTaskListTask(void *pvParameters) {
    /* ~40 bytes por tarefa; estatico para nao gastar stack da tarefa. */
    static char cListBuffer[512];
    TickType_t xLastExecutionTime = xTaskGetTickCount();

    (void)pvParameters;

    for (;;) {
        vTaskDelayUntil(&xLastExecutionTime, mainLIST_PERIOD);

        vTaskList(cListBuffer);

        prvSendMessageUSART2("\r\nName\t\tState\tPrio\tStack\tNum\r\n");
        prvSendMessageUSART2("-------------------------------------------\r\n");
        prvSendMessageUSART2(cListBuffer);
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

        /* No division HCLK = SYSCLK = 72 MHz*/
        RCC_HCLKConfig(RCC_SYSCLK_Div1);
        /* PCLK1 = HCLK/2 (36MHz) */
        RCC_PCLK1Config(RCC_HCLK_Div2);
        /* PCLK2 = HCLK (72MHz)*/
        RCC_PCLK2Config(RCC_HCLK_Div1);

        /* Use PLL with HSE = 12 MHz (12 MHz * 6 = 72 MHz) */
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
        /* HSE error? No further action */
        while (1);
    }
}
/*-----------------------------------------------------------*/

static void prvSetupGPIO(void) {
    /* GPIO configuration: PB0 (LED 1) e PB1 (LED 2) */
    GPIO_InitTypeDef GPIO_InitStructure;

    /* Enable GPIOB clock */
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB, ENABLE);

    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_0 | GPIO_Pin_1;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;

    GPIO_Init(GPIOB, &GPIO_InitStructure);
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

/* This is a blocking send USART function */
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
