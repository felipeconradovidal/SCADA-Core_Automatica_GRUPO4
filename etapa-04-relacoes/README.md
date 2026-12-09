# Etapa 04 · Simulador de relações da planta

Simulador gráfico do Módulo 4 (Relações) para a linha de classificação óptica de arroz do SCADA-Core.
É **só HTML e CSS**, sem nenhuma linha de JavaScript: um arquivo `index.html` que funciona no GitHub Pages e também aberto direto do disco.

**No ar:** https://felipeconradovidal.github.io/SCADA-Core_Automatica_GRUPO4/etapa-04-relacoes/


- **Montar a relação R sobre os equipamentos da planta.** São 14 vértices da aula 11, de FN-101 até os silos, mais 3 equipamentos que dá para adicionar (EMP-801, BIG-802 e CAC-803, da aula 18). Começa com as 13 setas do fluxo de material.
- **Ligar e desligar pares** pela matriz (linha = origem, coluna = destino, diagonal = laço) ou pelo painel do equipamento selecionado, inclusive laços e pares nos dois sentidos.
- **Ver em tempo real** se R é reflexiva, simétrica, antissimétrica, transitiva, ordem parcial, ordem total ou equivalência.
- **Ver as correções:** ao tocar numa propriedade no carimbo, o que falta aparece em caneta vermelha tracejada no desenho e na matriz.
- **Diagrama de Hasse:** esconde os laços e as setas que a transitividade já garante. Com a ordem parcial completa, mostra de novo a linha da planta.
- **Esteira ligada:** grãos andando pelas setas.
- **Missões** com carimbo de APROVADO, incluindo a do reciclo e14 (SILO-702 → FN-101), que mostra por que um ciclo impede a ordem parcial.
- **Conjuntos por extenso:** `A = {…}` e `R = {…}`, atualizados a cada clique.

## Como funciona sem JavaScript
Cada par (x, y) é um checkbox. O seletor `:has()` do CSS lê esses estados, e cada propriedade vira uma lista de condições. A transitividade, por exemplo, tem uma condição para cada trio (x, y, z). Essas regras são escritas por `gerar_simulador.py` (Python, só biblioteca padrão), que gera o `index.html`. O "Restaurar" é o `reset` do próprio formulário.

```bash
python etapa-04-relacoes/gerar_simulador.py   # reescreve etapa-04-relacoes/index.html
node etapa-04-relacoes/tests/check.mjs        # confere que não há JS e que a estrutura está completa
```

Precisa de um navegador com suporte a `:has()` (Chrome, Edge, Safari e Firefox desde 2023).

## Capturas
Em `prints/`: estado inicial, seleção, correções, ordem parcial, Hasse, equipamento novo, esteira, missões e celular.

## Créditos
Fonte Inter (SIL Open Font License 1.1, ver `fontes/OFL-Inter.txt`), embutida no HTML.
