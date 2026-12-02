import asyncio
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message
from spade.template import Template


class FilhoAgent(Agent):
    def __init__(self, jid, password, labirinto_jid, **kwargs):
        super().__init__(jid, password, **kwargs)
        self.labirinto_jid = labirinto_jid
        self.proposta = None     

    class ReceberProposta(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=30)
            if msg is None:
                return
            print(f"[Filho] <- propose({msg.body})")
            self.agent.proposta = msg
            passos = [d for d in msg.body.split(",") if d]
            self.agent.add_behaviour(FilhoAgent.Caminhar(passos))
            self.kill()                    

    class Caminhar(CyclicBehaviour):

        def __init__(self, passos):
            super().__init__()
            self.passos = passos
            self.i = 0                     

        async def run(self):
            if self.i < len(self.passos):
                direcao = self.passos[self.i]
                msg = Message(to=self.agent.labirinto_jid)
                msg.set_metadata("performative", "subscribe")
                msg.body = direcao
                print(f"[Filho] -> subscribe({direcao})")
                await self.send(msg)

                resp = await self.receive(timeout=10)
                if resp is None or resp.body != "ok":
                    print("[Filho] movimento recusado")
                    await self.avisar_pai("failure", "Não consegui chegar")
                    self.kill()
                    return
                print(f"[Filho] <- inform({resp.body})")
                self.i += 1
            else:                         
                await self.avisar_pai("inform", "Cheguei!")
                self.kill()

        async def avisar_pai(self, performative, corpo):
            reply = self.agent.proposta.make_reply()
            reply.set_metadata("performative", performative)
            reply.body = corpo
            print(f"[Filho] -> {performative}({corpo})")
            await self.send(reply)

        async def on_end(self):
            await asyncio.sleep(0.5)
            await self.agent.stop()

    async def setup(self):
        print("[Filho] pronto, aguardando o caminho do Pai")
        self.add_behaviour(self.ReceberProposta(),
                           Template(metadata={"performative": "propose"}))
