# Runbook de operação: DAS MEI 2027 API

O risco operacional aqui é valor velho com aparência de novo: DAS
calculado com o salário mínimo anterior depois da virada de 2027.

## Subida e conferência de entrada
Suba com `docker compose up` ou pela CLI em
`src/das_mei_2027_api/cli.py` para conferir um cálculo isolado antes de
publicar. A demo estática sobe pelo workflow de Pages. Checklist de
subida: `pytest` verde, contrato demo igual API verde, `GET /health`
respondendo e uma competência de 2027 calculada à mão conferindo com
o fundamento devolvido. Aviso de conferência no PGMEI faz parte da
resposta e não pode sumir em refatoração.

## Saúde e validade do dado
O frescor em `data/frescor.json` reprova no CI quando a regra vence;
salário mínimo novo sem atualização do dado é o incidente clássico
deste produto. Uptime horário vigia demo e security.txt. Observe
contagens de erro por atividade: pico de 422 numa atividade só indica
vocabulário novo do cliente ou tabela incompleta, e a auditoria só com
contagens existe para esse diagnóstico sem guardar dado do MEI.

## Diagnóstico de valor divergente
Reproduza por atividade e competência na CLI, confira a base em
`src/das_mei_2027_api/core/aliquota.py` e a vigência declarada. Se o
PGMEI mostrar outro valor, a fonte oficial manda: registre a
divergência, corrija dado e fundamento juntos e rode a tabela de
decisão. Webhook de mudança falhando segue o retry limitado testado em
`tests/test_falha_rede.py`; não reenvie em laço manual.

## Rollback
Valor errado no ar: reverta o commit do dado na main, republique a
demo e avise pelo webhook de mudança. Rollback não apaga competência
já calculada por quem consumiu; por isso a resposta carrega vigência e
fundamento, para o consumidor saber qual versão usou. Drill de
rollback do CI mede a reversão antes de ela ser necessária.

## Escalação e responsáveis
Segurança pelo relato privado; divergência de norma escala para a
fonte oficial citada, nunca para chute. Mantenedor único registra na
issue o que foi conferido, o commit da correção e a competência
afetada, e só fecha com a demo e a API concordando de novo.
