import asyncio
from datetime import datetime, timezone
import html as html_lib
import json
import logging
import os
from pathlib import Path
import re
from typing import Any

import aiohttp
import genshin

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("agente_genshin")

HISTORICO_PATH = Path(__file__).resolve().parent / "historico_codigos.json"
INTERVALO_RESGATE_SEGUNDOS = 5

FONTES_CODIGOS: list[str] = [
    "https://genshin-impact.fandom.com/wiki/Promotional_Code",
    "https://www.pockettactics.com/genshin-impact/codes",
    "https://www.eurogamer.net/genshin-impact-codes-livestream-active-working-how-to-redeem-9026",
    "https://game8.co/games/Genshin-Impact/archives/304759",
]

REGEX_CODIGO = re.compile(r"\b[A-Z0-9]{10,16}\b")

# Palavras comuns em maiúsculas que podem aparecer em páginas web e não são códigos
PALAVRAS_IGNORADAS: set[str] = {
    "ADVENTURER",
    "APPLICATION",
    "BACKGROUND",
    "CHARACTERS",
    "COOKIE_TOKEN",
    "DESCRIPTION",
    "EUROGAMERNET",
    "GENSHINGAME",
    "GENSHINIMPACT",
    "HOYOVERSECOM",
    "JAVASCRIPT",
    "LIVESTREAM",
    "MICROSOFT1",
    "PLAYSTATION",
    "POCKETTACTICS",
    "PRIMOGEMS1",
    "PROMOTIONAL",
    "REDEMPTION",
    "SCREENSHOT",
    "SMARTPHONE",
    "TWITTERCOM",
    "YOUTUBEVID",
}


def carregar_configuracao() -> tuple[dict[str, str], int]:
    """Lê cookies da HoYoLAB e o UID do Genshin Impact via variáveis de ambiente."""
    ltuid = os.environ.get("LTUID", "").strip()
    ltoken = os.environ.get("LTOKEN", "").strip()
    cookie_token = os.environ.get("COOKIE_TOKEN", "").strip()
    uid_raw = os.environ.get("GENSHIN_UID", "").strip()

    faltantes = [
        nome
        for nome, valor in (
            ("LTUID", ltuid),
            ("LTOKEN", ltoken),
            ("COOKIE_TOKEN", cookie_token),
            ("GENSHIN_UID", uid_raw),
        )
        if not valor
    ]
    if faltantes:
        raise RuntimeError(
            f"Variáveis de ambiente obrigatórias ausentes: {', '.join(faltantes)}"
        )

    try:
        uid = int(uid_raw)
    except ValueError as exc:
        raise RuntimeError(
            f"GENSHIN_UID inválido ('{uid_raw}'): esperado um número inteiro."
        ) from exc

    cookies: dict[str, str] = {}
    if ltoken.startswith("v2_") or cookie_token.startswith("v2_"):
        cookies["ltuid_v2"] = ltuid
        cookies["ltoken_v2"] = ltoken
        cookies["cookie_token_v2"] = cookie_token
        cookies["account_id_v2"] = ltuid
    else:
        cookies["ltuid"] = ltuid
        cookies["ltoken"] = ltoken
        cookies["cookie_token"] = cookie_token
        cookies["account_id"] = ltuid

    return cookies, uid


def carregar_historico(caminho: Path = HISTORICO_PATH) -> dict[str, dict[str, Any]]:
    """Carrega o histórico persistente de códigos já processados."""
    if not caminho.exists():
        return {}
    try:
        conteudo = caminho.read_text(encoding="utf-8").strip()
        if not conteudo:
            return {}
        dados = json.loads(conteudo)
        if isinstance(dados, dict):
            return dados
        logger.warning(
            "Formato inesperado em %s; iniciando histórico vazio.", caminho.name
        )
        return {}
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning(
            "Falha ao ler %s (%s); iniciando histórico vazio.", caminho.name, exc
        )
        return {}


