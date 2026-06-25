"""
receiver.py  (RECEPTOR)
=======================
Programa que FICA OUVINDO a rede e entrega as mensagens em ordem.
Rode-o em UM terminal; rode o sender.py em OUTRO terminal (ou outra maquina).

Como ele e bem simples, guarda apenas UMA coisa de estado:

    esperado  -> qual numero de sequencia ele espera agora (0 ou 1)

Regras (RDT 3.0, lado do receptor):
    - Pacote OK e com o seq esperado -> entrega a mensagem e manda ACK<seq>,
      depois passa a esperar o seq oposto (0 vira 1, 1 vira 0).
    - Pacote corrompido OU repetido  -> NAO entrega; reenvia o ULTIMO ACK valido.
      (Esse e o truque do bit alternante: o ACK repetido ja diz "ainda quero o
       outro pacote", entao nao precisamos de NAK.)

Uso:
    python receiver.py
    python receiver.py --porta 5000 --perda-ack 0.3 --corrupcao-ack 0.2
"""

import argparse
import socket

from packet import make_packet, is_corrupt, from_bytes
from channel import enviar_pelo_canal


def main():
    args = ler_argumentos()

    # Cria o socket UDP e fica escutando no (ip, porta) escolhido.
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((args.host, args.porta))
    print(f"[RECEPTOR] ouvindo em {args.host}:{args.porta} ... (Ctrl+C para sair)\n")

    esperado = 0  # comeca esperando o pacote de seq 0

    while True:
        # Espera chegar algo da rede. raw = bytes; remetente = (ip, porta) do sender.
        raw, remetente = sock.recvfrom(2048)
        pkt = from_bytes(raw)

        # 1) Chegou corrompido? Descarta e reenvia o ultimo ACK valido.
        if is_corrupt(pkt):
            ultimo_ack = 1 - esperado
            print(f"[RECEPTOR] pacote CORROMPIDO -> reenviando ACK{ultimo_ack}")
            responder(sock, ultimo_ack, remetente, args)
            continue

        # 2) Chegou o pacote certo (seq esperado)? Entrega e confirma.
        if pkt.seq == esperado:
            print(f"[RECEPTOR] >>> MENSAGEM RECEBIDA (seq={pkt.seq}): '{pkt.data}'")
            responder(sock, esperado, remetente, args)
            esperado = 1 - esperado  # alterna o bit: passa a esperar o outro
        # 3) Chegou um repetido (seq trocado)? E uma retransmissao; reenvia ACK antigo.
        else:
            ultimo_ack = 1 - esperado
            print(f"[RECEPTOR] pacote DUPLICADO (seq={pkt.seq}) -> reenviando ACK{ultimo_ack}")
            responder(sock, ultimo_ack, remetente, args)


def responder(sock, ack_seq, destino, args):
    """Monta um ACK<ack_seq> e o envia de volta passando pelo canal nao confiavel."""
    ack = make_packet(ack_seq, "ACK")
    enviar_pelo_canal(
        sock, ack, destino,
        prob_perda=args.perda_ack,
        prob_corrupcao=args.corrupcao_ack,
        rotulo="ACK",
    )


def ler_argumentos():
    p = argparse.ArgumentParser(description="Receptor RDT 3.0 (UDP).")
    p.add_argument("--host", default="0.0.0.0",
                   help="IP para ouvir (0.0.0.0 = todas as interfaces). Padrao: 0.0.0.0")
    p.add_argument("--porta", type=int, default=5000, help="Porta UDP. Padrao: 5000")
    p.add_argument("--perda-ack", type=float, default=0.0,
                   help="Chance (0..1) de o ACK ser PERDIDO. Padrao: 0.0")
    p.add_argument("--corrupcao-ack", type=float, default=0.0,
                   help="Chance (0..1) de o ACK ser CORROMPIDO. Padrao: 0.0")
    return p.parse_args()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[RECEPTOR] encerrado.")
