# DAS MEI 2027 API

API local e CLI que calculam o DAS do MEI por atividade e competencia com o salario minimo de R$ 1.743 de 2027, vigencia, fundamento e aviso de conferencia no PGMEI.

**Demo:** https://manoelvictord.github.io/das-mei-2027-api/

## A dor

DAS do MEI muda com o salario minimo de R$ 1.743 em 01/01/2027 e sistema ou contador ainda calcula com o valor antigo de R$ 1.621.

Fonte e data: Decreto 13.219/2026, de 23/12/2026 (salario minimo de R$ 1.743 desde 01/01/2027); INSS do MEI de 5 por cento, ICMS de R$ 1 e ISS de R$ 5, conferidos em 31/12/2026.

## O que faz

API FastAPI e CLI: recebe atividade, competencia e tipo de MEI e devolve parcelas, total, vencimento, vigencia, fundamento e comparativo com 2026, com OpenAPI, cache com ETag, webhook de mudanca assinado e demo com nucleo espelhado e contrato testado.

## Como usar

Rode a API local ou a CLI com atividade e competencia; confira sempre o valor final no PGMEI antes de pagar.

## Limites honestos

Nao emite guia nem substitui o PGMEI. Adicional fixo de CBS e IBS de R$ 1 com inicio adiado e pendente de confirmacao entra como cenario declarado, nunca como valor certo.

Ferramenta educativa e gratuita, sem vinculo com orgao publico ou empresa citada. Nao coleta dados, nao pede senha e nao substitui orientacao profissional do caso concreto. Fatos conferidos em 31/12/2026; frescor dos dados ate 28/02/2027, com gate que falha ao vencer.

## Seguranca

Baseline de seguranca do programa aplicada integralmente: CSP restritiva, sem innerHTML com dado externo, testes unitarios, de integracao, fuzz, mutacao quando aplicavel, gate visual com console silencioso e axe, CodeQL, Semgrep, gitleaks, trufflehog, Scorecard, SBOM e protecao da branch main com checks obrigatorios. Modelo de ameacas em `THREAT-MODEL.md`.

Tripwire de deteccao (A49): https://canarytokens.com/feedback/stuff/static/sh9sk72y94qanglmhyaub2krp/contact.php

## Licenca

MIT. Autor: Manoel Victor Duarte.

Matriz de testes: docs/MATRIZ-TESTES.md