def salvar_historico(
    historico: dict[str, dict[str, Any]], caminho: Path = HISTORICO_PATH
) -> None:
    """Persiste o histórico de códigos em disco de forma legível."""
    ordenado = dict(sorted(historico.items(), key=lambda item: item[0]))
    caminho.write_text(
        json.dumps(ordenado, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def extrair_codigos_de_html(conteudo_html: str) -> set[str]:
    """Remove scripts/estilos/tags HTML e extrai possíveis códigos com Regex."""
    sem_scripts = re.sub(
        r"<(script|style|noscript|svg)[^>]*>.*?</\1>",
        " ",
        conteudo_html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    sem_urls = re.sub(r"https?://\S+", " ", sem_scripts)
    texto_limpo = html_lib.unescape(re.sub(r"<[^>]+>", " ", sem_urls))

    encontrados = set()
    for candidato in REGEX_CODIGO.findall(texto_limpo):
        if candidato in PALAVRAS_IGNORADAS:
            continue
        # Exige que não seja composto exclusivamente de dígitos numéricos (ex: timestamps)
        if candidato.isdigit():
            continue
        encontrados.add(candidato)
    return encontrados


async def buscar_codigos_fonte(
    session: aiohttp.ClientSession, url: str
) -> set[str]:
    """Busca o HTML de uma fonte pública e retorna os códigos extraídos."""
    try:
        async with session.get(url) as resposta:
            if resposta.status != 200:
                logger.warning("Fonte %s retornou HTTP %s.", url, resposta.status)
                return set()
            html_texto = await resposta.text(errors="ignore")
            codigos = extrair_codigos_de_html(html_texto)
            logger.info("Fonte %s: %d candidatos encontrados.", url, len(codigos))
            return codigos
    except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
        logger.warning("Erro de rede ao consultar %s: %s", url, exc)
        return set()
    except Exception as exc:
        logger.warning("Erro inesperado ao processar %s: %s", url, exc)
        return set()


async def coletar_codigos_publicos() -> list[str]:
    """Consulta todas as fontes configuradas em paralelo e consolida códigos únicos."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9,pt-BR;q=0.8",
    }
    timeout = aiohttp.ClientTimeout(total=20)
    async with aiohttp.ClientSession(headers=headers, timeout=timeout) as session:
        resultados = await asyncio.gather(
            *(buscar_codigos_fonte(session, url) for url in FONTES_CODIGOS)
        )

    todos: set[str] = set()
    for conjunto in resultados:
        todos.update(conjunto)

    return sorted(todos)


async def realizar_checkin_diario(client: genshin.Client) -> None:
    """Executa o check-in diário da HoYoLAB para Genshin Impact."""
    try:
        recompensa = await client.claim_daily_reward(game=genshin.Game.GENSHIN)
        logger.info(
            "Check-in diário concluído com sucesso! Recompensa: %dx %s.",
            recompensa.amount,
            recompensa.name,
        )
    except genshin.AlreadyClaimed:
        logger.info("Check-in diário já havia sido resgatado hoje.")
    except genshin.GeetestTriggered:
        logger.warning(
            "Check-in diário bloqueado por verificação captcha (Geetest)."
        )
    except genshin.InvalidCookies:
        logger.error(
            "Cookies inválidos ou expirados durante o check-in diário."
        )
    except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
        logger.warning("Erro temporário de rede no check-in diário: %s", exc)
    except genshin.GenshinException as exc:
        logger.error("Erro da API HoYoLAB no check-in diário: %s", exc)


async def resgatar_codigos(
    client: genshin.Client,
    uid: int,
    codigos: list[str],
    historico: dict[str, dict[str, Any]],
) -> bool:
    """Resgata códigos inéditos e atualiza o histórico em memória quando aplicável.

    Retorna True se o histórico foi modificado.
    """
    pendentes = [codigo for codigo in codigos if codigo not in historico]
    logger.info(
        "Total coletado: %d | Já no histórico: %d | Novos para tentar: %d",
        len(codigos),
        len(codigos) - len(pendentes),
        len(pendentes),
    )

    historico_modificado = False

    for indice, codigo in enumerate(pendentes):
        agora_iso = datetime.now(timezone.utc).isoformat()
        try:
            await client.redeem_code(
                codigo, uid=uid, game=genshin.Game.GENSHIN
            )
            logger.info("Código %s resgatado com sucesso!", codigo)
            historico[codigo] = {
                "status": "resgatado",
                "mensagem": "Código resgatado com sucesso.",
                "data": agora_iso,
            }
            historico_modificado = True
        except genshin.RedemptionClaimed as exc:
            logger.info("Código %s já utilizado nesta conta.", codigo)
            historico[codigo] = {
                "status": "ja_utilizado",
                "mensagem": str(exc),
                "data": agora_iso,
            }
            historico_modificado = True
        except genshin.RedemptionInvalid as exc:
            logger.info("Código %s expirado ou inválido (%s).", codigo, exc)
            historico[codigo] = {
                "status": "expirado_ou_invalido",
                "mensagem": str(exc),
                "data": agora_iso,
            }
            historico_modificado = True
        except genshin.RedemptionCooldown as exc:
            logger.warning(
                "Rate-limit ao tentar resgatar %s (%s). Será tentado novamente depois.",
                codigo,
                exc,
            )
        except genshin.InvalidCookies:
            logger.error(
                "Cookies inválidos ou expirados ao resgatar %s. Interrompendo resgates.",
                codigo,
            )
            break
        except (aiohttp.ClientError, asyncio.TimeoutError, OSError) as exc:
            logger.warning(
                "Erro temporário de rede ao resgatar %s: %s. Não salvo no histórico.",
                codigo,
                exc,
            )
        except genshin.RedemptionException as exc:
            # Códigos de erro permanentes conhecidos de resgate vs temporários
            logger.info(
                "Código %s rejeitado pela HoYoverse (retcode=%s): %s",
                codigo,
                getattr(exc, "retcode", None),
                exc,
            )
            historico[codigo] = {
                "status": "expirado_ou_invalido",
                "mensagem": str(exc),
                "data": agora_iso,
            }
            historico_modificado = True
        except genshin.GenshinException as exc:
            logger.warning(
                "Erro temporário/genérico da API ao resgatar %s: %s. Não salvo no histórico.",
                codigo,
                exc,
            )

        if indice < len(pendentes) - 1:
            await asyncio.sleep(INTERVALO_RESGATE_SEGUNDOS)

    return historico_modificado


async def main() -> None:
    cookies, uid = carregar_configuracao()
    historico = carregar_historico()

    client = genshin.Client(
        cookies=cookies,
        game=genshin.Game.GENSHIN,
        uid=uid,
    )

    await realizar_checkin_diario(client)

    codigos = await coletar_codigos_publicos()
    if not codigos:
        logger.warning("Nenhum código candidato encontrado nas fontes públicas.")
        return

    modificado = await resgatar_codigos(client, uid, codigos, historico)
    if modificado:
        salvar_historico(historico)
        logger.info("Arquivo %s atualizado com sucesso.", HISTORICO_PATH.name)
    else:
        logger.info("Nenhuma alteração necessária em %s.", HISTORICO_PATH.name)


if __name__ == "__main__":
    asyncio.run(main())
