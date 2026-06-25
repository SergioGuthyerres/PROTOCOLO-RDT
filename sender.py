"""
sender.py
---------
Emissor (Sender) do RDT 3.0 sob o modelo Stop-and-Wait.

FSM de 4 estados:
    WAIT_APP_0 -> WAIT_ACK_0 -> WAIT_APP_1 -> WAIT_ACK_1 -> (volta a WAIT_APP_0)

Cinza  = WAIT_APP_* : esperando a aplicacao entregar dados.
Azul   = WAIT_ACK_* : esperando o ACK da rede, com o Timer rodando.

Regras dentro dos estados "azuis":
    - ACK limpo e do seq esperado -> para o timer e avanca de estado.
    - ACK corrompido OU com seq errado (duplicado) -> ignora silenciosamente.
    - Timeout -> retransmite last_packet e reinicia o timer (sem trocar de estado).
"""

from packet import make_pkt, is_ack


class RDTSender:
    def __init__(self):
        self.state = "WAIT_APP_0"
        self.last_packet = None  # ultimo pacote enviado, para retransmissao

    def rdt_send(self, data):
        """Chamado pela camada de aplicacao superior."""
        if self.state == "WAIT_APP_0":
            self.last_packet = make_pkt(0, data)
            print(f"-> [Sender] WAIT_APP_0: enviando pkt0 ('{data}') e iniciando Timer.")
            self.state = "WAIT_ACK_0"
            return self.last_packet

        elif self.state == "WAIT_APP_1":
            self.last_packet = make_pkt(1, data)
            print(f"-> [Sender] WAIT_APP_1: enviando pkt1 ('{data}') e iniciando Timer.")
            self.state = "WAIT_ACK_1"
            return self.last_packet

        # Stop-and-Wait: so 1 pacote em transito por vez.
        print(f"-> [Sender] BLOQUEADO: aguardando ACK anterior. Ignorando '{data}'.")
        return None

    def rdt_rcv(self, ack_packet):
        """Chamado quando um pacote (ACK) chega do receptor."""
        if self.state == "WAIT_ACK_0":
            if is_ack(ack_packet, 0):
                print("<- [Sender] ACK0 limpo recebido! Parando Timer.")
                self.state = "WAIT_APP_1"
            else:
                print("<- [Sender] ACK corrompido/duplicado em WAIT_ACK_0. Ignorando...")

        elif self.state == "WAIT_ACK_1":
            if is_ack(ack_packet, 1):
                print("<- [Sender] ACK1 limpo recebido! Parando Timer.")
                self.state = "WAIT_APP_0"
            else:
                print("<- [Sender] ACK corrompido/duplicado em WAIT_ACK_1. Ignorando...")

    def handle_timeout(self):
        """
        Simula o estouro do Timer.

        Numa rede real o timer dispara sozinho, de forma assincrona; aqui ele e
        acionado por chamada explicita (simplificacao didatica valida).
        """
        if self.state in ("WAIT_ACK_0", "WAIT_ACK_1"):
            print(f"[Sender] TIMEOUT! Reenviando pkt{self.last_packet.seq_num} "
                  f"e reiniciando Timer.")
            return self.last_packet
        return None
