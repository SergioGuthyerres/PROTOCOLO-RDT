"""
main.py
=======
Nesta versao o projeto roda como DOIS programas separados (emissor e receptor),
que se comunicam por SOCKETS UDP. Por isso nao existe mais um "main" unico.

Para usar, abra DOIS terminais:

    Terminal 1 (receptor):   python receiver.py
    Terminal 2 (emissor):    python sender.py

Para um teste automatico rapido na MESMA maquina:

    python teste_local.py

Veja o README.md para rodar em DUAS MAQUINAS e para ligar perda/corrupcao.
"""

print(__doc__)
