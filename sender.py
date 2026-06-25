"""
sender.py  (EMISSOR)
====================
Programa que LE mensagens que voce digita e as entrega de forma confiavel ao
receptor, usando RDT 3.0 (Stop-and-Wait + bit alternante).
Rode-o em UM terminal; o receiver.py roda em OUTRO terminal (ou outra maquina).

Estado guardado: apenas o bit de sequencia atual.

    seq -> 0 ou 1, alterna a cada mensagem CONFIRMADA

Para cada mensagem digitada, o emissor faz Stop-and-Wait:
    1. envia o pacote e LIGA O TIMER (aqui o timer e de verdade: o socket espera
       no maximo TIMEOUT segundos por uma resposta).
    2. se chegar o ACK certo e limpo  -> mensagem confirmada, alterna o seq.
    3. se chegar ACK corrompido/errado -> ignora e continua esperando.
    4. se o timer ESTOURAR (nada chegou)-> RETRANSMITE o mesmo pacote.

Uso:
    python sender.py
    python sender.py --host 192.168.0.10 --porta 5000 --perda 0.3 --corrupcao 0.2
"""

import argparse
import socket

from packet import make_packet, is_corrupt, from_bytes
from channel import enviar_pelo_canal

TIMEOUT = 2.0  # segundos que o emissor espera pelo ACK antes de retransmitir


def main():
    args = ler_argumentos()
    destino = (args.host, args.porta)

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(TIMEOUT)  # <- este e o "Timer" do RDT 3.0, de verdade

    print(f"[EMISSOR] enviando para {args.host}:{args.porta}")
    print("[EMISSOR] digite uma mensagem e ENTER (ou 'sair' para encerrar)\n")

    seq = 0  # comeca no bit 0

    while True:
        mensagem = input("mensagem> ")
        if mensagem.strip().lower() == "sair":
            print("[EMISSOR] encerrado.")
            break

        enviar_confiavel(sock, mensagem, seq, destino, args)
        seq = 1 - seq  # confirmada: alterna o bit para a proxima mensagem


def enviar_confiavel(sock, mensagem, seq, destino, args):
    """Envia UMA mensagem e so retorna quando ela for confirmada (ACK correto)."""
    pkt = make_packet(seq, mensagem)

    while True:  # repete ate conseguir a confirmacao
        print(f"-> [EMISSOR] enviando pkt seq={seq} ('{mensagem}') e ligando o Timer")
        enviar_pelo_canal(
            sock, pkt, destino,
            prob_perda=args.perda,
            prob_corrupcao=args.corrupcao,
            rotulo="pkt",
        )

        # Espera o ACK. Pode chegar varios ACKs ruins antes de um bom (ou do timeout).
        while True:
            try:
                raw, _ = sock.recvfrom(2048)
            except socket.timeout:
                # Timer estourou: nada chegou a tempo -> retransmite o mesmo pacote.
                print(f"   [EMISSOR] TIMEOUT! nada chegou em {TIMEOUT}s -> retransmitindo\n")
                break  # sai do loop interno -> o while externo reenvia

            ack = from_bytes(raw)
            if not is_corrupt(ack) and ack.seq == seq:
                print(f"<- [EMISSOR] ACK{ack.seq} correto recebido! mensagem confirmada\n")
                return  # tudo certo, encerra esta mensagem
            else:
                # ACK corrompido ou do seq errado: ignora e segue esperando o timer.
                print("   [EMISSOR] ACK corrompido/errado -> ignorando e aguardando")


def ler_argumentos():
    p = argparse.ArgumentParser(description="Emissor RDT 3.0 (UDP).")
    p.add_argument("--host", default="127.0.0.1",
                   help="IP do receptor. Mesma maquina: 127.0.0.1. Outra maquina: o IP dela.")
    p.add_argument("--porta", type=int, default=5000, help="Porta UDP do receptor. Padrao: 5000")
    p.add_argument("--perda", type=float, default=0.0,
                   help="Chance (0..1) de o pacote de dados ser PERDIDO. Padrao: 0.0")
    p.add_argument("--corrupcao", type=float, default=0.0,
                   help="Chance (0..1) de o pacote de dados ser CORROMPIDO. Padrao: 0.0")
    return p.parse_args()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n[EMISSOR] encerrado.")
