# Quebra-Cabeça Interativo com Visão Computacional (MediaPipe Hand Landmarker)

Trabalho prático da disciplina de **Visão Computacional** — Conceito 2 (C2)  
Prof. Gabriel Soares Baptista — Computação — FAESA

---

## 🎯 Visão Geral do Projeto

O **Quebra-Cabeça Interativo** é um jogo em tempo real controlado inteiramente por gestos da mão capturados por câmera ou vídeo. Utilizando o **MediaPipe Hand Landmarker (API Tasks)**, a aplicação interpreta as articulações dos dedos para permitir que o usuário:

1. **Pegue as peças** da bandeja à esquerda unindo a ponta do polegar à ponta do indicador (gesto de pinça);
2. **Arraste as peças** pelo ar com movimento natural e suavizado;
3. **Encaixe as peças** no tabuleiro à direita via **Snap Magnético**, travando-as na posição correta com efeitos comemorativos de partículas;
4. **Avance por fases progressivas** com diferentes temas e níveis de dificuldade:
   - **Fase 1:** Espaço Cósmico (Grade 2x2 — 4 peças grandes)
   - **Fase 2:** Floresta Mágica (Grade 3x2 — 6 peças médias)
   - **Fase 3:** Robô Futurista (Grade 3x3 — 9 peças)

---

## 📋 Atendimento aos Requisitos da Avaliação (C2)

| Requisito do Edital | Como foi implementado no projeto |
|---|---|
| **Regra de interação definida pela equipe** | Medição da **razão da pinça** entre o polegar (landmark 4) e indicador (landmark 8) normalizada pela palma (landmarks 0 e 9). Implementação de **máquina de estados com histerese** (liga em `< 0.32` e desliga em `> 0.52`) e **debounce de 2 quadros**, além de **Snap Magnético** por distância euclidiana ao slot correspondente. |
| **Estado que evolui ao longo do tempo** | Máquina de estados (`jogando` → `fase_concluida` → `vitoria`), cronômetro de fase e total, pontuação progressiva com bônus por velocidade, contagem de peças encaixadas/restantes e progressão entre 3 fases distintas. |
| **Resposta visual que expressa entendimento** | Cursor interativo com mudança de cor e forma (verde quando livre, anel contraído dourado quando em pinça), efeito de **hover** iluminado nas peças, efeito de **elevação 3D com sombra projetada** ao segurar peças, explosão de partículas douradas/esmeralda no encaixe correto, gabarito translúcido na função "Dica", botões com indicador circular de *dwell click* e HUD completo. |
| **Comportamento para perda de detecção** | **Tolerância a oclusões curtas** (< 0.40s) mantendo a peça estável; **liberação segura sem teletransporte** em perdas longas (> 0.40s); aviso em tela *"Mostre a mão para a câmera"* quando nenhuma mão estiver presente. |
| **Separação em camadas recomendada** | Código desacoplado em `maos.py` (visão/câmera), `logica.py` (regras puras sem OpenCV/MediaPipe), `visual.py` (renderização e tipografia com Pillow) e `quebra_cabeca.py` (game loop principal). |

---

## 🚀 Como Executar

### 1. Instalação das Dependências

Certifique-se de ter o Python 3.10 ou superior instalado:

```bash
pip install -r requirements.txt
```

*(Dependências: `mediapipe`, `opencv-python`, `numpy`, `pillow` e `pygame-ce`)*

O modelo `hand_landmarker.task` já se encontra na raiz do projeto (ou será baixado automaticamente se ausente).

### 2. Executando o Jogo

**Com Webcam (modo padrão interativo):**
```bash
python quebra_cabeca.py
```

**Com um arquivo de vídeo (para testes ou apresentação pré-gravada):**
```bash
python quebra_cabeca.py --video seu_video.mp4
```

**Gravar a partida diretamente em arquivo MP4 (modo headless para entrega/vídeo):**
```bash
python quebra_cabeca.py --saida demonstracao.mp4
```

**Selecionar fase inicial ou câmera específica:**
```bash
python quebra_cabeca.py --fase 2 --camera 1 --largura 960 --fps 60
```

---

## 🎮 Controles e Interação

### Gestos com a Mão:
- **Pinça (Polegar + Indicador juntos):** Pega a peça que estiver sob o cursor ou aciona botões da interface.
- **Mão Aberta (Dedos afastados):** Solta a peça que está sendo segurada.
- **Permanência (Dwell Click):** Manter a mão parada sobre um botão por 1.0s o ativa automaticamente.

