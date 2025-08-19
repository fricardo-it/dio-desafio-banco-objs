from abc import ABC, abstractmethod
from datetime import datetime
import textwrap


# ---------------------------------------------------
class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self.contas.append(conta)


# ---------------------------------------------------
class PessoaFisica(Cliente):
    def __init__(self, nome, data_nascimento, cpf, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.cpf = cpf


# ---------------------------------------------------
class Conta:
    def __init__(self, agencia, numero, cliente):
        self._saldo = 0
        self._numero = numero
        self._agencia = agencia
        self._cliente = cliente
        self._historico = Historico()

    @classmethod
    def nova_conta(cls, cliente, numero, agencia="0001"):
        return cls(agencia, numero, cliente)

    @property
    def saldo(self):
        return self._saldo

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico

    def sacar(self, valor):
        saldo = self.saldo
        excedeu_saldo = valor > saldo

        if excedeu_saldo:
            print("\n@@@@ Operacao cancelada! Saldo insuficiente. @@@@")
        elif valor > 0:
            self._saldo -= valor
            print("\n==== Saque realizado com sucesso. ====")
            return True
        else:
            print("\n@@@@ Operacao cancelada! Valor invalido. @@@@")
        return False

    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            print("\n==== Deposito realizado com sucesso. ====")
            return True
        else:
            print("\n@@@@ Operacao cancelada! Valor invalido. @@@@")
        return False


# ---------------------------------------------------
class ContaCorrente(Conta):
    def __init__(self, agencia, numero, cliente, limite=500, limite_saques=3):
        super().__init__(agencia, numero, cliente)
        self.limite = limite
        self.limite_saques = limite_saques

    @classmethod
    def nova_conta(cls, cliente, numero, agencia, limite, limite_saques):
        return cls(agencia, numero, cliente, limite, limite_saques)

    def sacar(self, valor):
        numero_saques = len(
            [
                transacao
                for transacao in self.historico.transacoes
                if transacao["tipo"] == Saque.__name__
            ]
        )
        excedeu_limite = valor > self.limite
        excedeu_saques = numero_saques >= self.limite_saques

        if excedeu_limite:
            print("\n@@@@ Operacao cancelada! Valor do saque excede o limite. @@@@")
        elif excedeu_saques:
            print(
                "\n@@@@ Operacao cancelada! Operacao excede numero de saques permitidos. @@@@"
            )
        else:
            return super().sacar(valor)
        return False

    def __str__(self):
        return f"""\
            Agencia:\t{self.agencia}
            C/C:\t\t{self.numero}
            Titular:\t{self.cliente.nome} 
        """


# ---------------------------------------------------
class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar_transacao(self, transacao):
        self._transacoes.append(
            {
                "tipo": transacao.__class__.__name__,
                "valor": transacao.valor,
                "data": datetime.now().strftime("%d-%m-%Y %H:%M:%s"),
            }
        )


# ---------------------------------------------------
class Transacao(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def registrar(self, conta):
        pass


# ---------------------------------------------------
class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        sucesso_transacao = conta.sacar(self.valor)

        if sucesso_transacao:
            conta.historico.adicionar_transacao(self)


# ---------------------------------------------------
class Deposito(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        sucesso_transacao = conta.depositar(self.valor)

        if sucesso_transacao:
            conta.historico.adicionar_transacao(self)


# ---------------------------------------------------
def criar_usuario(clientes):
    print("\n ------------ CADASTRO DE NOVO CLIENTE ------------")

    cpf = input("\nInforme o CPF (somente número): ")
    cliente = buscar_usuario(cpf, clientes)

    if cliente:
        print("Cliente já cadastrado.")
        return

    nome = input("Informe o nome completo: ")
    data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ")
    endereco = input(
        "Informe o endereço completo: (logradouro, nro - bairro - cidade/uf): "
    )

    cliente = PessoaFisica(
        nome=nome, data_nascimento=data_nascimento, cpf=cpf, endereco=endereco
    )
    clientes.append(cliente)

    print("\n==== Cliente criado com sucesso! ====")


# ---------------------------------------------------
def selecionar_usuario(clientes):
    print("\n\t============== AUTENTICACAO DE CLIENTE ==============\n")
    cpf = input("\nInforme o CPF (somente número): ")
    cliente = buscar_usuario(cpf, clientes)

    if not cliente:
        print(
            "Cliente Nao encontrado. Revise o CPF informado ou cadastre novo usuario."
        )
        return None

    print(f"\n\tUsuario autenticado. Bem vindo {cliente.nome}")

    return cliente


# ---------------------------------------------------
def atualizar_usuario(cliente):
    print("\n\t========= ATUALIZAR DADOS DO CLIENTE ===========")

    print("\n\t ---- Somente o endereço pode ser atualizado ----")

    print("\nEndereco atual: {cliente.endereco}")
    endereco = input(
        "\nInforme o novo endereço (logradouro, nro - bairro - cidade/uf) ou '0' para cancelar: : "
    )

    if endereco == "0":
        print("\n==== Operacao Cancelada. Endereco nao foi atualizado. ====")
        return

    cliente.endereco = endereco

    print("\n==== Endereco Cliente alterado com sucesso! ====")


# ---------------------------------------------------
def criar_conta(numero_conta, cliente, contas):
    conta = ContaCorrente.nova_conta(
        cliente=cliente,
        numero=numero_conta,
        agencia="0001",
        limite=500,
        limite_saques=3,
    )
    contas.append(conta)
    cliente.contas.append(conta)

    print(f"\n==== Conta Corrente nro: {numero_conta} criada com sucesso! ====")


# ---------------------------------------------------
def buscar_usuario(cpf, clientes):
    return next((c for c in clientes if c.cpf == cpf), None)


# ---------------------------------------------------
def buscar_conta_usuario(cliente):
    contas = cliente.contas
    if not contas:
        return None

    return selecionar_conta_usuario(contas)


# ---------------------------------------------------
def selecionar_conta_usuario(contas):
    if len(contas) == 1:
        return contas[0]

    print("Contas disponiveis: \n")
    for i, c in enumerate(contas, start=1):
        print(f"{i} - Conta nro: {c.numero}")

    item = int(input("\nDigite item da conta desejada: "))
    if 1 <= item <= len(contas):
        return contas[item - 1]

    print("@@@@ Conta não encontrada. @@@@")
    return None


# ---------------------------------------------------
def operacao(cliente, operacao):
    conta = buscar_conta_usuario(cliente)
    if not conta:
        print("@@@@ Nao foi localizada a conta do usuario. @@@@")
        return

    if operacao == "depositar":
        transacao = depositar()

    elif operacao == "sacar":
        transacao = sacar()

    cliente.realizar_transacao(conta, transacao)


# ---------------------------------------------------
def sacar():
    valor = float(input("Informe o valor do saque: "))
    return Saque(valor)


# ---------------------------------------------------
def depositar():
    valor = float(input("Informe o valor do deposito: "))
    return Deposito(valor)


# ---------------------------------------------------
def extrato(cliente):
    conta = buscar_conta_usuario(cliente)
    if not conta:
        print("@@@@ Nao foi localizada a conta do usuario. @@@@")
        return

    print("\n ================= EXTRATO =================")
    transacoes = conta.historico.transacoes

    extrato = ""
    if not transacoes:
        extrato = "\tNão foram realizadas transacoes nessa conta."
    else:
        for transacao in transacoes:
            extrato += f"\n{transacao['data']}, {transacao['tipo']}, R$ {transacao['valor']:.2f}"

    print(extrato)
    print(f"\n\t\tSaldo:\tR$ {conta.saldo:.2f}")
    print("\n ============================================")


# ---------------------------------------------------
def listar_contas(cliente):
    contas = cliente.contas
    if not contas:
        print("@@@@ Usuario nao possui conta. @@@@")
        return

    for conta in contas:
        print("-" * 50)
        print(textwrap.dedent(str(conta)))


# ---------------------------------------------------
def trocar_usuario():
    print("\n==== Usuário desautenticado. ====")
    return None


# ---------------------------------------------------
def menu_abertura():
    menu_abertura = """\n
    ===================  MENU  ===================
    [a]\tAutenticar usuario
    [r]\tRegistrar usuario
    -----------------------
    [q]\tFechar
    \nOpcao escolhida => """
    return input(textwrap.dedent(menu_abertura))


# ---------------------------------------------------
def menu_operacoes():
    menu_operacoes = """\n
    =================  OPERACOES DO USUARIO  =================
    [d]\tDepositar
    [s]\tSacar
    [e]\tExtrato
    ===============  FUNCOES ADMINISTRATIVAS  ================
    [c]\tNova conta
    [l]\tListar contas
    [u]\tAtualizar Dados Usuario
    -----------------------
    [t]\tTrocar Usuario
    [q]\tFechar
    \nOpcao escolhida => """
    return input(textwrap.dedent(menu_operacoes))


# ---------------------------------------------------
def main():
    clientes = []
    contas = []
    usuario = None

    while True:

        if not usuario:
            opcao = menu_abertura()

            if opcao == "a":
                usuario = selecionar_usuario(clientes)
                continue
            elif opcao == "r":
                usuario = criar_usuario(clientes)
                continue
            elif opcao == "q":
                print("Obrigado por ser nosso cliente. Até breve...")
                break
            else:
                print(
                    "\n@@@ Operação inválida, por favor selecione novamente a operação desejada. @@@"
                )
                continue

        opcao = menu_operacoes()

        if opcao == "d":
            operacao(usuario, "depositar")

        elif opcao == "s":
            operacao(usuario, "sacar")

        elif opcao == "e":
            extrato(usuario)

        elif opcao == "u":
            atualizar_usuario(usuario)

        elif opcao == "c":
            numero_conta = len(contas) + 1
            criar_conta(numero_conta, usuario, contas)

        elif opcao == "l":
            listar_contas(usuario)

        elif opcao == "t":
            usuario = trocar_usuario()
            continue
        elif opcao == "q":
            print("Obrigado por ser nosso cliente. Até breve...")
            break

        else:
            print(
                "\n@@@ Operação inválida, por favor selecione novamente a operação desejada. @@@"
            )


main()
