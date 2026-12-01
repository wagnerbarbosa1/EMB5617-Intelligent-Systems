from spade.agent import Agent
from spade.behaviour import CyclicBehaviour, OneShotBehaviour
from spade.message import Message
from spade.template import Template

DELTA = {"E": (0, -1), "D": (0, 1), "C": (-1, 0), "B": (1, 0)}
OPOSTO = {"E": "D", "D": "E", "C": "B", "B": "C"}


def otimizar_caminho(grafo, inicio, objetivo):
    
    fila = [(inicio, [])]           
    vistos = {inicio}
    while fila:
        pos, caminho = fila.pop(0)  
        if pos == objetivo:
            return caminho
        for d in grafo.get(pos, []):
            nova = (pos[0] + DELTA[d][0], pos[1] + DELTA[d][1])
            if nova not in vistos:
                vistos.add(nova)
                fila.append((nova, caminho + [d]))
    return None


class PaiAgent(Agent):
    def __init__(self, jid, password, labirinto_jid, filho_jid, **kwargs):
        super().__init__(jid, password, **kwargs)
        self.labirinto_jid = labirinto_jid
        self.filho_jid = filho_jid
        self.achou = False        
        self.caminho_dfs = []      
        self.caminho = []    

    class Resolver(CyclicBehaviour):
        async def on_start(self):
            self.pos = (0, 0)          
            self.visitados = {self.pos} 
            self.pilha = []           
            self.grafo = {}           

        async def perguntar(self, performative, corpo):
            msg = Message(to=self.agent.labirinto_jid)
            msg.set_metadata("performative", performative)
            msg.set_metadata("ontology", "labirinto")
            msg.body = corpo
            print(f"[Pai] -> {performative}({corpo})")
            await self.send(msg)
            resp = await self.receive(timeout=10)
            if resp is None:
                raise TimeoutError("Labirinto não respondeu")
            print(f"[Pai] <- {resp.get_metadata('performative')}({resp.body})")
            return resp

        async def run(self):
            resp = await self.perguntar("request", "caminhos")
            opcoes = [d for d in resp.body.split(",") if d]
            self.grafo[self.pos] = opcoes

            novas = [d for d in opcoes
                     if (self.pos[0] + DELTA[d][0], self.pos[1] + DELTA[d][1]) not in self.visitados]

            if novas:
                direcao = novas[0]                  
                self.pilha.append(direcao)        
            elif self.pilha:
                direcao = OPOSTO[self.pilha.pop()] 
            else:
                print("[Pai] sem saída: labirinto não tem solução")
                self.kill()
                return

            resp = await self.perguntar("subscribe", direcao)
            if resp.body != "ok":
                print("[Pai] movimento recusado, abortando")
                self.kill()
                return
            self.pos = (self.pos[0] + DELTA[direcao][0], self.pos[1] + DELTA[direcao][1])
            self.visitados.add(self.pos)

            resp = await self.perguntar("query-if", "objetivo")
            if resp.get_metadata("performative") == "inform" and resp.body == "done":
                self.agent.achou = True
                self.agent.caminho_dfs = list(self.pilha)
                self.agent.caminho = otimizar_caminho(self.grafo, (0, 0), self.pos) \
                                     or self.agent.caminho_dfs
                print("[Pai] OBJETIVO ENCONTRADO!")
                print(f"[Pai] caminho da DFS   ({len(self.agent.caminho_dfs)} passos): {self.agent.caminho_dfs}")
                print(f"[Pai] caminho otimizado ({len(self.agent.caminho)} passos): {self.agent.caminho}")
                self.kill()

        async def on_end(self):
            if self.agent.achou:
                self.agent.add_behaviour(self.agent.AvisarFilho(),
                                         Template(metadata={"ontology": "filho"}))
            else:
                await self.agent.stop()

    class AvisarFilho(OneShotBehaviour):
        async def run(self):
            msg = Message(to=self.agent.filho_jid)
            msg.set_metadata("performative", "propose")
            msg.set_metadata("ontology", "filho")
            msg.body = ",".join(self.agent.caminho)
            print(f"[Pai] -> propose({msg.body})")
            await self.send(msg)

            resp = await self.receive(timeout=120)
            if resp is None:
                print("[Pai] o Filho não respondeu")
            else:
                print(f"[Pai] <- {resp.get_metadata('performative')}({resp.body})")

        async def on_end(self):
            await self.agent.stop()

    async def setup(self):
        self.add_behaviour(self.Resolver(), Template(metadata={"ontology": "labirinto"}))
