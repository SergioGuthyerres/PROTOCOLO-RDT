"""
receiver.py
-----------
Receptor (Receiver) do RDT 3.0.

Estrutura puramente reativa, com apenas 2 estados (nao gerencia timer):
    WAIT_PKT_0 <-> WAIT_PKT_1

Truque elegante (bit alternante como sincronismo): o receptor NUNCA sabe se o
ACK que mandou chegou. Por isso, diante de pacote corrompido ou duplicado, ele
reenvia o ULTIMO ACK valido (nao um NAK). O ACK duplicado ja carrega a
informacao "ainda estou esperando o pacote X" -> e o que elimina o NAK.
"""

from packet import make_ack


class RDTReceiver:
    def __init__(self):
        self.state = "WAIT_PKT_0"

    def rdt_rcv(self, packet):
        """Recebe o pacote da rede e retorna SEMPRE um pacote de ACK."""
        # Corrupcao: descarta e reenvia o ultimo ACK valido conhecido.
        if packet.is_corrupt():
            last_good = 1 if self.state == "WAIT_PKT_0" else 0
            print(f"[Receiver] Pacote corrompido! Reenviando ACK{last_good}.")
            return make_ack(last_good)

        if self.state == "WAIT_PKT_0":
            if packet.seq_num == 0:
                print(f"[Receiver] pkt0 OK: '{packet.data}' -> entregue a APP. Enviando ACK0.")
                self.state = "WAIT_PKT_1"
                return make_ack(0)
            # Esperava 0, veio 1 -> duplicata.
            print("[Receiver] Esperava pkt0, veio pkt1 (duplicado). Reenviando ACK1.")
            return make_ack(1)

        # WAIT_PKT_1
        if packet.seq_num == 1:
            print(f"[Receiver] pkt1 OK: '{packet.data}' -> entregue a APP. Enviando ACK1.")
            self.state = "WAIT_PKT_0"
            return make_ack(1)
        # Esperava 1, veio 0 -> duplicata.
        print("[Receiver] Esperava pkt1, veio pkt0 (duplicado). Reenviando ACK0.")
        return make_ack(0)
