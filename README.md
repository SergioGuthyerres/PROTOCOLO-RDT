# Simulação RDT 3.0 (protocolo de bit alternante)

Implementação modular em Python da Transferência Confiável de Dados (RDT 3.0),
seguindo a abordagem de James Kurose. Stop-and-Wait com checksum, número de
sequência de 1 bit e timer.

## Estrutura (módulos)

| Arquivo        | Responsabilidade |
|----------------|------------------|
| `packet.py`    | `Packet`, `compute_checksum`, `make_pkt`, `make_ack`, `is_ack` (anatomia do pacote) |
| `sender.py`    | `RDTSender` — FSM de 4 estados (Stop-and-Wait, timer) |
| `receiver.py`  | `RDTReceiver` — FSM de 2 estados (reativo, reenvia último ACK) |
| `channel.py`   | Simulação das falhas de canal: `corromper`, `perder` |
| `main.py`      | Ambiente de simulação: roda os 4 cenários de teste |

As dependências fluem só num sentido: `sender`/`receiver` → `packet`; `main` → tudo.

## Como rodar

```bash
python main.py
```

## Os 4 cenários testados

1. **Canal ideal** — transmissão limpa.
2. **Perda de pacote** — pacote some; timeout → retransmissão.
3. **Erro de bit** — checksum inválido; receptor rejeita e reenvia último ACK.
4. **Perda de ACK** — ACK some; sender retransmite; receptor trata o duplicado.

Ao final, Sender e Receiver terminam sincronizados (`WAIT_APP_0` / `WAIT_PKT_0`).
