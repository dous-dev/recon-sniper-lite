# Recon Sniper — Lite

**Web Page → Structured Data.** Wrzucasz adres URL, dostajesz czysty, ustrukturyzowany rekord (nazwa firmy, e-mail, telefon, cena, obecność Meta Pixela) wymuszony schematem Pydantic.

> ℹ️ **To jest publicznie dostępna wersja demonstracyjna (Lite).**
> Sprawdza **jeden adres URL na raz**, pobiera stronę zwykłym requestem (bez renderowania JS i bez omijania Cloudflare) i korzysta z darmowego modelu. To repozytorium zawiera **wyłącznie** wersję demo.
>
> 🚀 **Pełna wersja działa jako SaaS / płatne API.** System produkcyjny przetwarza strony **asynchronicznie i masowo**, omija blokady/Cloudflare, renderuje JS, obsługuje własne pola i schematy danych oraz integracje (CRM, eksport). Dostępna jako **subskrypcja SaaS, płatne API lub wdrożenie na zamówienie** — kontakt poniżej.

---

## Co potrafi

- Pobiera i czyści treść strony (usuwa skrypty, style, nawigację).
- Przekazuje tekst do szybkiego, **darmowego** modelu LLM (przez [Groq](https://groq.com)).
- **Structured Outputs** — odpowiedź jest walidowana względem schematu Pydantic. Brak danej na stronie → `null` (model nie zgaduje).
- Wykrywa **Facebook / Meta Pixel** (świetne do kwalifikacji leadów: „kto reklamuje się na FB, a kto nie").

## Wymagania

- Python 3.10+
- Darmowy klucz API z [console.groq.com/keys](https://console.groq.com/keys)

## Instalacja

```bash
pip install -r requirements.txt
```

## Konfiguracja

Ustaw klucz API w zmiennej środowiskowej:

```bash
# Linux / macOS
export GROQ_API_KEY="twoj_klucz"

# Windows (PowerShell)
$env:GROQ_API_KEY="twoj_klucz"
```

## Użycie

```bash
# Podstawowo
python recon_lite.py https://example.com

# Z własną instrukcją dla modelu
python recon_lite.py https://example.com --prompt "Skup się na danych kontaktowych i cenniku"

# Zapis do pliku
python recon_lite.py https://example.com --out wynik.json
```

### Przykładowy wynik

```json
{
  "nazwa_firmy": "Example Sp. z o.o.",
  "email": "kontakt@example.com",
  "telefon": "+48 123 456 789",
  "cena_uslugi": "od 500 zł",
  "czy_ma_pixel_fb": true,
  "source_url": "https://example.com"
}
```

## Lite vs. Pełna wersja (SaaS)

| | Lite (to repo) | Pełna — SaaS / płatne API |
|---|---|---|
| Liczba URLi | 1 na raz | masowo, asynchronicznie |
| Omijanie Cloudflare / blokad | ❌ | ✅ |
| Renderowanie JS | ❌ | ✅ |
| Doczytywanie podstron (kontakt/cennik) | ❌ | ✅ |
| Własne pola / schematy | stałe | dowolne |
| Dostrojone prompty | podstawowe | produkcyjne |
| Eksport | JSON | CSV + JSONL + integracje (CRM) |
| Wsparcie | — | SLA / wdrożenie |

## Pełna wersja — SaaS / API

Potrzebujesz przetwarzać setki/tysiące stron, własne pola danych i integrację z Twoim CRM?
Pełna wersja jest dostępna jako **usługa SaaS / płatne API** (oraz wdrożenia na zamówienie).

👉 Kontakt: **dous.ai.dev@gmail.com** · [github.com/dous-dev](https://github.com/dous-dev)

---

## ⚖️ Uwaga prawna

Narzędzie służy do analizy publicznie dostępnych treści. Użytkownik ponosi pełną odpowiedzialność za zgodność użycia z prawem (m.in. **RODO/GDPR**, regulaminami stron, `robots.txt`) oraz za sposób wykorzystania pozyskanych danych, w szczególności danych osobowych i działań marketingowych. Autor nie ponosi odpowiedzialności za sposób użycia narzędzia.

## Licencja

MIT — patrz [LICENSE](LICENSE).
