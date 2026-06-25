"""
packet.py
=========
O pacote do RDT 3.0 e as funcoes para empacotar / desempacotar.

Um pacote tem 3 campos (a "anatomia" descrita por Kurose):
    seq      -> numero de sequencia: 0 ou 1 (o "bit alternante")
    checksum -> numero que protege os dados contra corrupcao
    data     -> o conteudo (payload) ou a palavra "ACK"

Como os dados viajam pela rede como BYTES, usamos um formato de texto bem
simples para mandar no fio:

    "seq|checksum|data"     ex.:  "0|853|Ola mundo"

E so separar por "|" do outro lado para remontar o pacote.
"""


def compute_checksum(seq, data):
    """
    Checksum DIDATICO: soma o codigo ASCII de cada letra + o numero de sequencia.
    Nao e seguro (o ideal seria um CRC), mas e otimo para enxergar o mecanismo:
    se UM caractere dos dados mudar, a soma muda e o receptor percebe.
    """
    return sum(ord(letra) for letra in data) + seq


class Packet:
    """Um pacote que viaja pelo canal (pode ser de dados ou um ACK)."""

    def __init__(self, seq, data, checksum):
        self.seq = seq            # 0 ou 1
        self.data = data          # texto da mensagem (ou "ACK")
        self.checksum = checksum  # valor que veio junto do pacote

    def __repr__(self):
        return f"Packet(seq={self.seq}, data='{self.data}', checksum={self.checksum})"


def make_packet(seq, data):
    """Cria um pacote ja com o checksum certo calculado."""
    return Packet(seq, data, compute_checksum(seq, data))


def is_corrupt(pkt):
    """
    True se o pacote chegou corrompido.
    Recalculamos o checksum a partir dos dados recebidos e comparamos com o
    checksum que veio dentro do pacote. Se forem diferentes, algo mudou no
    meio do caminho.
    """
    return pkt.checksum != compute_checksum(pkt.seq, pkt.data)


def to_bytes(pkt):
    """Transforma o pacote no texto 'seq|checksum|data' e converte para bytes."""
    return f"{pkt.seq}|{pkt.checksum}|{pkt.data}".encode("utf-8")


def from_bytes(raw):
    """Faz o caminho inverso: dos bytes recebidos remonta o objeto Packet."""
    texto = raw.decode("utf-8")
    seq, checksum, data = texto.split("|", 2)  # divide em no maximo 3 partes
    return Packet(int(seq), data, int(checksum))
