# Detecção de força bruta em FTP, DVWA e SMB

**Santander Cibersegurança • Desafio DIO de Kali Linux e Medusa**

Como identificar uma atividade suspeita se cada conta registra apenas uma falha? Neste exercício, uma regra que conta erros por usuário detectou os casos de FTP e DVWA, mas deixou passar o caso de SMB. A segunda regra compara quantas contas diferentes tiveram falhas a partir da mesma origem.

## Escopo

Este projeto segue a opção de estudo documentado com código. O laboratório proposto nas aulas reúne o Kali Linux, a ferramenta de auditoria de autenticação Medusa e um ambiente vulnerável como o Metasploitable 2. O DVWA representa o cenário de aplicação web.

A prática aqui foi analisar registros sintéticos em Python. Não houve instalação de VMs, execução do Medusa, enumeração de usuários reais ou validação de credenciais. Os eventos são exemplos criados para o exercício e não reproduzem o formato nativo dos logs de cada serviço. O programa funciona offline e não armazena senhas.

## Como reproduzir

Use Python 3.9 ou superior. Na pasta do projeto, execute os dois comandos abaixo. Não há dependências externas.

```bash
python3 analisar.py
python3 -m unittest -v
```

No Windows, caso use o inicializador do Python, substitua `python3` por `py`.

O [analisador](analisar.py) lê [eventos.csv](eventos.csv) e imprime o relatório no terminal. Compare a saída com [resultado.txt](resultado.txt). Os [seis testes](test_analisar.py) verificam o limite de tempo, a separação de origens e serviços, a contagem de contas, o sucesso de outro usuário, a reativação do alerta e a saída completa.

## Como as regras funcionam

Cada linha informa horário UTC, serviço, IP de origem, identificador fictício da conta e resultado. O programa ordena os registros por horário e agrupa as falhas por serviço e origem. Para cada evento, considera os cinco minutos anteriores, incluindo o instante exato do limite.

| Regra | Condição na janela | Por que investigar |
| --- | --- | --- |
| Falhas repetidas | Quatro falhas na mesma conta | Pode haver tentativa de adivinhar a senha ou uma configuração desatualizada. |
| Sucesso após falhas | Login aceito após pelo menos quatro falhas na mesma conta | Vale confirmar quem iniciou a sessão e o que ocorreu depois. |
| Possível password spraying | Falhas em quatro ou mais contas distintas | A distribuição dos erros entre usuários pode passar despercebida na contagem individual. |

Os alertas de falha aparecem quando o grupo atinge o limite e voltam a aparecer se a contagem cair e atingir o limite novamente. Cada sucesso que atende à regra gera um alerta próprio. Os valores foram escolhidos para esta amostra pequena.

## Resultados da execução

**15 eventos geraram 4 alertas.** Dois deles pertencem à mesma sequência de autenticação web.

| Cenário | Evidência em UTC | Interpretação e próximo passo |
| --- | --- | --- |
| FTP | Quatro falhas na conta01 entre 09:00 e 09:01 | Um alerta. Conferir se há um cliente com senha antiga e verificar os registros de autenticação do servidor. |
| DVWA | Quarta falha às 09:02:45 e sucesso às 09:03:00 na conta02 | Dois alertas. Priorizar a análise da sessão e confirmar a atividade com o titular. |
| SMB | Uma falha por conta, da conta03 à conta06, entre 09:04 e 09:07 | Um alerta. Verificar se a origem é uma estação compartilhada ou um serviço legítimo. |
| Controle | Uma falha e um sucesso da conta07 em 30 segundos | Nenhum alerta. O caso é compatível com erro de digitação. |

O sucesso no CSV é um dado fictício. Em um caso real, seria preciso consultar o registro de autenticação da aplicação e correlacionar a sessão com as ações posteriores. Uma resposta HTTP 200, isoladamente, também pode corresponder à página de erro do formulário.

## Prevenção e resposta

- **FTP** — Desativar o serviço quando dispensável. Se a transferência for necessária, avaliar SFTP com chaves, restringir origens e acompanhar falhas de autenticação.
- **Aplicação web** — Adotar MFA, limitar tentativas por conta e usar mensagens genéricas para reduzir a exposição de contas válidas. Monitorar bloqueios para evitar que usuários legítimos percam acesso indevidamente.
- **SMB** — Restringir o acesso às redes necessárias, revisar permissões de compartilhamento e correlacionar falhas de várias contas. Investigar acessos anônimos e exposição indevida de nomes de usuários.
- **Após um alerta** — Preservar os registros, confirmar a origem e revisar as ações da sessão. Se houver comprometimento confirmado, seguir o plano de resposta para revogar sessões e substituir credenciais afetadas.

## O que o exercício demonstra

No password spraying, uma ou poucas senhas são testadas em muitas contas. Os registros mostram quais contas tiveram falhas, mas não revelam a senha usada. Por isso, o alerta de SMB indica uma hipótese. Também não permite concluir que houve enumeração prévia de usuários.

Uma origem compartilhada pode produzir falso positivo. Já tentativas distribuídas entre várias origens podem escapar destas regras. Para avaliar a sensibilidade, altere o horário da quarta falha de FTP em uma cópia do CSV para `2026-01-10T09:05:01`. A primeira falha sai da janela e o total cai para três alertas. Restaure a amostra original antes de rodar os testes de referência.

## Referências

- [Kali Linux — Medusa](https://www.kali.org/tools/medusa/)
- [MITRE ATT&CK — Password Spraying, T1110.003](https://attack.mitre.org/techniques/T1110/003/)
- [OWASP — Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [DVWA — Projeto oficial](https://github.com/digininja/DVWA)
