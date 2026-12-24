# ⛽ Combustível RO

**Onde o combustível está mais barato em Rondônia, posto a posto e cidade a cidade, e como os preços se mexem a cada semana.**

[![CI](https://github.com/gabcrrstt/combustivel-ro/actions/workflows/ci.yml/badge.svg)](https://github.com/gabcrrstt/combustivel-ro/actions/workflows/ci.yml)
[![Atualizar preços](https://github.com/gabcrrstt/combustivel-ro/actions/workflows/update.yml/badge.svg)](https://github.com/gabcrrstt/combustivel-ro/actions/workflows/update.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776ab)
![Site estático](https://img.shields.io/badge/site-HTML%20%2B%20JS%20puro-2dd4bf)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-a78bfa)](LICENSE)

🔗 **Demo:** https://gabcrrstt.github.io/combustivel-ro/

<p>
  <img src="docs/screenshot-mobile.png" alt="Site no celular" width="260">
  <img src="docs/screenshot-desktop.png" alt="Ranking de postos no desktop" width="520">
</p>

> ⚠️ **Aviso:** os preços são os coletados pela ANP na data da pesquisa de cada posto e **podem ter mudado na bomba**. Confirme antes de abastecer.

## 📌 Sobre

A ANP pesquisa os preços de revenda toda semana, mas publica em planilhas grandes, uma por semana, com o país inteiro. Este projeto filtra só Rondônia e responde às perguntas de quem vai abastecer:

- qual posto da minha cidade está mais barato, e onde fica;
- minha cidade está acima ou abaixo da média do estado;
- o preço subiu ou caiu desde a semana passada;
- vale mais encher de gasolina ou de etanol.

**Só aparecem as cidades de Rondônia que a ANP pesquisa:** Ariquemes, Cacoal, Ji-Paraná, Pimenta Bueno, Porto Velho e Vilhena. Não há dados de outras cidades, e o projeto não estima nada para elas.

## ✨ Funcionalidades

- Escolha da cidade e do combustível (gasolina comum, gasolina aditivada, etanol, diesel S10, diesel S500, GLP 13 kg). O GNV entra sozinho se a ANP passar a publicar para Rondônia; hoje não há GNV nas planilhas de RO.
- Ranking dos postos do mais barato ao mais caro, com bandeira, endereço, bairro e a data da coleta de cada preço.
- Média da cidade contra a média de Rondônia, faixa de preço (mín. e máx.) e número de postos pesquisados.
- Variação semana a semana (R$ e %) para a cidade e para o estado. Se a semana anterior não existe no histórico, o site diz isso em vez de inventar um número.
- Histórico de preço médio semanal do estado e da cidade (6 meses, 1 ano ou tudo), em SVG, sem biblioteca de gráficos.
- Calculadora **gasolina ou etanol?** pela regra dos 70%: o etanol rende cerca de 70% do que rende a gasolina; se `preço do etanol ÷ preço da gasolina ≤ 0,70`, o etanol compensa. Os campos vêm preenchidos com a média da cidade e podem ser editados com os preços do posto onde você está.
- Layout pensado para celular primeiro.

## 🏗 Arquitetura

```mermaid
flowchart LR
    A[ANP: página das últimas semanas] -->|links dos .xlsx| B[combustivel_ro update]
    B -->|resumo semanal: médias e histórico| C[docs/data/history.json]
    B -->|revendas: preço por posto| D[docs/data/latest.json]
    C --> E[site estático em docs/]
    D --> E
    F[GitHub Actions: seg e qui] --> B
    F -->|commit só se houver semana nova| G[GitHub Pages]
```

Sem servidor e sem banco: o workflow `update.yml` roda duas vezes por semana (e sob demanda), baixa só as semanas que ainda não estão no `history.json`, regrava os JSON e **só faz commit se algo mudou**. Quando há commit, o mesmo workflow republica o site no GitHub Pages.

## 📥 Fontes de dados (exatamente quais arquivos)

Todas as informações vêm do **Levantamento de Preços de Combustíveis (LPC) da ANP**. A página de onde os arquivos são descobertos:

- [Levantamento de preços de combustíveis: últimas semanas pesquisadas](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/levantamento-de-precos-de-combustiveis-ultimas-semanas-pesquisadas)

Dela o projeto usa dois tipos de planilha semanal (`.xlsx`, em `.../precos/arquivos-lpc/<ano>/`):

| Arquivo | Exemplo (semana 13 a 19/12/2026) | Uso |
|---|---|---|
| **Resumo semanal** (`resumo_semanal_lpc_...xlsx`), abas `ESTADOS` e `MUNICIPIOS` | `resumo_semanal_lpc_2026-12-13_2026-12-19.xlsx` | Média, mínimo, máximo e nº de postos por produto, para Rondônia e para cada município. Alimenta cards, comparação cidade x estado, variação semanal e o histórico. |
| **Revendas** (`revendas_lpc_...xlsx`), aba `POSTOS REVENDEDORES` | `revendas_lpc_2026_12_13-2026_12_19.xlsx` | Preço por posto (CNPJ, nome, bandeira, endereço, bairro, produto, preço, data da coleta). Só a semana mais recente, para o ranking. |

Os nomes dos arquivos variam muito ao longo dos anos (`_`, `-`, `.`, sufixos), então o código não monta URLs: ele lê os links da página acima e identifica a semana pelo conteúdo da planilha.

**Histórico.** A página lista 214 semanas legíveis, de 06/08/2022 a 19/12/2026, que é o que o gráfico mostra. Cada semana vem do arquivo de resumo da própria semana. 14 planilhas de 2022 e 2023 estão em um formato `xlsx` "strict" que o `openpyxl` não abre e ficam de fora (estão em `skipped` no `history.json`), então o gráfico tem pequenas lacunas, ligadas por uma linha reta.

**Série Histórica de Preços de Combustíveis** ([ANP, dados abertos](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis), também em dados.gov.br) **não é usada.** São CSVs semestrais por posto, grandes, publicados com atraso e que repetem informação que os resumos semanais já trazem agregada. Ela serviria para estender o gráfico antes de 2022 (veja "Próximos passos").

**Licença dos dados.** O rodapé do gov.br informa que o conteúdo do site é publicado sob [Creative Commons Atribuição-SemDerivações 3.0](https://creativecommons.org/licenses/by-nd/3.0/deed.pt_BR). O projeto cita a fonte em todas as páginas, republica os valores como a ANP os divulgou e calcula médias, variações e rankings à parte. Projeto independente, sem vínculo com a ANP.

**Boas maneiras com a fonte:** `User-Agent` que identifica o repositório, 0,7 s entre downloads, nenhum arquivo é baixado duas vezes, e a execução normal baixa 2 arquivos por semana nova.

**Se a ANP estiver fora do ar**, o script mantém os últimos dados bons, não faz commit, e o site continua mostrando a data da pesquisa que tem.

## 🛠 Tecnologias

Python 3.12 (`openpyxl`, `requests`), `pytest`, `ruff`, HTML/CSS/JavaScript sem framework, SVG feito à mão, GitHub Actions e GitHub Pages. Fontes Sora, IBM Plex Sans e JetBrains Mono (Google Fonts).

## ▶ Como rodar

```bash
git clone https://github.com/gabcrrstt/combustivel-ro && cd combustivel-ro
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"

python -m combustivel_ro update      # baixa semanas novas da ANP e regrava docs/data/*.json
python -m http.server 8000 --bind 127.0.0.1 --directory docs   # abra http://127.0.0.1:8000
```

A primeira execução num clone sem `history.json` baixa as ~230 planilhas de resumo (cerca de 5 minutos). Com o `history.json` do repositório, só baixa o que for novo. `--max-new N` limita quantas semanas por execução e `--cache-dir` muda a pasta de cache.

## 🧪 Testes

```bash
ruff check . && ruff format --check src tests
pytest -q      # 13 testes
```

Os testes usam planilhas minúsculas em `tests/fixtures/` (geradas por `tests/make_fixtures.py`, com o mesmo layout da ANP), sem chamadas à rede. Cobrem leitura das planilhas (filtro de Rondônia, produtos fora da lista, preço vazio, CNPJ com zeros), variação semanal, deduplicação e lacunas de semana, montagem do `latest.json`, descoberta dos links e o fluxo de `update` (semana nova faz mudar os arquivos, segunda execução não muda nada, fonte fora do ar mantém os dados, planilha ilegível é pulada uma vez). O JavaScript do site (calculadora e gráfico) não tem teste automatizado.

## 📂 Estrutura

```
src/combustivel_ro/
  anp.py       descoberta e download dos arquivos
  parse.py     leitura das planilhas (resumo e revendas)
  build.py     variação semanal, histórico e latest.json
  products.py  nomes de produtos e cidades
  cli.py       python -m combustivel_ro update
tests/         pytest + fixtures
docs/          site estático (index.html, app.js, style.css)
docs/data/     history.json (todas as semanas) e latest.json (semana atual com postos)
.github/workflows/  ci.yml, update.yml, pages.yml
```

## 🗺 Próximos passos

- Ler os CSVs da Série Histórica para estender o gráfico antes de 2022.
- Abrir as 14 planilhas `strict` que hoje ficam de fora (ler o XML direto ou converter).
- Mostrar a variação por posto, comparando com a semana anterior.
- Link "como chegar" para cada posto.

## 👩‍💻 Autora

Gabrielly Cristine · [Portfólio](https://gabcrrstt.github.io/) · [GitHub @gabcrrstt](https://github.com/gabcrrstt)

<details>
<summary>🇬🇧 English summary</summary>

**Combustível RO** shows where fuel is cheapest in Rondônia (Brazil), by gas station and by city, and how prices change week to week. Data comes from the ANP weekly fuel price survey (public spreadsheets on gov.br/anp). The site ranks stations by price with address and survey date, compares city vs. state average, shows week-over-week change, a price history chart, and a "gasoline or ethanol?" calculator using the 70% rule. A scheduled GitHub Actions workflow downloads new survey weeks, rebuilds the JSON and commits only when there is a new week; the static site is served from GitHub Pages. Only the six Rondônia cities surveyed by ANP are available. Prices are from the survey date and may have changed at the pump. Python 3.12, plain JS, 13 pytest tests, MIT license.

</details>
