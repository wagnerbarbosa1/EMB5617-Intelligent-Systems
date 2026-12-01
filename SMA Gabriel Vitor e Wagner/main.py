import asyncio
import spade
from labirinto import LabirintoAgent, MAPA_PADRAO, MAPA_SALA
from pai import PaiAgent
from filho import FilhoAgent

LAB_JID, LAB_PASS = "labirinto@localhost", "senha123"
PAI_JID, PAI_PASS = "pai@localhost", "senha123"
FILHO_JID, FILHO_PASS = "filho@localhost", "senha123"

MAPA = MAPA_PADRAO      # troque por MAPA_SALA para ver a otimização funcionando


async def main():
    lab = LabirintoAgent(LAB_JID, LAB_PASS, mapa=MAPA)
    await lab.start()                 # Labirinto e Filho primeiro, para já estarem ouvindo

    filho = FilhoAgent(FILHO_JID, FILHO_PASS, labirinto_jid=LAB_JID)
    await filho.start()

    pai = PaiAgent(PAI_JID, PAI_PASS, labirinto_jid=LAB_JID, filho_jid=FILHO_JID)
    await pai.start()

    while pai.is_alive():             # o Pai termina por último (depois do "Cheguei!")
        await asyncio.sleep(0.5)

    if filho.is_alive():
        await filho.stop()
    await lab.stop()

if __name__ == "__main__":
    spade.run(main(), embedded_xmpp_server=True)
