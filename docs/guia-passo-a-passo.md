# Guia passo a passo (para quem começa do zero)

Faça na ordem. Anote cada chave num bloco de notas **seu**; nunca cole chaves
em arquivos do repositório nem em conversas públicas.

## 1. Bot e canal no Telegram
1. No Telegram, procure **@BotFather** → `/newbot` → nome "Vaquinha das Promoções"
   → usuário terminando em `bot` (ex.: `vaquinha_promo_bot`).
   Ele entrega o **token**. Guarde: é o `TELEGRAM_BOT_TOKEN`.
2. Crie um **canal público**: Novo canal → nome "vaquinha das promoções" →
   link `t.me/vaquinhapromo`.
3. Canal → Administradores → Adicionar → escolha seu bot → deixe a permissão
   **Postar mensagens**.
4. Descubra seu **ID de chat**: mande qualquer mensagem para **@userinfobot**.
   O número que ele responde é o `TELEGRAM_DONO_ID`.
5. Abra o seu bot e toque em **Iniciar** (senão ele não pode te responder).

## 2. Contas de afiliado
### Shopee (automática desde o início)
1. Entre em **affiliate.shopee.com.br** com sua conta Shopee e conclua o cadastro.
2. Procure a área **Open API / API de Afiliados** e crie um app.
3. Guarde o **App ID** (`SHOPEE_APP_ID`) e a **Secret** (`SHOPEE_SECRET`).

### Amazon (manual na fase 1)
1. Cadastre-se no **Associados Amazon Brasil** (afiliados.amazon.com.br)
   com o link do canal como seu "site".
2. Guarde o **ID de rastreamento**, algo como `vaquinha-20` (`AMAZON_TAG`).
3. Você tem ~180 dias para fazer **3 vendas qualificadas**; depois disso a conta é
   revisada. Só depois liberam a API para busca automática (fase 2).

### Mercado Livre
1. Cadastre-se no **Programa de Afiliados** do Mercado Livre.
2. No painel, pegue seu `matt_tool` e `matt_word` (aparecem num link de afiliado
   gerado pelo painel). Guarde como `ML_MATT_TOOL` e `ML_MATT_WORD`.

## 3. Chave da IA (frases de gancho)
1. Crie conta em **console.anthropic.com**, adicione uns US$ 5 de crédito.
2. Gere uma chave de API → `ANTHROPIC_API_KEY`. Sem ela o bot usa frases prontas.

## 4. Repositório no GitHub
1. Crie um repositório **público** (ex.: `vaquinha-promo`) e suba este projeto.
2. Settings → Secrets and variables → Actions → **New repository secret**, um para cada:
   `TELEGRAM_BOT_TOKEN`, `TELEGRAM_DONO_ID`, `ANTHROPIC_API_KEY`, `AMAZON_TAG`,
   `ML_MATT_TOOL`, `ML_MATT_WORD`, `SHOPEE_APP_ID`, `SHOPEE_SECRET`.
   (Pode deixar em branco os de lojas que ainda não tem.)
3. Aba **Variables** → `TELEGRAM_CANAL` = `@vaquinhapromo`.
4. Settings → Actions → General → Workflow permissions → **Read and write**.
5. Aba **Actions** → "vaquinha-bot" → **Run workflow** para testar na hora.

## 4b. Listas por nicho
Nichos: `celulares`, `perfumes`, `casa`, `suplementos` (maromba), `livros`, `comidas`, `jogos`, `beleza`.
- **Pelo chat do bot:** `/add celulares <link>` (aceita vários links na mesma mensagem). `/listas` mostra quantos há em cada nicho.
- **Ou no GitHub:** edite `listas/<nicho>.txt`, um link por linha.
- Quando você não tem nada seu na fila, o bot pega o próximo link da lista (rodando entre os nichos),
  **lê o preço do dia** e só posta se conseguir ler. O mesmo produto só volta depois de 14 dias.
- Se não conseguir ler o preço, o produto é pulado e tentado de novo no dia seguinte.

## 5. Usando no dia a dia
- Achou uma promoção na Amazon ou Mercado Livre? **Cole o link no chat do bot.**
  Ele responde "Na fila" e publica no próximo horário livre.
- Shopee vem sozinha.
- Link de loja desconhecida o bot recusa. Produto ilegível: ele avisa.

## 6. Testar antes de ligar
No computador: `pip install -r requirements.txt && python -m pytest`.
Simulação sem enviar nada: `DRY_RUN=1 PYTHONPATH=src python -m vaquinha.main`.

## Regras das lojas (importante)
- Sempre avise que é link de afiliado (a legenda já faz isso).
- Amazon: não use o link de afiliado em e-mail nem esconda o preço desatualizado.
  Preço pode mudar; não prometa valor fixo.
- Não faça cadastro em nome de outra pessoa e não compre pelos seus próprios links.
