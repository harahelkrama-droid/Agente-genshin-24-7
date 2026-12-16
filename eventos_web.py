import asyncio
from dataclasses import dataclass, field
import logging
import os
from typing import Any

from playwright.async_api import BrowserContext, Page, TimeoutError as PlaywrightTimeoutError, async_playwright

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("eventos_web")


@dataclass
class EventoWeb:
    """Define um evento web ou sorteio da HoYoLAB para automação via Playwright."""

    nome: str
    url: str
    seletores_acao: list[str] = field(default_factory=list)
    espera_apos_clique_ms: int = 2000


# Adicione aqui URLs e seletores CSS/Playwright de eventos web ativos
EVENTOS_ATIVOS: list[EventoWeb] = [
    # Exemplo:
    # EventoWeb(
    #     nome="Evento Web de Versão",
    #     url="https://act.hoyolab.com/ys/event/...",
    #     seletores_acao=[
    #         "button:has-text('Claim')",
    #         "button:has-text('Resgatar')",
    #     ],
    # ),
]


def obter_cookies_hoyolab() -> list[dict[str, Any]]:
    """Lê os cookies da HoYoLAB via os.environ e formata para injeção no Playwright."""
    ltuid_v2 = os.environ.get("LTUID", "").strip()
    ltoken_v2 = os.environ.get("LTOKEN", "").strip()
    cookie_token_v2 = os.environ.get("COOKIE_TOKEN", "").strip()

    faltantes = [
        nome
        for nome, valor in (
            ("LTUID", ltuid_v2),
            ("LTOKEN", ltoken_v2),
            ("COOKIE_TOKEN", cookie_token_v2),
        )
        if not valor
    ]
    if faltantes:
        raise RuntimeError(
            f"Variáveis de ambiente obrigatórias ausentes: {', '.join(faltantes)}"
        )

    cookies_brutos = {
        "ltuid_v2": ltuid_v2,
        "ltoken_v2": ltoken_v2,
        "cookie_token_v2": cookie_token_v2,
        "account_id_v2": ltuid_v2,
    }

    dominios = [".hoyolab.com", ".hoyoverse.com"]
    cookies_playwright: list[dict[str, Any]] = []

    for dominio in dominios:
        for nome, valor in cookies_brutos.items():
            cookies_playwright.append(
                {
                    "name": nome,
                    "value": valor,
                    "domain": dominio,
                    "path": "/",
                    "httpOnly": False,
                    "secure": True,
                    "sameSite": "Lax",
                }
            )

    return cookies_playwright


async def criar_contexto_autenticado(
    playwright_instance: Any, headless: bool = True
) -> tuple[Any, BrowserContext]:
    """Inicializa o Chromium headless e injeta os cookies da HoYoLAB."""
    navegador = await playwright_instance.chromium.launch(headless=headless)
    contexto = await navegador.new_context(
        viewport={"width": 1280, "height": 800},
        locale="pt-BR",
        user_agent=(
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        ),
    )

    cookies = obter_cookies_hoyolab()
    await contexto.add_cookies(cookies)
    logger.info("Cookies HoYoLAB (ltuid_v2, ltoken_v2, cookie_token_v2) injetados.")
    return navegador, contexto


async def executar_evento(page: Page, evento: EventoWeb) -> None:
    """Abre a URL de um evento web e interage com os seletores configurados."""
    logger.info("Acessando evento: %s (%s)", evento.nome, evento.url)
    await page.goto(evento.url, wait_until="networkidle", timeout=45000)

    for seletor in evento.seletores_acao:
        try:
            elemento = page.locator(seletor).first
            await elemento.wait_for(state="visible", timeout=8000)
            await elemento.click()
            logger.info("[%s] Clique realizado em '%s'.", evento.nome, seletor)
            await page.wait_for_timeout(evento.espera_apos_clique_ms)
        except PlaywrightTimeoutError:
            logger.info(
                "[%s] Seletor '%s' não encontrado ou indisponível no momento.",
                evento.nome,
                seletor,
            )
        except Exception as exc:
            logger.warning(
                "[%s] Erro ao interagir com '%s': %s", evento.nome, seletor, exc
            )


async def processar_eventos(eventos: list[EventoWeb]) -> None:
    """Executa uma lista de eventos web autenticados em navegador headless."""
    if not eventos:
        logger.info(
            "Nenhum evento web configurado em EVENTOS_ATIVOS. Estrutura pronta para uso."
        )
        return

    async with async_playwright() as p:
        navegador, contexto = await criar_contexto_autenticado(p, headless=True)
        try:
            page = await contexto.new_page()
            for evento in eventos:
                try:
                    await executar_evento(page, evento)
                except Exception as exc:
                    logger.error(
                        "Falha ao processar evento '%s': %s", evento.nome, exc
                    )
        finally:
            await contexto.close()
            await navegador.close()


async def main() -> None:
    await processar_eventos(EVENTOS_ATIVOS)


if __name__ == "__main__":
    asyncio.run(main())
