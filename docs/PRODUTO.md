# Produto: DAS MEI 2027 API

API FastAPI e CLI: recebe atividade, competencia e tipo de MEI e devolve parcelas, total, vencimento, vigencia, fundamento e comparativo com 2026, com OpenAPI, cache com ETag, webhook de mudanca assinado e demo com nucleo espelhado e contrato testado.

Dor: DAS do MEI muda com o salario minimo de R$ 1.743 em 01/01/2027 e sistema ou contador ainda calcula com o valor antigo de R$ 1.621.

Fonte e data: Decreto 13.219/2026, de 23/12/2026 (salario minimo de R$ 1.743 desde 01/01/2027); INSS do MEI de 5 por cento, ICMS de R$ 1 e ISS de R$ 5, conferidos em 31/12/2026.

Limites: Nao emite guia nem substitui o PGMEI. Adicional fixo de CBS e IBS de R$ 1 com inicio adiado e pendente de confirmacao entra como cenario declarado, nunca como valor certo.

## Árvore de oportunidade
Classes de Kano: Obrigatória, Unidimensional, Atrativa, Indiferente e Reversa. CD3 e Pré-mortem registrados. Hipótese registrada sem amostra, sem inventar numero de usuarios.
