# Arquitetura e decisão

**S** = suposição, a confirmar pelo grupo.

## Blocos

![Diagrama de blocos](blocos.svg)

- **Sensores e perceção:** o EKF diz onde está o robô. As câmaras reconhecem cabras e pessoas, e o LiDAR dá a distância e vê se a bola tem o caminho livre.
- **Mapa das marcas:** a memória do robô. Guarda onde lançou, que cheiro usou e há quanto tempo.
- **Decisão:** a máquina de estados escolhe para onde ir e que marca renovar. Outro bloco, separado, diz se pode lançar.
- **Correção do tiro:** de manhã, a câmara vê a queda em terra batida e a pontaria acerta-se. Durante o dia, conta a velocidade medida à saída.
- **Segurança:** o para-choques e o botão de emergência cortam os motores e o lançador sem passar pelo computador. Funcionam mesmo que o programa bloqueie.

## Estados

![Como o robô decide](estados.svg)

| Pergunta | Valor usado |
|---|---|
| Marca velha com cabra por perto | Mais de 4 h e uma cabra a menos de 40 m; ou mais de 1,5 h à frente da cabra vigiada |
| Lembra-se de uma cabra | Vista há menos de 20 min |
| Bateria para regressar | 20% da carga (240 Wh). O ponto mais longe da cerca fica a cerca de 570 m, ou seja, menos de 50 Wh |

A ordem das perguntas é a mesma da simulação. Das condições antes do tiro, a simulação só tem a das cabras. **Regressar** e **Parado** também não estão lá.

## Pessoas por perto

**Decidido pelo Francisco:** o robô continua a trabalhar e só não lança na direção da pessoa. O setor proibido é de 30° para cada lado, até 10 m (**S**). O tiro chega a 5 m, por isso fica uma margem de outros 5 m para a bola rolar.

Se a pessoa estiver no caminho do robô, conta como obstáculo: ele para ou contorna-a, como faria com uma cabra.

## Falhas

| Falha | O que o robô faz |
|---|---|
| Perde o GNSS | Deixa de lançar ao fim de 7 m e volta ao último sítio com sinal (**S**) |
| Câmaras tapadas ou avariadas | Não lança, porque não sabe se há pessoas ou cabras; para e avisa (**S**) |
| LiDAR avariado | Para e avisa (**S**) |
| Acaba um cheiro | Regressa; não continua só com um, porque a habituação aumenta (**S**) |
| Velocidade de saída sempre errada | Corrige; se falhar 5 vezes seguidas, para e avisa (**S**) |
| Toque no para-choques | Corta tudo; recomeça ao fim de 30 s se o caminho estiver livre (**S**) |
| Capota ou fica preso | Corta tudo e avisa o pastor |

## A regra dos 2 m atrapalha?

Não lançar a menos de 2 m de uma cabra podia impedir o reforço quando ela já está junto à linha. Testámos na [simulação](../../simulacao/README.md): adia cerca de 3 tiros por dia e a contenção fica igual (0,2 ± 0,8 passagens). O robô reforça enquanto a cabra ainda está longe e, se um alvo estiver ocupado, vai marcar outro.

A regra das pessoas não está na simulação, que não tem pessoas.
