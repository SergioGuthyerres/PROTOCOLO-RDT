# Protocolo RDT 3.0 sobre UDP (Stop-and-Wait / bit alternante)

Implementação em Python da Transferência Confiável de Dados (RDT 3.0) de Kurose,
rodando em **dois programas que conversam por sockets UDP**. Dá para rodar o
emissor e o receptor em **terminais diferentes** ou em **máquinas diferentes**.

Os três pilares do protocolo aparecem no código:
- **Checksum** (`packet.py`) → detecta corrupção.
- **Número de sequência de 1 bit** (alterna 0/1) → detecta duplicatas.
- **Timer real** (`sender.py`, via `socket.settimeout`) → detecta perda.

## Arquivos

| Arquivo          | O que faz |
|------------------|-----------|
| `packet.py`      | O pacote, o checksum e a conversão para/de bytes (`to_bytes`/`from_bytes`). |
| `channel.py`     | O "canal não confiável": pode perder ou corromper o que passa por ele. |
| `receiver.py`    | **Programa do RECEPTOR.** Fica ouvindo e entrega as mensagens em ordem. |
| `sender.py`      | **Programa do EMISSOR.** Lê o que você digita e envia de forma confiável. |
| `teste_local.py` | Teste automático opcional (sobe os dois na mesma máquina). |
| `main.py`        | Só imprime estas instruções de uso. |

Dependências: apenas a biblioteca padrão do Python 3 (`socket`, `argparse`). Nada para instalar.

## Como rodar — dois terminais (mesma máquina)

**Terminal 1 — receptor:**
```bash
python receiver.py
```

**Terminal 2 — emissor:**
```bash
python sender.py
```
Digite mensagens no emissor e veja-as chegarem no receptor. Digite `sair` para encerrar.

## Como rodar — duas máquinas

1. Copie a pasta para as duas máquinas (as duas precisam estar na mesma rede).
2. Descubra o **IP do receptor** (`ipconfig` no Windows, `ip addr`/`ifconfig` no Linux/Mac).
3. Na máquina do **receptor**:
   ```bash
   python receiver.py --porta 5000
   ```
4. Na máquina do **emissor** (troque pelo IP real do receptor):
   ```bash
   python sender.py --host 192.168.0.10 --porta 5000
   ```

> Se não chegar nada, é quase sempre o **firewall** bloqueando a porta UDP, ou um IP errado.

## Simulando as 4 falhas clássicas de Kurose

O canal pode perder/corromper pacotes conforme probabilidades que você escolhe.

No **emissor** (afeta os pacotes de dados):
```bash
python sender.py --perda 0.2 --corrupcao 0.2
```
No **receptor** (afeta os ACKs):
```bash
python receiver.py --perda-ack 0.2 --corrupcao-ack 0.2
```

Com esses valores você vê, ao vivo, os quatro cenários acontecerem:

1. **Canal ideal** — sem `--perda`/`--corrupcao`: tudo flui limpo.
2. **Perda de pacote** — `--perda` derruba um dado → o emissor estoura o **TIMEOUT** e retransmite.
3. **Erro de bit** — `--corrupcao` estraga um pacote → o receptor detecta e **reenvia o último ACK**.
4. **Perda de ACK** — `--perda-ack` derruba a confirmação → o emissor retransmite e o receptor trata o **pacote duplicado** sem se confundir.

## Teste automático (sem precisar de dois terminais)

```bash
python teste_local.py
```
Sobe receptor + emissor na mesma máquina, liga perda e corrupção e manda algumas
mensagens, imprimindo a saída dos dois lado a lado. Bom para validar rapidinho.

## Detalhe didático

O checksum é uma **soma de ASCII** (não um CRC): serve para mostrar o mecanismo,
não para uso real. O resto (timer, número de sequência, ACK em vez de NAK) segue
fielmente o RDT 3.0 do livro.
