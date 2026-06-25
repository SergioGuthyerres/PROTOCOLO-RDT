"""
channel.py
----------
Canal nao confiavel: utilitarios para SIMULAR as falhas que o RDT 3.0 trata.

Cada falha classica de Kurose tem aqui uma operacao correspondente:
    - corromper(pkt) : erro de bit -> invalida o checksum
    - perder(pkt)    : perda de pacote/ACK -> "engole" o pacote (retorna None)

Manter essas simulacoes isoladas deixa o sender/receiver limpos: eles nunca
"sabem" que estao sendo testados.
"""

import copy


def corromper(packet):
    """
    Erro de bit: devolve uma COPIA do pacote com checksum invalido.

    Usamos copy para nao mutar o last_packet guardado pelo sender (essencial
    para que a retransmissao posterior saia integra).
    """
    danificado = copy.copy(packet)
    danificado.checksum = 9999  # valor que nao bate com o recalculado
    print("   ...(canal) bits corrompidos em transito...")
    return danificado


def perder(packet):
    """Perda na rede: o pacote some. Retorna None (nada chega do outro lado)."""
    print("   ...(canal) pacote perdido na rede...")
    return None
