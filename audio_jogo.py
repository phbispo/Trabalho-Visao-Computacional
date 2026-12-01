"""Efeitos sintetizados com panorama estéreo pela posição da peça."""
import numpy as np


class AudioJogo:
    def __init__(self, habilitado):
        self.mixer = None
        if not habilitado:
            return
        try:
            from pygame import error, mixer, sndarray
        except ImportError:
            print("Áudio indisponível: instale pygame-ce.")
            return

        try:
            mixer.init(44100, -16, 2, 512)
        except error as erro:
            print(f"Áudio indisponível: {erro}")
            return

        self.mixer = mixer
        self.canais = [mixer.Channel(i) for i in range(4)]
        self.sons = {}
        for nome, notas, duracao, ganho in (
            ("pegar", (520, 760), 0.09, 0.22),
            ("arrastar", (155,), 0.075, 0.10),
            ("encaixar", (660, 880, 1100), 0.24, 0.24),
        ):
            partes = []
            for frequencia in notas:
                t = np.arange(round(44100 * duracao / len(notas))) / 44100
                envelope = np.sin(np.pi * np.arange(len(t)) / (len(t) - 1)) ** 2
                partes.append(np.sin(2 * np.pi * frequencia * t) * envelope)
            onda = (np.concatenate(partes) * (32767 * ganho)).astype(np.int16)
            self.sons[nome] = sndarray.make_sound(np.repeat(onda[:, None], 2, axis=1))

    def tocar(self, eventos, largura):
        if self.mixer is None:
            return
        for nome, jogador, x in eventos:
            canal = self.canais[2 * jogador + int(nome == "arrastar")]
            if nome == "arrastar" and canal.get_busy():
                continue
            pan = max(0.0, min(x / largura, 1.0))
            canal.play(self.sons[nome])
            canal.set_volume((1 - pan) ** 0.5, pan ** 0.5)

    def fechar(self):
        if self.mixer is not None:
            self.mixer.quit()
