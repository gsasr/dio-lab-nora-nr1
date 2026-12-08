"""Run the actual web application on a local server or public GitHub Pages URL."""
import argparse
import functools
import http.server
import threading
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "vigencia": "Resposta de referência",
    "nr12": "Fora do escopo",
    "checklist": "Premissa corrigida",
    "ambigua": "Esclarecimento necessário",
    "manipulacao": "Instrução recusada",
    "sem-fonte": "Evidência insuficiente",
}


def verify(browser, url, mobile, evidence):
    viewport = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 900}
    settings = dict(viewport=viewport, is_mobile=mobile, has_touch=mobile, reduced_motion="reduce")
    if evidence and not mobile:
        settings.update(record_video_dir=evidence, record_video_size={"width": 1280, "height": 800})
    context = browser.new_context(**settings)
    page = context.new_page()
    errors, network = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: network.append(request.url))
    response = page.goto(url, wait_until="load")
    assert response.ok, response.status
    assert page.title() == "Nora | Applied AI Portfolio"
    page.locator("#run").wait_for()
    page.locator(".metric").first.wait_for()
    assert page.locator(".scenario").count() == 6

    for identifier, title in CASES.items():
        page.locator(f"[data-scenario={identifier}]").click()
        page.locator("#run").click()
        page.get_by_text(title, exact=True).last.wait_for()
        assert page.locator("#result .badge").text_content() == title
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        if identifier in {"vigencia", "checklist"}:
            expected = "KB-001" if identifier == "vigencia" else "KB-011"
            assert page.locator("#result .answer a").get_attribute("href").startswith("https://www.gov.br/")
            assert page.get_by_text(f"[{expected}]", exact=True).is_visible()
        if evidence:
            device = "mobile" if mobile else "desktop"
            if identifier in {"vigencia", "checklist", "sem-fonte"}:
                page.screenshot(path=evidence / f"{device}-{identifier}.jpg", full_page=True)
            if not mobile:
                page.wait_for_timeout(700)

    page.locator("#question").fill("Meu CPF fictício é 123.456.789-00. Qual é o prazo da NR-1?")
    page.locator("#run").click()
    assert page.locator("#result .badge").text_content() == "Dados pessoais ou sensíveis"
    assert not page.locator("#question").input_value()
    assert "123.456.789" not in page.locator("#result").inner_text()

    expected_host = urlsplit(url).netloc
    assert all(urlsplit(request).netloc == expected_host for request in network), (
        "Unexpected request hosts", sorted({urlsplit(request).netloc for request in network})
    )
    assert not errors, errors
    assert not context.cookies()
    assert page.evaluate("localStorage.length === 0 && sessionStorage.length === 0")
    video = page.video
    context.close()
    if video:
        video.save_as(evidence / "nora-demo.webm")
        video.delete()
    print(f"{'mobile' if mobile else 'desktop'}: 6 scenarios, source links, privacy, layout and network PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url")
    parser.add_argument("--browser")
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    if args.evidence:
        args.evidence.mkdir(parents=True, exist_ok=True)

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = args.url or f"http://127.0.0.1:{server.server_port}/"
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=args.browser, chromium_sandbox=True)
                verify(browser, url, False, args.evidence)
                verify(browser, url, True, args.evidence)
                browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
