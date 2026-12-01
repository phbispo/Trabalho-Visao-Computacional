# /// script
# requires-python = ">=3.10"
# dependencies = ["mediapipe", "opencv-python", "numpy", "pillow", "pygame-ce"]
# ///
"""Quebra-Cabeça Interativo com Visão Computacional (MediaPipe Hand Landmarker)."""
import cv2
import numpy as np
from PIL import Image, ImageOps

from audio_jogo import AudioJogo
from logica import (
    CursorMao, DefinicaoFase, FASES_PADRAO, IdentificadorMaos, JogoQuebraCabeca, dist, razao_pinca,
)
from maos import (
    INDICADOR_PONTA, MEDIO_BASE, MEDIO_PONTA, POLEGAR_PONTA, PULSO,
    Rastreador, Saida, argumentos, desenhar_mao, fonte_de,
)
from visual import (
    GerenciadorPecasVisuais, TextoRender, desenhar_botoes, desenhar_cursor_mao,
    desenhar_hud_completo, desenhar_particulas, desenhar_pecas, desenhar_tabuleiro,
)


def opcoes(parser):
    parser.add_argument("--fase", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--coop", action="store_true", help="Ativa duas mãos e peças rotacionadas")
    parser.add_argument("--grade", type=int, choices=(4, 5), default=4,
                        help="Lado da grade cooperativa (4 = 16, 5 = 25 peças)")
    parser.add_argument("--rotacao", action="store_true", help="Ativa rotação também no modo individual")
    parser.add_argument("--sem-som", action="store_true")


def escolher_foto():
    from tkinter import Tk, filedialog

    janela = Tk()
    try:
        janela.withdraw()
        janela.attributes("-topmost", True)
        caminho = filedialog.askopenfilename(parent=janela, title="Escolha uma imagem")
        if not caminho:
            return None
        with Image.open(caminho) as arquivo:
            foto = ImageOps.exif_transpose(arquivo).convert("RGB")
            foto = ImageOps.fit(foto, (600, 600), method=Image.Resampling.LANCZOS)
            return cv2.cvtColor(np.asarray(foto), cv2.COLOR_RGB2BGR)
    finally:
        janela.destroy()


def aplicar_foto(jogo, visuais, imagem):
    h, w = imagem.shape[:2]
    lado = min(h, w)
    x, y = (w - lado) // 2, (h - lado) // 2
    foto = cv2.resize(imagem[y:y + lado, x:x + lado], (600, 600))
    visuais.definir_foto(foto)
    fase = jogo.fase_atual
    jogo.fases = [DefinicaoFase(1, f"Foto personalizada ({fase.colunas}x{fase.linhas})", "foto",
                              fase.linhas, fase.colunas)]
    jogo.pontos = 0
    jogo.tempo_total = 0.0
    jogo.iniciar_fase(0)


def atualizar_cursor(cursor, mao, t):
    if mao is None:
        cursor.atualizar(None, None, t)
        return
    polegar = mao[POLEGAR_PONTA]
    ponto = tuple((polegar + mao[INDICADOR_PONTA]) / 2)
    palma = max(dist(mao[PULSO], mao[MEDIO_BASE]), 1e-5)
    cursor.atualizar(ponto, razao_pinca(mao), t, dist(polegar, mao[MEDIO_PONTA]) / palma)


def main():
    args = argumentos(__doc__.splitlines()[0], extras=opcoes)
    quantidade = 2 if args.coop else 1
    rastreador = Rastreador(num_maos=quantidade, confianca=0.35)
    identificador = IdentificadorMaos(quantidade)
    cursores = [CursorMao() for _ in range(quantidade)]
    visuais = GerenciadorPecasVisuais()
    texto = TextoRender()
    saida = Saida(args, "Quebra-Cabeca Interativo com Visao Computacional")
    audio = AudioJogo(not args.sem_som and not args.saida)
    fases = FASES_PADRAO
    if args.coop:
        grade = args.grade
        fases = [DefinicaoFase(f.numero, f"Cooperativo · {grade}x{grade} · {f.titulo.split(': ', 1)[-1].split(' (')[0]}",
                               f.imagem_nome, grade, grade) for f in fases]

    jogo = None
    esqueleto = True
    depurar = True
    t_ant = 0.0
    fps = 30.0
    taxa_deteccao = 1.0
    mensagem = ""
    mensagem_ate = 0.0

    try:
        for numero_quadro, (original, t) in enumerate(fonte_de(args), 1):
            if args.max_quadros and numero_quadro > args.max_quadros:
                break

            h, w = original.shape[:2]
            if jogo is None:
                jogo = JogoQuebraCabeca(w, h, fases, rotacionar=args.rotacao or args.coop,
                                       fotos=not args.saida)
                if args.fase != 1:
                    jogo.iniciar_fase(args.fase - 1)
                if args.video:
                    jogo.botoes = [b for b in jogo.botoes if b.id != "capturar"]

            dt = min(max(t - t_ant, 1e-3), 0.1)
            fps = 0.90 * fps + 0.10 / dt
            t_ant = t

            deteccoes = rastreador.processar(original, t)
            maos = identificador.associar(deteccoes, t) if args.coop else [next(iter(deteccoes), None)]
            taxa_deteccao = 0.96 * taxa_deteccao + 0.04 * bool(deteccoes)
            for cursor, mao in zip(cursores, maos):
                atualizar_cursor(cursor, mao, t)
            jogo.atualizar_maos(cursores, t, dt)
            audio.tocar(jogo.eventos_sonoros, w)

            quadro = (original * 0.58).astype(np.uint8)
            if esqueleto:
                for mao in deteccoes:
                    desenhar_mao(quadro, mao)

            desenhar_tabuleiro(quadro, jogo, visuais)
            desenhar_pecas(quadro, jogo, visuais, [cursor.pos for cursor in cursores])
            desenhar_particulas(quadro, jogo.particulas, t)
            desenhar_botoes(quadro, [
                botao for botao in jogo.botoes
                if botao.id != "proxima" or jogo.estado == "fase_concluida"
            ], texto)
            for i, cursor in enumerate(cursores):
                desenhar_cursor_mao(quadro, cursor.pos, cursor.pinçando, i in jogo.ativas,
                                    cursor.razao_atual, jogador=i + 1)
            desenhar_hud_completo(quadro, jogo, texto, bool(deteccoes), cursores[0].pos,
                                  fps, depurar, taxa_deteccao)
            if t < mensagem_ate:
                texto.add(mensagem, (w // 2, h * 0.18), tamanho=17, ancora="mm", cor=(255, 220, 120))
            texto.desenhar(quadro)
            if not saida.mostrar(quadro):
                break

            tecla = saida.tecla
            acao = jogo.acao_pendente or {ord("c"): "capturar", ord("o"): "carregar"}.get(tecla)
            jogo.acao_pendente = None

            if acao == "capturar" and not args.video:
                aplicar_foto(jogo, visuais, original)
            elif acao == "carregar":
                try:
                    foto = escolher_foto()
                    if foto is not None:
                        aplicar_foto(jogo, visuais, foto)
                except Exception as erro:
                    print(f"Falha ao abrir imagem: {erro}")
                    mensagem = "Não foi possível abrir a imagem."
                    mensagem_ate = t + 4
            elif tecla == ord("e"):
                esqueleto = not esqueleto
            elif tecla == ord("d"):
                depurar = not depurar
            elif tecla == ord("r"):
                jogo.iniciar_fase(jogo.fase_idx)
            elif tecla == ord("h"):
                jogo.mostrar_dica = not jogo.mostrar_dica
            elif tecla == ord("b"):
                jogo.embaralhar_pecas_soltas()
            elif tecla == ord("n") and jogo.fase_idx + 1 < len(jogo.fases):
                jogo.iniciar_fase(jogo.fase_idx + 1)
    finally:
        audio.fechar()
        rastreador.detector.close()
        saida.fechar()


if __name__ == "__main__":
    main()
