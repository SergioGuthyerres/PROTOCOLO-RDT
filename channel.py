"""
channel.py
==========
O "canal nao confiavel". Em vez de mandar o pacote direto pelo socket, passamos
por aqui, onde a rede pode, com certa probabilidade:

    - PERDER o pacote   (ele simplesmente nao e enviado)
    - CORROMPER o pacote (trocamos alguns bits, o checksum nao vai mais bater)

Isso simula, de forma controlada, as falhas que o RDT 3.0 precisa tratar. As
probabilidades sao escolhidas por quem roda o programa (ver sender.py / receiver.py).

Uma unica funcao faz tudo: enviar_pelo_canal(...).
"""

import random

from packet import Packet, to_bytes


def _corromper(pkt):
    """Estraga os dados do pacote SEM mexer no checksum -> eles deixam de bater."""
    dados_estragados = pkt.data + "#"  # qualquer alteracao serve
    return Packet(pkt.seq, dados_estragados, pkt.checksum)


def enviar_pelo_canal(sock, pkt, destino, prob_perda=0.0, prob_corrupcao=0.0, rotulo="pkt"):
    """
    Envia 'pkt' para 'destino' usando o socket, mas antes deixa a rede "agir":

        sock          -> socket UDP ja aberto
        destino       -> tupla (ip, porta) do outro lado
        prob_perda    -> chance (0.0 a 1.0) de o pacote sumir
        prob_corrupcao-> chance (0.0 a 1.0) de o pacote chegar corrompido
        rotulo        -> so um nome para os logs ("pkt" ou "ACK")
    """
    # 1) A rede pode engolir o pacote.
    if random.random() < prob_perda:
        print(f"   [canal] {rotulo} seq={pkt.seq} foi PERDIDO na rede")
        return

    # 2) A rede pode corromper os bits.
    if random.random() < prob_corrupcao:
        pkt = _corromper(pkt)
        print(f"   [canal] {rotulo} seq={pkt.seq} foi CORROMPIDO na rede")

    # 3) Caso contrario (ou ja corrompido), segue viagem.
    sock.sendto(to_bytes(pkt), destino)
