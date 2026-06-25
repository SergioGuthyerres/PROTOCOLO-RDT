"""
packet.py
---------
Anatomia do pacote do RDT 3.0 (protocolo de bit alternante).

Mapeia diretamente os conceitos de Kurose:
    - SeqNum  : 1 bit (0/1) que alterna a cada pacote confirmado -> detecta duplicatas
    - Checksum: valor calculado sobre cabecalho + dados          -> detecta corrupcao
    - Payload : dados da camada de aplicacao

Simplificacao didatica: make_pkt(seq, data, checksum) vira o construtor
Packet(seq, data, checksum) direto.
"""


def compute_checksum(seq_num, data):
    """
    Checksum DIDATICO: soma o valor ASCII de cada caractere + o numero de sequencia.

    NAO e um checksum seguro (um CRC seria o padrao real); serve apenas para
    demonstrar o mecanismo de deteccao de corrupcao.
    """
    return sum(ord(char) for char in data) + seq_num


class Packet:
    """Pacote que transita pelo canal fisico (dados ou ACK)."""

    def __init__(self, seq_num, data, checksum):
        self.seq_num = seq_num   # 0 ou 1
        self.data = data         # payload (dados) ou "ACK"
        self.checksum = checksum

    def is_corrupt(self):
        """corrupt(packet): True se o checksum recebido nao bate com o recalculado."""
        return self.checksum != compute_checksum(self.seq_num, self.data)

    def __repr__(self):
        return f"Packet(seq={self.seq_num}, data='{self.data}', chk={self.checksum})"


def make_pkt(seq_num, data):
    """make_pkt(seq, data, checksum): encapsula seq + dados + checksum calculado."""
    return Packet(seq_num, data, compute_checksum(seq_num, data))


def make_ack(seq_num):
    """Gera um pacote de ACK com checksum valido para o seq_num dado."""
    return make_pkt(seq_num, "ACK")


def is_ack(packet, seq_num):
    """isACK(packet, seq): valida que e um ACK integro e do seq esperado."""
    return (not packet.is_corrupt()) and packet.seq_num == seq_num
