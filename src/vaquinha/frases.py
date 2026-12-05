"""Frases prontas da Vaquinha, por nicho (plano B quando a IA não está disponível).

Regras (iguais às da IA): até 6 palavras, sobre o produto, tom leve, sem emoji,
sem números, sem urgência e sem afirmar nada que o bot não sabe.
"""

POR_NICHO = {
    "celulares": [
        "Celular novo sem pesar no bolso.", "Hora de trocar de celular?",
        "O bolso aguenta esse celular.", "Seu celular velho pede aposentadoria.",
        "Upgrade sem assaltar o cofrinho.", "Chamada boa, preço melhor.",
        "Tela nova, cofrinho tranquilo.", "Smartphone que cabe no bolso.",
        "Troca de celular sem drama.", "A lupa aprovou esse aparelho.",
    ],
    "perfumes": [
        "Cheirando bem, gastando pouco.", "Cheiro de boa compra no ar.",
        "A lupa farejou esse perfume.", "Cofrinho gosta desse cheirinho.",
        "Presente que cheira a economia.", "Perfume de gente que economiza.",
        "Fragrância fina, bolso tranquilo.", "Cheirosa também é a economia.",
        "Perfume bom sem perder o juízo.", "Farejei esse e gostei.",
    ],
    "casa": [
        "Casa em ordem, cofrinho também.", "Lar doce lar, preço doce.",
        "Cozinha nova sem susto na conta.", "Utilidade que cabe no bolso.",
        "A casa agradece, o cofrinho também.", "Facilita a rotina, alivia a conta.",
        "Esse eu botava lá em casa.", "Casa arrumada gastando pouco.",
        "Praticidade em casa sem exagero.", "Pro lar, de olho no bolso.",
    ],
    "suplementos": [
        "Músculo forte, carteira inteira.", "Levanta peso, não o preço.",
        "Cofrinho também precisa de músculo.", "Hora de investir no shape.",
        "Treino pago, bolso protegido.", "Maromba econômica aprova.",
        "Shape em dia, conta também.", "Ganho de massa sem perder dinheiro.",
        "Suplemento sem pesar no bolso.", "Treinar é caro, suplementar não precisa.",
    ],
    "livros": [
        "Ler custa menos que parece.", "Leitura boa, cofrinho feliz.",
        "Páginas que cabem no bolso.", "Conhecimento que cabe no bolso.",
        "Vaca letrada aprova.", "Mais um para a estante.",
        "Investir em leitura, sem exagero.", "Uma boa leitura sem gastar muito.",
        "Estante nova, bolso tranquilo.", "A lupa também lê esse.",
    ],
    "comidas": [
        "Pra adoçar o dia gastando pouco.", "Despensa cheia, bolso tranquilo.",
        "Gostoso e sem pesar na conta.", "Cafezinho com preço bom.",
        "A vaca aprova esse lanchinho.", "Capricho barato pra despensa.",
        "Hora do lanche, hora de economizar.", "Mata a vontade, poupa o bolso.",
        "Pra despensa, de olho no preço.", "Comer bem sem gastar demais.",
    ],
    "jogos": [
        "Diversão sem zerar o cofrinho.", "Player bom sabe economizar.",
        "Joga mais, gasta menos.", "Fase nova, preço bom.",
        "Pro seu console, sem susto.", "Game over pro preço alto.",
        "Controle total do orçamento.", "Press start na economia.",
        "Gamer econômico aprova.", "Mais horas de jogo, menos gastos.",
    ],
    "beleza": [
        "Cuidado pessoal que cabe no bolso.", "Autocuidado sem gastar demais.",
        "Pele e bolso agradecem.", "Visual em dia, conta também.",
        "Barba feita, bolso preservado.", "Cabelo bonito, carteira tranquila.",
        "Cuidar de si custa menos aqui.", "Beleza com preço de vaca.",
        "Rotina de beleza sem susto.", "A lupa aprovou esse cuidado.",
    ],
    "geral": [
        "Tá barato, vai por mim.", "Meu cofrinho aprovou.", "Achei, farejei, trouxe.",
        "Dinheiro no bolso, produto na mão.", "Esse eu levaria.", "A lupa não mente.",
        "Cofrinho feliz, vaca feliz.", "Promoção que vale o pasto.", "Mão de vaca aprova.",
        "Barato sem ser ruim.", "Guardei a notícia pra você.", "Bom, bonito e baratinho.",
        "Pechincha confirmada.", "Preço bom, vale conferir.", "Dá pra economizar aqui.",
        "Já conferi a lupa.", "Seu bolso agradece.", "Passei o olho: vale.",
        "Vale cada centavo.", "Farejei e gostei.",
    ],
}

# Só usadas quando o desconto é real (a loja mostrou o preço antigo).
COM_DESCONTO = [
    "Desconto de verdade.", "A lupa confirmou o desconto.", "Preço caiu, cofrinho sorriu.",
    "Abaixo do preço de tabela.", "Desconto que a vaca aprova.", "Economia confirmada com a lupa.",
]

PALAVRAS = {
    "celulares": ("celular", "smartphone", "galaxy", "redmi", "iphone", "moto g", "poco"),
    "perfumes": ("perfume", "eau de", "parfum", "colônia", "colonia"),
    "suplementos": ("whey", "creatina", "creatine", "pré-treino", "pre-treino", "bcaa", "albumina"),
    "jogos": ("playstation", "ps5", "xbox", "nintendo", "dualsense", "headset", "jogo para"),
    "beleza": ("shampoo", "condicionador", "creme", "barbear", "hidratante", "sabonete", "pós-barba", "protetor solar"),
    "casa": ("air fryer", "fritadeira", "panela", "aspirador", "liquidificador", "cafeteira", "ventilador"),
    "comidas": ("cápsula", "capsula", "café", "achocolatado", "chocolate", "biscoito", "nescau"),
    "livros": ("livro", "capa comum", "capa dura", "kindle", "edição", "edicao"),
}


def inferir_nicho(nome: str) -> str:
    """Adivinha o nicho pelo nome do produto; 'geral' se não reconhecer."""
    n = nome.lower()
    for nicho, palavras in PALAVRAS.items():
        if any(p in n for p in palavras):
            return nicho
    return "geral"
