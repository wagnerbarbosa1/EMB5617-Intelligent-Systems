from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.template import Template

DIRECOES = {"E": (0, -1), "D": (0, 1), "C": (-1, 0), "B": (1, 0)}

PAREDE, INICIO, OBJETIVO = "1", "2", "X"

# 1 = parede | 0 = livre | 2 = início | X = objetivo
# Sala aberta: a DFS faz um "zigue-zague" longo, mas existe um caminho direto
MAPA_SALA = [
    "11111111",
    "12000001",
    "10000001",
    "100000X1",
    "11111111",
]


def quem(msg):
    return str(msg.sender).split("/")[0]


class LabirintoAgent(Agent):
    def __init__(self, jid, password, mapa=None, **kwargs):
        super().__init__(jid, password, **kwargs)
        self.mapa = mapa or MAPA_SALA
        self.inicio = self._achar(INICIO)
        self.objetivo = self._achar(OBJETIVO)
        self.posicoes = {}      

    def _achar(self, simbolo):
        for l, linha in enumerate(self.mapa):
            if simbolo in linha:
                return (l, linha.index(simbolo))
        raise ValueError(f"'{simbolo}' não encontrado no mapa")

    def pos_de(self, jid):
        return self.posicoes.setdefault(jid, self.inicio)

    def livre(self, l, c):
        return 0 <= l < len(self.mapa) and 0 <= c < len(self.mapa[l]) and self.mapa[l][c] != PAREDE

    def sucessores(self, jid):
        l, c = self.pos_de(jid)
        return [d for d, (dl, dc) in DIRECOES.items() if self.livre(l + dl, c + dc)]


    class ResponderCaminhos(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=30)
            if msg is None:
                return
            print(f"[Labirinto] <- request({msg.body}) de {quem(msg)}")
            reply = msg.make_reply()
            reply.set_metadata("ontology", "labirinto")
            reply.set_metadata("performative", "inform")
            reply.body = ",".join(self.agent.sucessores(quem(msg)))      
            print(f"[Labirinto] -> inform({reply.body})")
            await self.send(reply)

    class ResponderMovimento(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=30)
            if msg is None:
                return
            ag, jid = self.agent, quem(msg)
            print(f"[Labirinto] <- subscribe({msg.body}) de {jid}")
            reply = msg.make_reply()
            reply.set_metadata("ontology", "labirinto")
            reply.set_metadata("performative", "inform")
            if msg.body in ag.sucessores(jid):
                l, c = ag.pos_de(jid)
                dl, dc = DIRECOES[msg.body]
                ag.posicoes[jid] = (l + dl, c + dc)          
                reply.body = "ok"
            else:
                reply.body = "nok"
            print(f"[Labirinto] -> inform({reply.body})")
            await self.send(reply)

    class ResponderObjetivo(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=30)
            if msg is None:
                return
            ag, jid = self.agent, quem(msg)
            print(f"[Labirinto] <- query-if({msg.body}) de {jid}")
            reply = msg.make_reply()
            reply.set_metadata("ontology", "labirinto")
            if ag.pos_de(jid) == ag.objetivo:
                reply.set_metadata("performative", "inform")
                reply.body = "done"
            else:
                reply.set_metadata("performative", "failure")
                reply.body = "failure"
            print(f"[Labirinto] -> {reply.get_metadata('performative')}({reply.body})")
            await self.send(reply)

    async def setup(self):
        print(f"[Labirinto] pronto. início={self.inicio} objetivo={self.objetivo}")
        self.add_behaviour(self.ResponderCaminhos(),
                           Template(metadata={"performative": "request"}))
        self.add_behaviour(self.ResponderMovimento(),
                           Template(metadata={"performative": "subscribe"}))
        self.add_behaviour(self.ResponderObjetivo(),
                           Template(metadata={"performative": "query-if"}))
