"""
Recon Sniper - WERSJA LITE (demonstracyjna).

To jest okrojona, jednowatkowa wersja demonstracyjna:
  * przetwarza JEDEN adres URL na raz,
  * pobiera tresc prostym requestem (BEZ omijania Cloudflare / blokad),
  * uzywa darmowego modelu przez Groq,
  * wymusza schemat danych przez Pydantic (Structured Output).

Pelny, skalowalny system produkcyjny (asynchroniczny scraping z omijaniem
blokad, masowe przetwarzanie, wlasne prompty i pola) jest dostepny jako
usluga SaaS / platne API. Szczegoly w README.md.

Uzycie:
    pip install -r requirements.txt
    export GROQ_API_KEY=...        # Windows: set GROQ_API_KEY=...
    python recon_lite.py https://example.com
    python recon_lite.py https://example.com --prompt "Szukaj kontaktu i ceny"
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Optional

import requests
from bs4 import BeautifulSoup
from groq import Groq
from pydantic import BaseModel, Field, ValidationError

# Darmowy, szybki model na Groq. W razie zmian sprawdz https://console.groq.com/docs/models
DEFAULT_MODEL = "llama-3.1-8b-instant"
MAX_CHARS = 12000  # limit kontekstu w wersji lite

SYSTEM_PROMPT = """Jestes ekstraktorem danych. Na podstawie tresci strony wypelnij
pola JSON. Jezeli czegos nie ma w tekscie -> uzyj null. Nie zgaduj i nie wymyslaj.
Zwroc WYLACZNIE poprawny obiekt JSON, bez komentarzy."""


class CompanyRecord(BaseModel):
    """Schemat danych wymuszany na modelu (wersja lite - staly zestaw pol)."""

    nazwa_firmy: Optional[str] = Field(default=None)
    email: Optional[str] = Field(default=None)
    telefon: Optional[str] = Field(default=None)
    cena_uslugi: Optional[str] = Field(default=None)
    czy_ma_pixel_fb: Optional[bool] = Field(default=None)


_FB_PIXEL = re.compile(r"connect\.facebook\.net|fbq\s*\(|facebook\.com/tr\?id=", re.I)


def fetch_clean_text(url: str) -> tuple[str, Optional[bool]]:
    """Pobiera strone i zwraca (czysty_tekst, czy_wykryto_fb_pixel).

    UWAGA (lite): zwykly request, bez renderowania JS i bez omijania Cloudflare.
    """
    resp = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; ReconSniperLite/1.0)"},
        timeout=30,
    )
    resp.raise_for_status()
    html = resp.text

    has_pixel = bool(_FB_PIXEL.search(html))

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    # Kompresja pustych linii.
    text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    return text, has_pixel


def extract(text: str, instruction: Optional[str], model: str) -> CompanyRecord:
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    schema = json.dumps(CompanyRecord.model_json_schema(), ensure_ascii=False)

    user = f"Schemat JSON (wynik musi pasowac):\n{schema}\n\n"
    if instruction:
        user += f"Dodatkowa instrukcja: {instruction}\n\n"
    user += f"Tresc strony:\n{text[:MAX_CHARS]}"

    completion = client.chat.completions.create(
        model=model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ],
    )
    raw = completion.choices[0].message.content or "{}"
    try:
        return CompanyRecord.model_validate_json(raw)
    except ValidationError:
        # Fallback: bierzemy tylko znane pola.
        data = json.loads(raw)
        return CompanyRecord(**{k: data.get(k) for k in CompanyRecord.model_fields})


def main() -> int:
    parser = argparse.ArgumentParser(description="Recon Sniper LITE - ekstrakcja danych z jednego URL.")
    parser.add_argument("url", help="Adres URL do przetworzenia.")
    parser.add_argument("-p", "--prompt", help="Opcjonalna instrukcja dla modelu.")
    parser.add_argument("-m", "--model", default=DEFAULT_MODEL, help="Model Groq.")
    parser.add_argument("-o", "--out", help="Opcjonalny plik wyjsciowy JSON.")
    args = parser.parse_args()

    if not os.environ.get("GROQ_API_KEY"):
        print("[BLAD] Ustaw zmienna srodowiskowa GROQ_API_KEY (https://console.groq.com/keys).", file=sys.stderr)
        return 2

    try:
        print(f"[INFO] Pobieram: {args.url}", file=sys.stderr)
        text, has_pixel = fetch_clean_text(args.url)
    except Exception as exc:  # noqa: BLE001
        print(f"[BLAD] Nie udalo sie pobrac strony: {exc}", file=sys.stderr)
        return 1

    try:
        record = extract(text, args.prompt, args.model)
    except Exception as exc:  # noqa: BLE001
        print(f"[BLAD] Ekstrakcja LLM nie powiodla sie: {exc}", file=sys.stderr)
        return 1

    # Heurystyka z HTML jest pewniejsza niz odczyt modelu.
    if has_pixel:
        record.czy_ma_pixel_fb = True

    result = record.model_dump()
    result["source_url"] = args.url

    output = json.dumps(result, ensure_ascii=False, indent=2)
    print(output)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"[OK] Zapisano -> {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
