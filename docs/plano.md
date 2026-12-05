# Plano de construção: bot da Vaquinha

| # | Etapa | Arquivo | Status |
|---|-------|---------|--------|
| 1 | Base de dados (fila, postados, contagem do dia) | `src/vaquinha/estado.py` | feito |
| 2 | Formato da legenda | `formato.py` | feito |
| 3 | Leitura de mensagens e identificação de loja | `parser.py` | feito |
| 4 | Agenda (8h–22h, 20 posts/dia) | `agenda.py` | feito |
| 5 | Foto, nome, preço e frase de gancho | `produto.py`, `gancho.py`, `afiliado.py` | feito |
| 6 | Integração com Telegram | `telegram.py`, `main.py` | feito |
| 7 | Shopee automática (API oficial) | `shopee.py` | feito, **falta validar com chaves reais** |
| 8 | Guia final + workflow | `docs/guia-passo-a-passo.md`, `.github/workflows/bot.yml` | feito |

## Como funciona
A cada 30 min o GitHub Actions roda um ciclo (`python -m vaquinha.main`):
1. Lê as mensagens novas enviadas ao bot (só do dono) e põe os links na fila.
2. Se a fila está baixa, busca ofertas da Shopee pela API (nota ≥ 4,5 e desconto ≥ 20%).
3. A agenda diz quantos posts saem agora (1 por ciclo, máx. 20/dia, 8h–22h Brasília).
4. Para cada post: lê foto/nome/preço, aplica o link de afiliado, pede a frase à IA
   (Haiku, com plano B de frases prontas) e publica no canal.
5. Salva `data/estado.json` no repositório (é como o bot "lembra" entre ciclos).

## Fases
- **Fase 1 (agora):** você envia links Amazon/Mercado Livre ao bot; Shopee é automática.
- **Fase 2:** depois das 3 primeiras vendas liberam a API da Amazon (PA-API);
  aí entra a busca automática da Amazon.

## Limites conhecidos
- Amazon e Mercado Livre às vezes bloqueiam leitura de página; nesse caso o bot
  avisa "não consegui ler esse produto" e você manda outro link.
- Mercado Livre: o link de afiliado usa os parâmetros `matt_tool`/`matt_word`
  do seu painel de afiliados; confira no painel se o formato mudou.
- Shopee: a consulta GraphQL segue a documentação pública; valide com
  `python -m vaquinha.shopee` assim que tiver as chaves.
- Estado no Git: a cada ciclo com mudança há um commit. Repositório público
  mostra a fila (só links de produtos).
- Custo: GitHub Actions grátis em repositório público; IA Haiku ≈ R$ 1/mês.
