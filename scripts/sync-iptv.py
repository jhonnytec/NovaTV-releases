#!/usr/bin/env python3
"""Baixa a lista iptv-org Brasil, organiza por emissora/categoria e salva em canais.m3u."""
import re
import urllib.request
from pathlib import Path

SOURCE_URL = "https://iptv-org.github.io/iptv/countries/br.m3u"
OUT_FILE = Path(__file__).resolve().parent.parent / "canais.m3u"

RULES = [
    (r"GLOBO|TV VERDES MARES|RBS TV|EPTV|INTER TV|TV TEM|RPC |NSC TV|TV ANHANGUERA|TV BAHIA|TV LIBERAL|TV MIRANTE|TV SERGIPE|TV GAZETA ALAGOAS|REDE AMAZ", "⭐ Globo"),
    (r"RECORD", "⭐ Record"),
    (r"\bSBT\b|TV ARATU|TV JANGADEIRO|TV ALTEROSA", "⭐ SBT"),
    (r"\bBAND\b|BANDNEWS|BANDSPORTS", "⭐ Band"),
    (r"REDETV", "⭐ RedeTV"),
    (r"TELECINE", "⭐ Telecine"),
    (r"\bHBO\b", "⭐ HBO"),
    (r"SPORTV", "⭐ SporTV"),
    (r"PREMIERE", "⭐ Premiere"),
    (r"\bESPN\b", "⭐ ESPN"),
    (r"\bTNT\b|SPACE\b", "⭐ TNT"),
    (r"WARNER", "⭐ Warner"),
    (r"UNIVERSAL", "⭐ Universal"),
    (r"\bSONY\b", "⭐ Sony"),
    (r"DISCOVERY|ANIMAL PLANET|TLC\b|HGTV", "⭐ Discovery"),
    (r"HISTORY", "⭐ History"),
    (r"DISNEY", "⭐ Disney"),
    (r"\bAXN\b", "⭐ AXN"),
    (r"MEGAPIX", "⭐ Megapix"),
    (r"COMBATE", "⭐ Combate"),
    (r"CARTOON|TOONCAST|GLOOB|NICKELODEON|NICK |KIDS|INFANTIL|DESENHO|ANIMATION|CHILD", "🇧🇷 Infantil e Desenhos"),
    (r"MOVIES|CINE|FILME|PARAMOUNT|AMC\b|PLUTO.*CINE|ADRENALINA", "🇧🇷 Filmes e Séries"),
    (r"NEWS|NOTIC|JORNAL|CNN|JOVEM PAN|CANAL UOL|BLOOMBERG|CAMARA|SENADO|TV JUSTICA|TV BRASIL", "🇧🇷 Notícias"),
    (r"SPORT|ESPORT|FUTEBOL|CAZE|GOAT", "🇧🇷 Esportes"),
    (r"DOC|NAT GEO|NATIONAL GEOGRAPHIC|CURIOS|NATURE|SCIENCE|AGRO|EDUCA|CULTURA|FUTURA|TV ESCOLA", "🇧🇷 Documentários e Educação"),
    (r"RELIG|GOSPEL|NOVO TEMPO|CANCAO NOVA|TV APARECIDA|REDE VIDA|PAI ETERNO|RIT\b|EVANG|IGREJA|CATO", "🇧🇷 Religiosos"),
    (r"MUSIC|MULTISHOW|BIS\b|MTV|RADIO|RÁDIO", "🇧🇷 Música e Rádios"),
    (r"GENERAL|ENTERTAINMENT|LIFESTYLE|VARIED|COMEDY|SHOP|FOOD|COOK", "🇧🇷 Variedades"),
]

ORDER = [
    "⭐ Globo", "⭐ Record", "⭐ SBT", "⭐ Band", "⭐ RedeTV",
    "⭐ Telecine", "⭐ HBO", "⭐ Warner", "⭐ Universal", "⭐ Sony", "⭐ AXN", "⭐ Megapix", "⭐ TNT", "⭐ Disney",
    "⭐ SporTV", "⭐ Premiere", "⭐ ESPN", "⭐ Combate",
    "⭐ Discovery", "⭐ History",
    "🇧🇷 Notícias", "🇧🇷 Filmes e Séries", "🇧🇷 Esportes", "🇧🇷 Infantil e Desenhos",
    "🇧🇷 Documentários e Educação", "🇧🇷 TV Aberta e Regionais",
    "🇧🇷 Variedades", "🇧🇷 Religiosos", "🇧🇷 Música e Rádios",
]


def classify(name: str, orig_group: str) -> str:
    key = f"{name} {orig_group}".upper()
    for pattern, group in RULES:
        if re.search(pattern, key):
            return group
    return "🇧🇷 TV Aberta e Regionais"


def main() -> None:
    req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "NovaTV-Sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8", errors="replace")

    lines = raw.splitlines()
    channels = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("#EXTINF"):
            extinf = line
            url = ""
            j = i + 1
            while j < len(lines):
                cand = lines[j].strip()
                if cand and not cand.startswith("#"):
                    url = cand
                    i = j
                    break
                j += 1
            if url:
                name = extinf.split(",", 1)[1].strip() if "," in extinf else "Canal"
                m = re.search(r'group-title="([^"]*)"', extinf)
                orig_group = m.group(1) if m else ""
                group = classify(name, orig_group)
                if m:
                    new_extinf = re.sub(r'group-title="[^"]*"', f'group-title="{group}"', extinf)
                else:
                    new_extinf = re.sub(r"^#EXTINF:-1", f'#EXTINF:-1 group-title="{group}"', extinf)
                channels.append((group, name, new_extinf, url))
        i += 1

    if len(channels) < 50:
        raise RuntimeError(f"Lista suspeita: apenas {len(channels)} canais encontrados.")

    order_map = {g: idx for idx, g in enumerate(ORDER)}
    channels.sort(key=lambda c: (order_map.get(c[0], 999), c[1].lower()))

    out_lines = [
        "#EXTM3U",
        "#PLAYLIST:NovaTV - iptv-org Brasil organizado por emissora e categoria",
    ]
    for _, _, extinf, url in channels:
        out_lines.append(extinf)
        out_lines.append(url)

    OUT_FILE.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"Atualizado {OUT_FILE.name} com {len(channels)} canais organizados.")


if __name__ == "__main__":
    main()