### Teclas de Atalho:
- `q` ou `ESC`: Encerra o jogo.
- `e`: Mostra / oculta o esqueleto da mão e articulações do MediaPipe.
- `d`: Mostra / oculta os dados de depuração em tempo real (FPS, status e taxa de detecção).
- `h`: Liga / desliga a **Dica translúcida (Gabarito)** no tabuleiro.
- `b`: **Embaralha** as peças soltas na bandeja lateral.
- `r`: Reinicia a fase atual.
- `n`: Avança diretamente para a próxima fase.

---

## 🧪 Testes Automatizados (Sem Câmera)

Toda a lógica pura do jogo foi estruturada em `logica.py` sem chamadas de câmera ou OpenCV, permitindo testes sintéticos determinísticos rápidos:

```bash
python testes.py
```

A bateria cobre os comportamentos abaixo:
1. Cálculo de distância euclidiana 2D;
2. Razão normalizada da pinça invariante à profundidade;
3. Suavização exponencial do cursor da mão;
4. Histerese e debounce contra falsos disparos da pinça;
5. Mecânica de pegar, arrastar e seguir o cursor com offset relativo;
6. Snap magnético e emissão de partículas ao soltar próximo do slot;
7. Rejeição de encaixe e preservação de estado ao soltar longe;
8. Tolerância a perdas breves de visão (< 0.40s);
9. Soltura segura e prevenção de teletransporte em perdas longas (> 0.40s);
10. Transição de estados entre fases e acionamento de botões virtuais por pinça e dwell.

---

## 🏗️ Arquitetura do Software

```
TrabalhoDeepLearning/
├── hand_landmarker.task     # Modelo pré-treinado MediaPipe Tasks (8 MB)
├── requirements.txt         # mediapipe, opencv-python, numpy, pillow, pygame-ce
├── maos.py                  # Camada 1: Câmera, MediaPipe Tasks, rastreamento e esqueleto
├── logica.py                # Camada 2 e 3: Regras puras, geometria, snap magnético e estados
├── visual.py                # Camada 4: Fatiamento de peças, sombras, partículas, botões e HUD
├── quebra_cabeca.py         # Laço principal (Game Loop) integrando as 4 camadas
├── audio_jogo.py            # Síntese e posicionamento estéreo dos efeitos
├── testes.py                # Testes unitários automatizados da lógica pura
├── gerar_assets.py          # Script gerador das artes originais em alta resolução
└── assets/                  # Ilustrações temáticas completas das fases
    ├── puzzle_espaco.png    # Fase 1: Espaço Cósmico (2x2)
    ├── puzzle_floresta.png  # Fase 2: Floresta Mágica (3x2)
    └── puzzle_robot.png     # Fase 3: Robô Futurista (3x3)
```

---

## Evolução no Conceito 3 (C3)

```bash
python quebra_cabeca.py --rotacao         # Modo individual com rotação
python quebra_cabeca.py --coop --grade 4  # Duas mãos, 16 peças
python quebra_cabeca.py --coop --grade 5  # Duas mãos, 25 peças
```

- **Rotação.** As peças começam em 90°, 180° ou 270°. Pegue com a pinça entre polegar e indicador, mantenha a pinça e toque o polegar com o dedo médio para girar 90° no sentido horário. Afaste o dedo médio antes de repetir. Solte a peça com a orientação correta perto do seu slot para encaixar.
- **Cooperativo.** Duas pessoas podem jogar na mesma câmera, cada uma usando uma mão. Os cursores são numerados e cada jogador pode segurar sua própria peça. `--fase` seleciona a imagem inicial.
- **Fotos.** Acione **Capturar [C]** para usar o quadro da webcam ou **Carregar [O]** para escolher um arquivo de imagem. Os botões respondem a pinça ou permanência do cursor. A foto é recortada ao centro e inicia uma partida com a grade do momento. O seletor usa Tkinter, incluído no instalador padrão do Python para Windows.
- **Áudio.** Os sons de pegar, arrastar e encaixar são sintetizados e posicionados no estéreo conforme a posição horizontal da peça. Use `--sem-som` para silenciar. A saída MP4 do OpenCV grava apenas vídeo.

Os testes sem câmera também cobrem o encaixe com orientação correta, a exclusividade das peças e a associação das mãos quando muda a ordem das detecções.
