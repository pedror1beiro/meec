# Apresentação

> **🚧 Rascunho (v1) — não é a versão final.**
> Falas divididas por Francisco (01–05), Henrique (06–10) e Pedro (11–15); ver as notas de orador.
> Os números estão alinhados com a [base técnica](../docs/base-tecnica.md) e com a demo em [`matlab/`](../matlab).

| Ficheiro | O que é |
|---|---|
| [`slides-v1-rascunho.pdf`](slides-v1-rascunho.pdf) | 15 slides + 5 de apêndice (A1–A5) |
| [`slides-v1-rascunho.pptx`](slides-v1-rascunho.pptx) | versão editável em PowerPoint, sem notas de orador (sincronizada com o PDF) |
| [`slides-v1-rascunho-com-notas.pptx`](slides-v1-rascunho-com-notas.pptx) | os mesmos slides, com notas de orador |
| [`notas-orador.md`](notas-orador.md) | texto a dizer em cada slide (≈ 10 min + ≈ 2 min de demo) |
| [`figuras/`](figuras) | scripts e dados que geram as figuras dos slides |

## Estrutura

1. Capa · 2. O meio · 3. Princípio (tempo de voo, c com dados Argo) · 4. Frequência (enlace) · 5. O sensor (transdutor)
6. Três sistemas (baseline) · 7. LBL · 8. SBL · 9. USBL — fase · 10. USBL — atitude do navio
11. Refração · 12. Orçamento de erro · 13. Aplicações · 14. Demo ao vivo · 15. Conclusões
A1 Filtro adaptado · A2 Comparação vs profundidade · A3 Kalman LBL + DVL · A4 Variantes · A5 Referências

## Por fazer

- [ ] Revisão do conteúdo pelo Pedro
- [x] Dividir as falas (Francisco / Henrique / Pedro)
- [ ] Ensaiar com cronómetro (limite: 15 min)

## Regenerar as figuras

```
# em matlab/ (MATLAB ou Octave)
run('../apresentacao/figuras/exportar_dados.m')
# em apresentacao/figuras/
python3 gerar_figuras.py
```

A versão editável dos slides encontra-se em [`slides-v1-rascunho.pptx`](slides-v1-rascunho.pptx); o PDF é exportado a partir dela. A versão [`slides-v1-rascunho-com-notas.pptx`](slides-v1-rascunho-com-notas.pptx) tem os mesmos slides com as notas de orador.
