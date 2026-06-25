"""
teste_local.py  (TESTE AUTOMATICO - opcional)
=============================================
So para VALIDAR rapidinho, sem precisar de dois terminais.

Este script sobe o receiver.py e o sender.py como dois processos separados na
PROPRIA maquina (localhost), liga perda e corrupcao no canal e manda algumas
mensagens automaticamente. Voce ve, lado a lado, o emissor retransmitindo e o
receptor tratando duplicatas/corrupcao -> os 4 cenarios de Kurose acontecendo.

Para a APRESENTACAO de verdade (dois terminais / duas maquinas), use o README.

Uso:
    python teste_local.py
"""

import subprocess
import sys
import time

PORTA = "5055"
MENSAGENS = ["Ola", "Mundo", "RDT", "3.0"]


def main():
    py = sys.executable

    # Sobe o receptor: ACK com 30% de perda e 20% de corrupcao.
    receptor = subprocess.Popen(
        [py, "-u", "receiver.py", "--porta", PORTA,
         "--perda-ack", "0.3", "--corrupcao-ack", "0.2"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    time.sleep(0.5)  # da um tempinho para o receptor ligar

    # Sobe o emissor: pacote de dados com 30% de perda e 20% de corrupcao.
    entrada = "".join(m + "\n" for m in MENSAGENS) + "sair\n"
    emissor = subprocess.Popen(
        [py, "-u", "sender.py", "--host", "127.0.0.1", "--porta", PORTA,
         "--perda", "0.3", "--corrupcao", "0.2"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )

    saida_emissor, _ = emissor.communicate(entrada, timeout=60)

    print("================ SAIDA DO EMISSOR ================")
    print(saida_emissor)

    # Encerra o receptor e mostra o que ele registrou.
    receptor.terminate()
    try:
        saida_receptor = receptor.communicate(timeout=5)[0]
    except subprocess.TimeoutExpired:
        receptor.kill()
        saida_receptor = receptor.communicate()[0]

    print("================ SAIDA DO RECEPTOR ================")
    print(saida_receptor)


if __name__ == "__main__":
    main()
