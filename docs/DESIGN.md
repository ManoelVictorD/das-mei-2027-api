# Design: DAS MEI 2027 API

Identidade de carnê de pagamento: papel pautado verde claro, carimbo de competencia e numeros tabulares grandes. Diferente do modelo em paleta e composicao.

Dor: DAS do MEI muda com o salario minimo de R$ 1.743 em 01/01/2027 e sistema ou contador ainda calcula com o valor antigo de R$ 1.621.

Fonte e data: Decreto 13.219/2026, de 23/12/2026 (salario minimo de R$ 1.743 desde 01/01/2027); INSS do MEI de 5 por cento, ICMS de R$ 1 e ISS de R$ 5, conferidos em 31/12/2026.

Limites: Nao emite guia nem substitui o PGMEI. Adicional fixo de CBS e IBS de R$ 1 com inicio adiado e pendente de confirmacao entra como cenario declarado, nunca como valor certo.

## Jornada da tarefa principal
Blueprint de serviço, Percurso cognitivo, Divulgação progressiva e tree testing como praticas de UX da jornada. Estados vazio, erro, carregando e sucesso, foco visivel e movimento reduzido.


## Arsenal aplicado (referencia, decisao, evidencia)

- Referencia estudada: go-chi/chi e apache/apisix (A103/A109). Decisao sustentada: API pequena, rotas claras, cache ETag e webhook assinado. Evidencia no produto: app.py com OpenAPI, ETag e webhook; demo espelhada com contrato testado.
- Referencia estudada: phpstan/phpstan (A109). Decisao sustentada: analise estatica e testes de contrato. Evidencia no produto: pytest da API e contrato demo igual API.
