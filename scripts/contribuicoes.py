"""Gera assets/contribuicoes-escuro.svg e assets/contribuicoes-claro.svg a partir do gráfico público de contribuições do GitHub.

Uso: python scripts/contribuicoes.py renanctdev
Só usa a biblioteca padrão do Python.
"""
import datetime as dt
import html
import re
import sys
import urllib.request

# Duas versões, sem moldura: uma para o tema escuro do GitHub e outra para o claro.
TEMAS = {
    "escuro": {
        "cores": ["#161d2a", "#22355a", "#33548f", "#5a86cc", "#a6c6f5"],
        "forte": "#e6eaf2", "fraco": "#7d8697", "rodape": "#4b5568",
    },
    "claro": {
        "cores": ["#ebeff5", "#c6d8f5", "#8fb3eb", "#4d82d1", "#1f56a8"],
        "forte": "#1f2328", "fraco": "#59636e", "rodape": "#8c959f",
    },
}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
FONTE = 'ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace'


def baixar(usuario):
    url = f"https://github.com/users/{usuario}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "contribuicoes-svg"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def ler(pagina):
    dias = []
    for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", pagina):
        data = re.search(r'data-date="([\d-]+)"', tag)
        nivel = re.search(r'data-level="(\d)"', tag)
        if data and nivel:
            dias.append((dt.date.fromisoformat(data.group(1)), int(nivel.group(1))))
    dias.sort()
    m = re.search(r"([\d,.]+)\s+contributions?\s+in the last year", pagina)
    total = int(re.sub(r"[,.]", "", m.group(1))) if m else None
    return dias, total


def svg(dias, total, tema):
    CORES = tema["cores"]
    forte, fraco, rodape = tema["forte"], tema["fraco"], tema["rodape"]
    W, H = 860, 250
    cel, gap = 11, 3
    passo = cel + gap
    x0, y0 = 72, 92
    inicio = dias[0][0] - dt.timedelta(days=(dias[0][0].weekday() + 1) % 7)
    partes = []
    mes_anterior = None
    semanas = 0
    for data, nivel in dias:
        semana = (data - inicio).days // 7
        linha = (data.weekday() + 1) % 7
        semanas = max(semanas, semana + 1)
        x, y = x0 + semana * passo, y0 + linha * passo
        atraso = 0.3 + semana * 0.018
        titulo = f"{data.day:02d}/{data.month:02d}/{data.year}"
        partes.append(
            f'<rect x="{x}" y="{y}" width="{cel}" height="{cel}" rx="2.5" fill="{CORES[nivel]}" opacity="0">'
            f"<title>{titulo}</title>"
            f'<animate attributeName="opacity" to="1" begin="{atraso:.2f}s" dur="0.4s" fill="freeze"/></rect>'
        )
        if linha == 0 and data.month != mes_anterior and data.day <= 7:
            partes.append(f'<text x="{x}" y="{y0 - 10}" class="mes">{MESES[data.month - 1]}</text>')
            mes_anterior = data.month
    for linha, nome in ((1, "seg"), (3, "qua"), (5, "sex")):
        partes.append(f'<text x="{x0 - 8}" y="{y0 + linha * passo + 9}" class="dia" text-anchor="end">{nome}</text>')
    lx = x0 + semanas * passo - 5 * passo - 40
    legenda = [f'<text x="{lx - 8}" y="{y0 + 7 * passo + 30}" class="dia" text-anchor="end">menos</text>']
    for i, cor in enumerate(CORES):
        legenda.append(f'<rect x="{lx + i * passo}" y="{y0 + 7 * passo + 21}" width="{cel}" height="{cel}" rx="2.5" fill="{cor}"/>')
    legenda.append(f'<text x="{lx + 5 * passo + 6}" y="{y0 + 7 * passo + 30}" class="dia">mais</text>')
    total_txt = f"{total:,}".replace(",", ".") if total is not None else str(sum(1 for _, n in dias if n))
    icone = (
        f'<g fill="none" stroke="{fraco}" stroke-width="1.6" stroke-linejoin="round">'
        '<rect x="30" y="34" width="5" height="10"/><rect x="37" y="28" width="5" height="16"/><rect x="44" y="31" width="5" height="13"/></g>'
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Contribuições no GitHub</title>
<desc id="d">{html.escape(total_txt)} contribuições no último ano, em um mapa de calor azul com uma célula por dia.</desc>
<style>.tt{{font:700 17px {FONTE};fill:{forte}}}.tot{{font:500 13px {FONTE};fill:{fraco}}}.mes,.dia{{font:500 10.5px {FONTE};fill:{fraco}}}.ft{{font:500 11px {FONTE};fill:{rodape}}}</style>
{icone}
<text x="60" y="44" class="tt">Contribuições</text>
<text x="{W - 30}" y="44" class="tot" text-anchor="end"><tspan fill="{forte}" font-weight="700">{total_txt}</tspan> no último ano</text>
{''.join(partes)}
<text x="30" y="{y0 + 7 * passo + 30}" class="ft">últimas {semanas} semanas · atualizado em {dt.date.today().strftime('%d/%m/%Y')}</text>
{''.join(legenda)}
</svg>
"""


def main():
    usuario = sys.argv[1] if len(sys.argv) > 1 else "renanctdev"
    dias, total = ler(baixar(usuario))
    if not dias:
        sys.exit("Não achei os dias no gráfico de contribuições. O GitHub pode ter mudado a página.")
    for nome, tema in TEMAS.items():
        with open(f"assets/contribuicoes-{nome}.svg", "w", encoding="utf-8") as f:
            f.write(svg(dias, total, tema))
    print(f"{len(dias)} dias, total {total}")


if __name__ == "__main__":
    main()
