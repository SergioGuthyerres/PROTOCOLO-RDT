"""
main.py
-------
Ambiente de simulacao do RDT 3.0: roda as QUATRO falhas classicas de canal
descritas por Kurose, narrando estado por estado.

Cenarios:
    1. Canal ideal          - transmissao fluida, sem perda nem corrupcao.
    2. Perda de pacote       - o pkt some; o sender estoura o timer e retransmite.
    3. Erro de bit (corrupcao)- o pkt chega com checksum invalido; o receptor
                                rejeita e reenvia o ultimo ACK; sender aguarda timeout.
    4. Perda de ACK          - o ACK some; o sender estoura o timer e reenvia os
                                dados; o receptor trata o DUPLICADO de forma
                                transparente (reenvia o mesmo ACK).

Execucao:  python main.py
"""

from sender import RDTSender
from receiver import RDTReceiver
from channel import corromper, perder


def titulo(txt):
    print("\n" + "=" * 60)
    print(f"  {txt}")
    print("=" * 60)


def cenario_1_canal_ideal(sender, receiver):
    titulo("CENARIO 1: Canal Ideal (transmissao perfeita)")
    pkt = sender.rdt_send("Mensagem A")
    ack = receiver.rdt_rcv(pkt)
    sender.rdt_rcv(ack)


def cenario_2_perda_pacote(sender, receiver):
    titulo("CENARIO 2: Perda de Pacote de Dados (Timeout)")
    pkt = sender.rdt_send("Mensagem B")
    perder(pkt)  # o pacote nunca chega ao receptor
    pkt_retx = sender.handle_timeout()   # timer estoura -> retransmite
    ack = receiver.rdt_rcv(pkt_retx)
    sender.rdt_rcv(ack)


def cenario_3_corrupcao(sender, receiver):
    titulo("CENARIO 3: Erro de Bit (pacote corrompido)")
    pkt = sender.rdt_send("Mensagem C")
    pkt_danificado = corromper(pkt)            # erro de bit em transito
    ack_erro = receiver.rdt_rcv(pkt_danificado)  # receptor rejeita, reenvia ACK antigo
    sender.rdt_rcv(ack_erro)                    # sender ignora ACK errado
    pkt_retx = sender.handle_timeout()         # timer estoura -> retransmite integro
    ack_ok = receiver.rdt_rcv(pkt_retx)
    sender.rdt_rcv(ack_ok)


def cenario_4_perda_ack(sender, receiver):
    titulo("CENARIO 4: Perda de Confirmacao (ACK)")
    pkt = sender.rdt_send("Mensagem D")
    ack = receiver.rdt_rcv(pkt)   # receptor recebe OK e gera o ACK...
    perder(ack)                   # ...mas o ACK some na rede
    pkt_retx = sender.handle_timeout()   # timer estoura -> sender reenvia os dados
    # receptor ja avancou de estado: trata o DUPLICADO e reenvia o mesmo ACK
    ack_dup = receiver.rdt_rcv(pkt_retx)
    sender.rdt_rcv(ack_dup)       # agora o sender recebe o ACK e fecha o ciclo


def main():
    sender = RDTSender()
    receiver = RDTReceiver()

    cenario_1_canal_ideal(sender, receiver)
    cenario_2_perda_pacote(sender, receiver)
    cenario_3_corrupcao(sender, receiver)
    cenario_4_perda_ack(sender, receiver)

    titulo("FIM DA SIMULACAO")
    print(f"Estado final do Sender:   {sender.state}")
    print(f"Estado final do Receiver: {receiver.state}")


if __name__ == "__main__":
    main()
