# Teyvat Reward Watch — agente de códigos do Genshin Impact

Projeto Python que consulta fontes públicas de códigos de Genshin Impact e tenta resgatar códigos inéditos para uma conta configurada. O GitHub Actions agenda uma execução por hora e preserva os resultados em `historico_codigos.json`.

> **Limites importantes:** uma execução horária não é monitoramento contínuo nem garantia de uptime. O agendamento do GitHub pode atrasar, ser suspenso ou não executar; códigos podem expirar antes da próxima verificação. A HoYoverse pode alterar suas interfaces, aplicar captcha/limites ou invalidar a sessão. Não é possível garantir que nenhuma recompensa será perdida.
>
> Ferramenta independente e não afiliada à HoYoverse. O resgate usa a biblioteca comunitária `genshin.py` e interfaces não oficiais, portanto use por sua conta e risco. O check-in diário da HoYoLAB também é tentado.

## O que faz

- Consulta páginas públicas listadas em `FONTES_CODIGOS` em `bot_genshin.py` a cada execução.
- Extrai candidatos a códigos e tenta resgatar os que ainda não constam no histórico.
- Registra resultados como sucesso, já utilizado ou inválido/expirado em `historico_codigos.json`; falhas temporárias podem ser tentadas de novo na próxima execução.
- Tenta o check-in diário da HoYoLAB. Eventos web não estão configurados nem são executados pelo workflow.
- Persiste o histórico no repositório por meio do próprio workflow.

O coletor usa correspondência heurística de texto: códigos encontrados nas páginas não são necessariamente oficiais ou válidos. Verifique os logs de Actions e o histórico.

## Configuração do GitHub Actions

1. Faça fork/clone deste repositório para sua conta. O cron do GitHub executa apenas para o branch padrão do repositório.
2. Em **Settings → Secrets and variables → Actions**, crie estes *repository secrets*:

   | Nome | Valor esperado |
   | --- | --- |
   | `LTUID` | ID numérico da conta HoYoLAB |
   | `LTOKEN` | Cookie/token de sessão HoYoLAB |
   | `COOKIE_TOKEN` | Cookie de resgate HoYoverse |
   | `GENSHIN_UID` | UID da conta Genshin Impact (somente números) |

   Cookies de sessão são credenciais equivalentes a uma senha. Use somente um repositório que você controla e confia, guarde-os exclusivamente em Actions Secrets e não os envie em chats, issues ou commits. Nunca adicione esses valores a `.env`, código-fonte, logs ou `historico_codigos.json`. Ao suspeitar de exposição, encerre/renove a sessão.

   **Onde encontrar os valores (uma configuração inicial):** no seu próprio navegador, entre na HoYoLAB e abra as ferramentas de desenvolvedor (`F12` ou `Ctrl+Shift+I`). Na aba **Application/Armazenamento → Cookies**, confira os domínios da HoYoLAB/HoYoverse e procure `ltuid_v2`, `ltoken_v2` e `cookie_token_v2` (algumas contas/sessões podem mostrar os nomes antigos sem `_v2`). Copie o campo **Value** de cada cookie apenas para o campo **Value** do GitHub Secret correspondente. O nome do secret continua sendo `LTUID`, `LTOKEN` ou `COOKIE_TOKEN`; não renomeie o cookie no navegador. O `GENSHIN_UID` é o UID numérico da sua conta no jogo.

   Faça isso somente no seu dispositivo e para uma conta sua. Não compartilhe os valores comigo, não tire capturas de tela com os cookies visíveis e nunca forneça sua senha HoYoverse ao projeto. Os menus e cookies podem variar conforme o navegador e o login; se esses cookies não estiverem disponíveis, não tente contornar autenticação ou captcha.

   Você cadastra os valores **uma vez** em **Settings → Secrets and variables → Actions**. O workflow lê os secrets automaticamente em cada execução horária; não precisa copiá-los a cada hora. Cookies podem expirar ou ser invalidados pela HoYoverse; somente nesse caso será preciso atualizá-los manualmente no GitHub. Não é seguro nem confiável fazer o agente extrair os cookies do navegador ou tentar renovar a sessão sozinho.

3. Ative **Actions** para o repositório. Abra **Actions → Agente Autônomo Genshin Impact → Run workflow** para uma execução manual de teste.
4. Confira os logs dessa execução e o arquivo `historico_codigos.json`. O agendamento está definido para rodar no começo de cada hora UTC; horários agendados do GitHub podem atrasar. O primeiro fluxo manual ajuda a confirmar as credenciais.
5. Periodicamente confira a página **Actions**. O GitHub pode desativar agendamentos em repositórios sem atividade ou limitar execução conforme as políticas/plano vigentes.

O workflow requer `contents: write` apenas para atualizar o histórico. Não coloque segredos em texto de workflow. O arquivo `historico_codigos.json` é dado persistente versionado; ele não deve conter credenciais. Para desativar, desative o workflow ou remova o cron em `.github/workflows/agente_genshin.yml`.

## Executar localmente (opcional)

Requer Python 3.11 ou compatível com as dependências.

```bash
python -m pip install -r requirements.txt
LTUID='…' LTOKEN='…' COOKIE_TOKEN='…' GENSHIN_UID='…' python bot_genshin.py
```

Evite inserir cookies em comandos que ficam salvos no histórico do terminal. Em ambiente local, prefira variáveis de ambiente gerenciadas com segurança; não faça commit de arquivos com credenciais.

## Painel no GitHub Pages

O painel pode ser publicado em **Settings → Pages → Build and deployment → Source → GitHub Actions**. O workflow `.github/workflows/pages.yml` publica o build automaticamente quando há push em `main` (após o PR ser integrado) ou quando iniciado manualmente. A URL padrão do projeto será `https://harahelkrama-droid.github.io/Agente-genshin-24-7/`.

O Pages hospeda apenas a interface estática: ela **não recebe nem salva credenciais**, não se conecta à conta HoYoverse e não executa o agente. Nunca inclua Secrets no build ou em arquivos públicos.

## Desenvolvimento do painel

```bash
npm install
npm run dev
```

O agente Python é executado pelo workflow horário do GitHub Actions, separado do painel. Google Colab pode ser usado para testes manuais, mas não mantém tarefas ativas 24/7; não coloque cookies de sessão em notebooks compartilhados.
