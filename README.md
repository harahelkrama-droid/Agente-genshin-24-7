# Agente Autônomo Genshin Impact (24/7)

Agente assíncrono em Python executado via **GitHub Actions** a cada hora para gerenciar recompensas da sua conta de **Genshin Impact** diretamente pelas requisições web oficiais da HoYoLAB/HoYoverse, sem necessidade de abrir o jogo.

## Funcionalidades

- **Check-in diário automático (`bot_genshin.py`):** Resgata a recompensa diária da HoYoLAB usando `genshin.py`.
- **Coleta e resgate automático de códigos (`bot_genshin.py`):** Consulta múltiplas fontes públicas da comunidade via `aiohttp`, extrai códigos alfanuméricos maiúsculos (10 a 16 caracteres) com Regex e tenta resgatá-los respeitando intervalo de 5 segundos para evitar *rate-limit*.
- **Memória persistente (`historico_codigos.json`):** Armazena códigos já resgatados, já utilizados ou expirados para nunca repetir tentativas desnecessárias. Erros temporários de rede ou *cooldown* **não** são gravados, permitindo nova tentativa na execução seguinte.
- **Base para eventos web (`eventos_web.py`):** Estrutura pronta com `playwright` (modo *headless*) e injeção dos cookies `ltuid_v2`, `ltoken_v2` e `cookie_token_v2` no domínio da HoYoLAB para automatizar eventos web e sorteios.
- **Execução 24/7 via GitHub Actions (`.github/workflows/agente_genshin.yml`):** Roda automaticamente a cada 1 hora (`cron: '0 * * * *'`) ou manualmente via `workflow_dispatch`, fazendo *commit* e *push* automático de `historico_codigos.json` sempre que houver novos registros.

---

## Como obter os cookies e o UID no navegador

> **Importante:** Nunca compartilhe seus cookies com terceiros e nunca os escreva diretamente no código-fonte. Eles funcionam como sua sessão autenticada na HoYoLAB.

1. Abra o navegador (Chrome, Edge, Firefox ou Brave) e faça login na sua conta em:
   - [https://www.hoyolab.com](https://www.hoyolab.com)
2. Acesse também a página oficial de resgate de códigos para garantir que o cookie `cookie_token_v2` seja gerado para a sessão:
   - [https://genshin.hoyoverse.com/en/gift](https://genshin.hoyoverse.com/en/gift)
3. Pressione **`F12`** (ou `Ctrl + Shift + I` / `Cmd + Option + I` no Mac) para abrir as **Ferramentas do Desenvolvedor (DevTools)**.
4. Vá até a aba **Application** (ou **Aplicativo** / **Armazenamento** no Firefox).
5. No menu lateral esquerdo, expanda **Cookies** e clique em `https://www.hoyolab.com` (ou `https://genshin.hoyoverse.com` caso esteja procurando `cookie_token_v2`).
6. Copie apenas o valor (**Value**) dos seguintes cookies:
   - **`ltuid_v2`** (ou `ltuid` em sessões antigas) → será salvo como **`LTUID`**
   - **`ltoken_v2`** (ou `ltoken` em sessões antigas) → será salvo como **`LTOKEN`**
   - **`cookie_token_v2`** (ou `cookie_token`) → será salvo como **`COOKIE_TOKEN`**
7. Anote o seu **UID do Genshin Impact** (o número exibido no canto inferior direito dentro do jogo ou na página de resgate da HoYoverse) → será salvo como **`GENSHIN_UID`**.

---

## Como cadastrar os Secrets no GitHub

1. Acesse o seu repositório no GitHub.
2. Clique na aba **Settings** (Configurações) no topo do repositório.
3. No menu lateral esquerdo, clique em **Secrets and variables** e depois em **Actions**.
4. Clique no botão verde **New repository secret** e cadastre, um por um, os 4 secrets abaixo (exatamente com estes nomes):

| Name (Nome do Secret) | Value (Valor) |
| --- | --- |
| `LTUID` | Valor do cookie `ltuid_v2` (seu ID numérico HoYoLAB) |
| `LTOKEN` | Valor do cookie `ltoken_v2` |
| `COOKIE_TOKEN` | Valor do cookie `cookie_token_v2` |
| `GENSHIN_UID` | Seu UID do Genshin Impact (apenas números) |

5. Após salvar os 4 secrets, vá até a aba **Actions** do repositório, selecione o workflow **Agente Autônomo Genshin Impact** e clique em **Run workflow** para fazer o primeiro teste manual imediatamente.

---

## Como usar a estrutura de eventos web (`eventos_web.py`)

Para automatizar eventos web ou sorteios sazonais da HoYoLAB:

1. Edite a lista `EVENTOS_ATIVOS` em `eventos_web.py` informando o nome, a URL do evento e os seletores CSS/Playwright dos botões de ação.
2. Caso deseje executá-lo no workflow do GitHub Actions, adicione `playwright install chromium` após `pip install -r requirements.txt` e execute `python eventos_web.py` em `.github/workflows/agente_genshin.yml`.
