import asyncio
import spade
from labirinto import LabirintoAgent, MAPA_PADRAO
from pai import PaiAgent
from filho import FilhoAgent

LAB_JID, LAB_PASS = "labirinto@localhost", "senha123"
PAI_JID, PAI_PASS = "pai@localhost", "senha123"
FILHO_JID, FILHO_PASS = "filho@localhost", "senha123"

MAPA = MAPA_PADRAO
PAUSA = 0.4             


async def main():
    lab = LabirintoAgent(LAB_JID, LAB_PASS, mapa=MAPA, pausa=PAUSA)
    await lab.start()
    await asyncio.sleep(1)                 

    filho = FilhoAgent(FILHO_JID, FILHO_PASS, labirinto_jid=LAB_JID)
    await filho.start()
    await asyncio.sleep(1) 

    pai = PaiAgent(PAI_JID, PAI_PASS, labirinto_jid=LAB_JID, filho_jid=FILHO_JID)
    await pai.start()
    await asyncio.sleep(0.5) 

    while pai.is_alive():            
        await asyncio.sleep(0.5)

    await asyncio.sleep(1) 
    if filho.is_alive():
        await filho.stop()
    await lab.stop()

if __name__ == "__main__":
    spade.run(main(), embedded_xmpp_server=True)
