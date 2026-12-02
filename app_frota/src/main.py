import asyncio
import flet as ft
from flet import ListView, Colors, Text, View, Pagelet, NavigationBar, Column, Container

from routes.route import *


def main(page: ft.Page):
    page.title = "PMSC Operacional"
    page.window.width = 400
    page.window.height = 740

    page.window.resizable = False
    page.window.maximized = False

    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.padding = 16

    txt_matricula = ft.TextField(
        hint_text="Ex: joaquin12@gmail.com",
        prefix_icon=ft.Icons.BADGE,
        border_radius=ft.BorderRadius.all(8),
        border_color=ft.Colors.GREY_400,
        color=ft.Colors.BLACK,
        height=48,
        text_size=14,
    )

    txt_senha = ft.TextField(
        hint_text="********",
        password=True,
        can_reveal_password=True,
        prefix_icon=ft.Icons.LOCK,
        border_radius=ft.BorderRadius.all(8),
        border_color=ft.Colors.GREY_400,
        color=ft.Colors.BLACK,
        height=48,
        text_size=14,
    )

    txt_erro = ft.Text("", color="red", size=12, weight=ft.FontWeight.BOLD)

    txt_alarme = ft.Text(
        value="",
        color="#DC2626",
        size=11,
        weight=ft.FontWeight.BOLD,
        text_align=ft.TextAlign.CENTER,
        visible=False,
    )

    campo_odometro = ft.TextField(
        hint_text="Informe a quilometragem",
        suffix=ft.Text("KM", size=10, color="#64748B"),
        keyboard_type=ft.KeyboardType.NUMBER,
        text_size=12,
        width=page.width,
        height=44,
        bgcolor="#F8FAFC",
        border_color="#E2E8F0",
        border_radius=10,
    )

    campo_observacoes = ft.TextField(
        hint_text="Descreva qualquer detalhe, avaria recente, risco na lataria ou anomalia mecânica...",
        multiline=True,
        min_lines=3,
        max_lines=4,
        text_size=11,
        bgcolor="#F8FAFC",
        border_color="#E2E8F0",
        border_radius=10,
    )

    check_giroflex = ft.Switch(
        value=False,
        active_color="#31543D",
    )

    check_sirene = ft.Switch(
        value=False,
        active_color="#31543D",
    )

    check_radio = ft.Switch(
        value=False,
        active_color="#31543D",
    )

    check_kit = ft.Switch(
        value=False,
        active_color="#31543D",
    )

    quantidade_viaturas = ft.Text(
        "0",
        size=14,
        color="#1E293B",
        weight=ft.FontWeight.BOLD,
    )

    txt_alarme = ft.Text(
        value="",
        color="#DC2626",
        size=11,
        weight=ft.FontWeight.BOLD,
        text_align=ft.TextAlign.CENTER,
        visible=False,
    )

    lista_calibragem = ["Excelente", "Regular", "Troca/Crítico"]
    lista_oleo = ["Normal", "Baixo", "Crítico"]

    usuario_logado = {}

    viatura_selecionada = {}
    viatura_recente = {}

    registro_checklist = {}

    estado_checklist = {"combustivel": "3/4",
                        "pneus": "Excelente",
                        "oleo": "Normal",
                        "freios": "OK (Regular)"
                        }

    status_equipamentos = {"Giroflex / Luminosos": True,
                           "Sirene Acústica": True,
                           "Rádio Transceptor": True,
                           "Estepe, Macaco e Chave": True
                           }

    def navegar(route):
        asyncio.create_task(
            page.push_route(route)
        )

    def exibir_alarme(mensagem):
        txt_alarme.value = mensagem
        txt_alarme.visible = True
        page.update()

    def verificar_viatura(var_id):
        contagem = get_count_check(var_id=var_id)
        if contagem % 2 == 0:
            return None
        else:
            dados_v, status_via = get_dados_check(var_id=var_id)
            if status_via == 200:
                return dados_v
            else:
                return None

    def efetuar_login():

        matricula = txt_matricula.value
        senha = txt_senha.value
        tem_erro = False

        if not matricula or not senha:
            txt_erro.value = "Por favor, preencha todos os campos!"
            tem_erro = True
            page.update()

        if tem_erro == False:
            txt_erro.value = ""
            dados, status = logar_user(matricula, senha)

            if status == 201:
                txt_erro.value = dados['msg']
                usuario_logado.update(dados['user'])

                verific_v1 = verificar_viatura(usuario_logado['id_policial'])
                if verific_v1 != None:
                    registro_checklist.update(verific_v1)
                    viatura_selecionada.update(verific_v1['viatura'])

                navegar("/tela_inicial")

            else:
                txt_matricula.value = ""
                txt_senha.value = ""
                txt_erro.value = dados['msg']

    def navegar_paginas(e):
        if e.control.selected_index == 0:
            return navegar('/tela_inicial')

        elif e.control.selected_index == 1:
            return navegar('/viaturas')

    def sair():
        usuario_logado.clear()
        viatura_selecionada.clear()
        registro_checklist.clear()
        txt_matricula.value = ""
        txt_senha.value = ""
        txt_erro.value = ""
        navegar("/")
        return

    def selecionar_viatura(veiculo):
        if viatura_selecionada.get('id_viatura') != veiculo['id_viatura']:
            campo_odometro.value = ""
            campo_observacoes.value = ''

            estado_checklist.update(
                combustivel='3/4',
                pneus='Excelente',
                oleo='Normal',
                freios='OK a(Regular)'
            )

            for nome in status_equipamentos:
                status_equipamentos[nome] = True

        viatura_selecionada.update(veiculo)
        if not campo_busca.value:
            montar_lista_viatura()
        else:
            montar_lista_pesquisa()
        page.update()

    def verificar_status(status):
        contagem = get_count_check(usuario_logado['id_policial'])
        if status == 'turno':
            if contagem % 2 == 0:
                return "Abertura"
            else:
                return "Fechamento"
        elif status == "acao":
            if contagem % 2 == 0:
                return "Iniciar"
            else:
                return "Fechar"

    def identificar_status():
        dados, status_c = get_dados_check(usuario_logado['id_policial'])
        contagem = get_count_check(usuario_logado['id_policial'])
        if status_c == 200:
            if contagem % 2 == 0:
                navegar("/viaturas")
                return
            else:
                viatura_selecionada.update(dados['viatura'])
                navegar("/checklist")
                return

        else:
            navegar("/viaturas")
            return

    def confirmar_viatura():
        if viatura_selecionada:
            exibir_alarme("")
            navegar('/checklist')
        else:
            exibir_alarme("Selecione uma Viatura para continuar!")
            return

    def montar_lista_viatura():
        list_view.controls.clear()

        var_viatura = get_viaturas()

        quantidade_viaturas.value = str(len(var_viatura))

        if len(var_viatura) == 0:
            list_view.controls.append(
                ft.Container(
                    width=float("inf"),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "Nenhuma viatura encontrada.",
                        color="grey600",
                        size=12,
                        text_align=ft.TextAlign.CENTER,
                    ),
                )
            )

        for i in var_viatura:
            if viatura_selecionada.get('id_viatura') == i['id_viatura']:
                selecionada = True
            else:
                selecionada = False

            if i["status_atual"] == "disponivel":
                status = "Operacional"
                cor = "#059669"
                fundo = "#E6F7F0"
                icone = ft.Icons.DIRECTIONS_CAR

            elif i["status_atual"] == "atencao":
                status = "Atenção"
                cor = "#D97706"
                fundo = "#FFF7E6"
                icone = ft.Icons.SHIELD_OUTLINED

            else:
                status = "Oficina"
                cor = "#E05270"
                fundo = "#FFF0F2"
                icone = ft.Icons.BUILD_OUTLINED

            if selecionada:
                icone_selecao = ft.Icons.RADIO_BUTTON_CHECKED
                cor_selecao = "#059669"
                cor_texto = "#059669"
                cor_borda = "#059669"
                texto_selecao = "Selecionada"

            else:
                icone_selecao = ft.Icons.RADIO_BUTTON_UNCHECKED
                cor_selecao = "#94A3B8"
                cor_texto = "grey600"
                cor_borda = "#E2E8F0"

                if i["status_atual"] == "oficina":
                    texto_selecao = "Indisponível"
                else:
                    texto_selecao = "Toque p/ selecionar"

            if i["status_atual"] == "oficina":
                fundo_card = "#F8FAFC"
                opacidade = 0.65
                acao = None

            else:
                fundo_card = "white"
                opacidade = 1
                acao = lambda e, v=i: selecionar_viatura(v)

            list_view.controls.append(
                ft.Container(
                    padding=12,
                    bgcolor=fundo_card,
                    border_radius=14,
                    border=ft.Border.all(
                        1,
                        cor_borda,
                    ),
                    opacity=opacidade,
                    on_click=acao,
                    content=ft.Column(
                        spacing=0,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Row(
                                        spacing=8,
                                        controls=[
                                            ft.Container(
                                                width=32,
                                                height=32,
                                                bgcolor=fundo,
                                                border_radius=10,
                                                alignment=ft.Alignment.CENTER,
                                                content=ft.Icon(
                                                    icone,
                                                    color=cor,
                                                    size=17,
                                                ),
                                            ),
                                            ft.Column(
                                                spacing=2,
                                                controls=[
                                                    ft.Row(
                                                        spacing=6,
                                                        controls=[
                                                            ft.Text(
                                                                i["prefixo"],
                                                                size=12,
                                                                weight=ft.FontWeight.BOLD,
                                                                color="#1A252F",
                                                            ),
                                                            ft.Container(
                                                                content=ft.Text(
                                                                    i["placa"],
                                                                    size=9,
                                                                    color="grey700",
                                                                ),
                                                                bgcolor="#F1F5F9",
                                                                padding=4,
                                                                border_radius=5,
                                                            ),
                                                        ],
                                                    ),
                                                    ft.Text(
                                                        i["modelo"],
                                                        size=10,
                                                        color="grey700",
                                                    ),
                                                ],
                                            ),
                                        ],
                                    ),
                                    ft.Container(
                                        content=ft.Row(
                                            spacing=4,
                                            controls=[
                                                ft.Text(
                                                    "●",
                                                    color=cor,
                                                    size=8,
                                                ),
                                                ft.Text(
                                                    status,
                                                    size=9,
                                                    color=cor,
                                                    weight=ft.FontWeight.BOLD,
                                                ),
                                            ],
                                        ),
                                        bgcolor=fundo,
                                        padding=6,
                                        border_radius=12,
                                    ),
                                ],
                            ),
                            ft.Divider(
                                height=12,
                                color="#F1F5F9",
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Row(
                                        spacing=5,
                                        controls=[
                                            ft.Icon(
                                                ft.Icons.SPEED,
                                                size=12,
                                                color="grey600",
                                            ),
                                            ft.Text(
                                                f'{i["km_atual"]} km',
                                                size=9,
                                                color="grey600",
                                            ),
                                        ],
                                    ),
                                    ft.Row(
                                        spacing=5,
                                        controls=[
                                            ft.Icon(
                                                icone_selecao,
                                                color=cor_selecao,
                                                size=14,
                                            ),
                                            ft.Text(
                                                texto_selecao,
                                                size=9,
                                                color=cor_texto,
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ]
                    ),
                )
            )

        if viatura_selecionada:
            botao_viatura.content = (
                f"Confirmar {viatura_selecionada['prefixo']}"
            )

        else:
            botao_viatura.content = "Selecione uma Viatura"

    def montar_lista_pesquisa():
        list_view.controls.clear()

        if not campo_busca.value.strip():
            montar_lista_viatura()
            page.update()
            return

        var_viatura, status_v = pesquisar_viatura(campo_busca.value.strip())

        if status_v != 200 or "msg" in var_viatura:
            quantidade_viaturas.value = "0"
            list_view.controls.append(
                ft.Container(
                    width=float("inf"),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "Nenhuma viatura encontrada.",
                        color="grey600",
                        size=12,
                        text_align=ft.TextAlign.CENTER,
                    ),
                )
            )

        quantidade_viaturas.value = str(len(var_viatura))

        for i in var_viatura:
            if viatura_selecionada.get('id_viatura') == i['id_viatura']:
                selecionada = True
            else:
                selecionada = False

            if i["status_atual"] == "disponivel":
                status = "Operacional"
                cor = "#059669"
                fundo = "#E6F7F0"
                icone = ft.Icons.DIRECTIONS_CAR

            elif i["status_atual"] == "atencao":
                status = "Atenção"
                cor = "#D97706"
                fundo = "#FFF7E6"
                icone = ft.Icons.SHIELD_OUTLINED

            else:
                status = "Oficina"
                cor = "#E05270"
                fundo = "#FFF0F2"
                icone = ft.Icons.BUILD_OUTLINED

            if selecionada:
                icone_selecao = ft.Icons.RADIO_BUTTON_CHECKED
                cor_selecao = "#059669"
                cor_texto = "#059669"
                cor_borda = "#059669"
                texto_selecao = "Selecionada"

            else:
                icone_selecao = ft.Icons.RADIO_BUTTON_UNCHECKED
                cor_selecao = "#94A3B8"
                cor_texto = "grey600"
                cor_borda = "#E2E8F0"

                if i["status_atual"] == "oficina":
                    texto_selecao = "Indisponível"
                else:
                    texto_selecao = "Toque p/ selecionar"

            if i["status_atual"] == "oficina":
                fundo_card = "#F8FAFC"
                opacidade = 0.65
                acao = None

            else:
                fundo_card = "white"
                opacidade = 1
                acao = lambda e, v=i: selecionar_viatura(v)

            list_view.controls.append(
                ft.Container(
                    padding=12,
                    bgcolor=fundo_card,
                    border_radius=14,
                    border=ft.Border.all(
                        1,
                        cor_borda,
                    ),
                    opacity=opacidade,
                    on_click=acao,
                    content=ft.Column(
                        spacing=0,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Row(
                                        spacing=8,
                                        controls=[
                                            ft.Container(
                                                width=32,
                                                height=32,
                                                bgcolor=fundo,
                                                border_radius=10,
                                                alignment=ft.Alignment.CENTER,
                                                content=ft.Icon(
                                                    icone,
                                                    color=cor,
                                                    size=17,
                                                ),
                                            ),
                                            ft.Column(
                                                spacing=2,
                                                controls=[
                                                    ft.Row(
                                                        spacing=6,
                                                        controls=[
                                                            ft.Text(
                                                                i["prefixo"],
                                                                size=12,
                                                                weight=ft.FontWeight.BOLD,
                                                                color="#1A252F",
                                                            ),
                                                            ft.Container(
                                                                content=ft.Text(
                                                                    i["placa"],
                                                                    size=9,
                                                                    color="grey700",
                                                                ),
                                                                bgcolor="#F1F5F9",
                                                                padding=4,
                                                                border_radius=5,
                                                            ),
                                                        ],
                                                    ),
                                                    ft.Text(
                                                        i["modelo"],
                                                        size=10,
                                                        color="grey700",
                                                    ),
                                                ],
                                            ),
                                        ],
                                    ),
                                    ft.Container(
                                        content=ft.Row(
                                            spacing=4,
                                            controls=[
                                                ft.Text(
                                                    "●",
                                                    color=cor,
                                                    size=8,
                                                ),
                                                ft.Text(
                                                    status,
                                                    size=9,
                                                    color=cor,
                                                    weight=ft.FontWeight.BOLD,
                                                ),
                                            ],
                                        ),
                                        bgcolor=fundo,
                                        padding=6,
                                        border_radius=12,
                                    ),
                                ],
                            ),
                            ft.Divider(
                                height=12,
                                color="#F1F5F9",
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Row(
                                        spacing=5,
                                        controls=[
                                            ft.Icon(
                                                ft.Icons.SPEED,
                                                size=12,
                                                color="grey600",
                                            ),
                                            ft.Text(
                                                f'{i["km_atual"]} km',
                                                size=9,
                                                color="grey600",
                                            ),
                                        ],
                                    ),
                                    ft.Row(
                                        spacing=5,
                                        controls=[
                                            ft.Icon(
                                                icone_selecao,
                                                color=cor_selecao,
                                                size=14,
                                            ),
                                            ft.Text(
                                                texto_selecao,
                                                size=9,
                                                color=cor_texto,
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ]
                    ),
                )
            )

        if viatura_selecionada:
            botao_viatura.content = (
                f"Confirmar {viatura_selecionada['prefixo']}"
            )

        else:
            botao_viatura.content = "Selecione uma Viatura"

    def selecionar_opcao(e):

        linha = e.control.parent

        linha.data = e.control.data

        for botao in linha.controls:
            botao.bgcolor = "#F8FAFC"
            botao.border = ft.Border.all(1, "#E2E8F0")
            botao.content.color = "#64748B"
            botao.content.weight = ft.FontWeight.NORMAL

        e.control.bgcolor = "#31543D"
        e.control.border = ft.Border.all(1, "#31543D")
        e.control.content.color = "white"
        e.control.content.weight = ft.FontWeight.BOLD

        linha.update()

    def criar_opcoes(opcoes, selecionada=None):
        botoes = []

        for opcao in opcoes:
            botoes.append(
                ft.Container(
                    expand=True,
                    padding=ft.Padding(5, 10, 5, 10),
                    bgcolor="#31543D" if opcao == selecionada else "#F8FAFC",
                    border=ft.Border.all(
                        1,
                        "#31543D" if opcao == selecionada else "#E2E8F0",
                    ),
                    border_radius=10,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        opcao,
                        size=10,
                        color="white" if opcao == selecionada else "#64748B",
                        weight=(
                            ft.FontWeight.BOLD
                            if opcao == selecionada
                            else ft.FontWeight.NORMAL
                        ),
                        text_align=ft.TextAlign.CENTER,
                    ),
                    data=opcao if False else opcao,
                    on_click=selecionar_opcao,
                )
            )

        return botoes

    def finalizar_checklist(e):

        if not campo_odometro.value:
            print("Informe a quilometragem.")
            return

        if not campo_calibragem.data or not campo_oleo.data:
            print("Preencha todas as condições mecânicas.")
            return

        if campo_calibragem.data == "Excelente":
            pneus = "ok"

        elif campo_calibragem.data == "Regular":
            pneus = "intermediario"

        else:
            pneus = "ruim"

        # NÍVEL DO ÓLEO

        if campo_oleo.data == "Normal":
            oleo = "alto"

        elif campo_oleo.data == "Baixo":
            oleo = "medio"

        else:
            oleo = "baixo"

        if check_giroflex.value:
            giroflex = "ok"
        else:
            giroflex = "falta"

        if check_sirene.value:
            sirene = "ok"
        else:
            sirene = "falta"

        if check_radio.value:
            radio = "ok"
        else:
            radio = "falta"

        if check_kit.value:
            kit = "ok"
        else:
            kit = "falta"

        if campo_observacoes.value:
            observacoes = campo_observacoes.value
        else:
            observacoes = "nenhum"

        try:
            quilometragem = float(campo_odometro.value)
        except ValueError:
            print("Quilometragem inválida.")
            return

        if quilometragem < 0:
            print("Quilometragem inválida.")
            return

        dados = {
            "viatura_id": viatura_selecionada["id_viatura"],
            "policial_id": usuario_logado["id_policial"],
            "nivel_oleo": oleo,
            "status_pneu": pneus,
            "giroflex": giroflex,
            "sirene": sirene,
            "radio": radio,
            "kit_emergencia": kit,
            "km_abertura": quilometragem,
            "relatorio_problema": observacoes,
        }

        print('Flamingo')
        status_post = post_checklist(dados)

        if status_post == 201:
            print('GERALDO')
            registro_checklist.clear()
            viatura_selecionada.clear()
            viatura_recente.clear()
            navegar("/tela_inicial")
            return
        else:
            print('ERROR')
            navegar("/checklist")
            return

    def montar_checklist_close():
        quilometragem = registro_checklist.get("km_abertura")
        pneus = registro_checklist.get("status_pneu")
        oleo = registro_checklist.get("nivel_oleo")

        # QUILOMETRAGEM

        if quilometragem is not None:
            campo_odometro.value = str(quilometragem)
        else:
            campo_odometro.value = ""

        # ESTADO DOS PNEUS

        if pneus == "ok":
            campo_calibragem.data = "Excelente"

        elif pneus == "intermediario":
            campo_calibragem.data = "Regular"

        elif pneus == "ruim":
            campo_calibragem.data = "Troca/Crítico"

        else:
            campo_calibragem.data = None

        campo_calibragem.controls = criar_opcoes(
            lista_calibragem,
            campo_calibragem.data,
        )

        # NÍVEL DO ÓLEO

        if oleo == "alto":
            campo_oleo.data = "Normal"

        elif oleo == "medio":
            campo_oleo.data = "Baixo"

        elif oleo == "baixo":
            campo_oleo.data = "Crítico"

        else:
            campo_oleo.data = None

        campo_oleo.controls = criar_opcoes(
            lista_oleo,
            campo_oleo.data,
        )

        # EQUIPAMENTOS

        check_giroflex.value = registro_checklist.get("giroflex") == "ok"

        check_sirene.value = registro_checklist.get("sirene") == "ok"

        check_radio.value = registro_checklist.get("radio") == "ok"

        check_kit.value = registro_checklist.get("kit_emergencia") == "ok"

        # OBSERVAÇÕES

        if registro_checklist.get("relatorio_problema") == "nenhum":
            campo_observacoes.value = ""
        else:
            campo_observacoes.value = (
                    registro_checklist.get("relatorio_problema") or ""
            )

    def cancelar_viatura(e):
        if registro_checklist:
            exibir_alarme("Existe uma checklist em aberto.")
            return

        viatura_selecionada.clear()
        navegar("/viaturas")

    def route_change():
        page.views.clear()

        print('-' * 150)
        print("USER:")
        for i in usuario_logado:
            print(f'{i}: {usuario_logado[i]}')

        print('-' * 150)
        print('VIATURA:')

        for i in viatura_selecionada:
            print(f'{i}: {viatura_selecionada[i]}')

        print('-' * 150)
        print('VIATURA_R:')

        for i in viatura_recente:
            print(f'{i}: {viatura_recente[i]}')

        print('-' * 150)
        print('CHECKLIST:')

        for i in registro_checklist:
            print(f'{i}: {registro_checklist[i]}')

        print('-' * 150)

        if page.route != '/' and not usuario_logado:
            navegar('/')

        if page.route == "/viaturas" and registro_checklist:
            exibir_alarme("")
            navegar('/checklist')

        if page.route == '/checklist' and not viatura_selecionada:
            navegar('/tela_inicial')

        if page.route == "/":
            page.views.append(
                ft.View(
                    route="/",
                    bgcolor="#1E293B",
                    padding=0,
                    controls=[
                        ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Column(
                                    controls=[
                                        ft.Image(
                                            src="logo.png",
                                            width=120,

                                        )
                                    ],
                                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                                ft.Divider(height=16, color="transparent"),
                                ft.Container(
                                    bgcolor="white",
                                    border_radius=20,
                                    padding=20,
                                    width=320,
                                    content=ft.Column(
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        spacing=18,
                                        controls=[
                                            ft.Column(
                                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                                spacing=5,
                                                controls=[
                                                    ft.Text(
                                                        "Autenticação de Serviço",
                                                        color="#1a252f",
                                                        size=16,
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                    ft.Text(
                                                        "Informe suas credenciais para checklist e escala operacional",
                                                        color="grey",
                                                        size=11,
                                                        text_align=ft.TextAlign.CENTER,
                                                    ),
                                                ],
                                            ),
                                            ft.Column(
                                                controls=[
                                                    ft.Text(
                                                        "E-MAIL POLICIAL",
                                                        color="#1a252f",
                                                        size=10,
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                    txt_matricula,
                                                ],
                                                spacing=4,
                                            ),
                                            ft.Column(
                                                controls=[
                                                    ft.Text(
                                                        "SENHA / PIN DE ACESSO",
                                                        color="#1a252f",
                                                        size=10,
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                    txt_senha,
                                                ],
                                                spacing=4,
                                            ),
                                            txt_erro,
                                            ft.Container(
                                                content=ft.Row(
                                                    controls=[
                                                        ft.Icon(
                                                            ft.Icons.GPP_GOOD,
                                                            color="grey700",
                                                            size=18,
                                                        ),
                                                        ft.Container(
                                                            content=ft.Text(
                                                                "Ambiente seguro conectado à rede interna do 10º BPM.",
                                                                color="grey700",
                                                                size=10,
                                                            ),
                                                            expand=True,
                                                        ),
                                                    ],
                                                ),
                                                bgcolor="#f5f6f8",
                                                padding=10,
                                                border_radius=8,
                                            ),
                                            ft.Container(
                                                content=ft.Button(
                                                    content=ft.Row(
                                                        controls=[
                                                            ft.Icon(ft.Icons.SHIELD_OUTLINED, size=16),
                                                            ft.Text(
                                                                "Entrar no Turno",
                                                                weight=ft.FontWeight.BOLD,
                                                            ),
                                                            ft.Icon(ft.Icons.ARROW_FORWARD, size=16),
                                                        ],
                                                        alignment=ft.MainAxisAlignment.CENTER,
                                                    ),
                                                    style=ft.ButtonStyle(
                                                        bgcolor="#c0392b",
                                                        color="white",
                                                        shape=ft.RoundedRectangleBorder(radius=10),
                                                    ),
                                                    height=48,
                                                    on_click=lambda _: efetuar_login(),
                                                ),
                                                width=float("inf"),
                                            ),
                                            ft.TextButton(
                                                content=ft.Row(
                                                    controls=[
                                                        ft.Icon(
                                                            ft.Icons.SUPPORT_AGENT,
                                                            color="grey600",
                                                            size=14,
                                                        ),
                                                        ft.Text(
                                                            "Suporte Técnico Operacional (Helpdesk)",
                                                            color="grey600",
                                                            size=11,
                                                        ),
                                                    ],
                                                    alignment=ft.MainAxisAlignment.CENTER,
                                                    spacing=5,
                                                )
                                            ),
                                        ],
                                    ),
                                ),
                            ],

                        )
                    ]
                )
            )

        elif page.route == "/tela_inicial":
            if not usuario_logado:
                navegar('/')
                return

            viatura_recente.clear()

            dados, status = get_dados_check(
                usuario_logado['id_policial']
            )

            if status == 200:
                viatura_recente.update(dados.get('viatura') or "Nenhuma")

            page.views.append(
                View(
                    route="/tela_inicial",
                    bgcolor="#1E293B",
                    padding=0,
                    appbar=ft.AppBar(
                        leading=ft.Container(
                            content=ft.Image(src="logo.png"),
                            padding=6,
                        ),
                        leading_width=50,
                        title=ft.Text(
                            "PMSC Operacional",
                            color="white",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                        ),
                        bgcolor="#111c24",
                        center_title=False,
                        actions=[
                            ft.IconButton(
                                icon=ft.Icons.LOGOUT,
                                icon_color="white",
                                on_click=sair,
                            )
                        ],
                    ),
                    navigation_bar=ft.NavigationBar(
                        selected_index=0,
                        bgcolor="white",
                        indicator_color="#f5dede",
                        on_change=navegar_paginas,
                        destinations=[
                            ft.NavigationBarDestination(
                                icon=ft.Icon(ft.Icons.HOME_OUTLINED),
                                selected_icon=ft.Icon(ft.Icons.HOME),
                                label="Página inicial",
                            ),
                            ft.NavigationBarDestination(
                                icon=ft.Icon(ft.Icons.DIRECTIONS_CAR_OUTLINED),
                                selected_icon=ft.Icon(ft.Icons.DIRECTIONS_CAR_OUTLINED),
                                label="Viaturas",
                            ),
                        ],
                    ),
                    controls=[
                        Container(
                            expand=True,
                            alignment=ft.Alignment.TOP_CENTER,
                            content=Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Container(
                                        margin=ft.Margin(0, 20, 0, 0),
                                        padding=16,
                                        bgcolor="white",
                                        border_radius=15,
                                        width=340,
                                        border=ft.Border(
                                            top=ft.BorderSide(width=4, color="#1e7e34")
                                        ),
                                        content=ft.Column(
                                            controls=[
                                                ft.Row(
                                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                                    controls=[
                                                        ft.Row(
                                                            spacing=10,
                                                            controls=[
                                                                ft.Container(
                                                                    width=46,
                                                                    height=46,
                                                                    bgcolor="#1A252F",
                                                                    border_radius=12,
                                                                    alignment=ft.Alignment.CENTER,
                                                                    content=ft.Text(
                                                                        "PM",
                                                                        color="white",
                                                                        weight=ft.FontWeight.BOLD,
                                                                        size=14,
                                                                    ),
                                                                ),
                                                                ft.Column(
                                                                    spacing=2,
                                                                    controls=[
                                                                        ft.Row(
                                                                            spacing=6,
                                                                            controls=[
                                                                                ft.Text(
                                                                                    f"{usuario_logado['cargo_patente']}",

                                                                                    size=14,
                                                                                    weight=ft.FontWeight.BOLD,
                                                                                    color="#1A252F",
                                                                                ),
                                                                                ft.Container(
                                                                                    content=ft.Text(
                                                                                        "10º BPM",
                                                                                        size=10,
                                                                                        color="grey700",
                                                                                        weight=ft.FontWeight.W_500,
                                                                                    ),
                                                                                    bgcolor="#E2E8F0",
                                                                                    padding=4,
                                                                                    border_radius=4,
                                                                                ),
                                                                            ],
                                                                        ),
                                                                        ft.Text(
                                                                            f"Policial: {usuario_logado['nome']} - {usuario_logado['matricula']}",
                                                                            size=12,
                                                                            color="grey600",
                                                                        ),
                                                                    ],
                                                                ),
                                                            ],
                                                        ),
                                                        ft.Icon(
                                                            icon=ft.Icons.CHECK_CIRCLE_OUTLINED,
                                                            color="grey600",
                                                            size=18,
                                                        ),
                                                    ],
                                                ),
                                                ft.Divider(height=16, color="#E2E8F0"),
                                                ft.Row(
                                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                    controls=[
                                                        ft.Row(
                                                            spacing=6,
                                                            controls=[
                                                                ft.Text("●", color="#F59E0B", size=14),
                                                                ft.Text(
                                                                    "Turno: ",
                                                                    size=12,
                                                                    color="grey700",
                                                                    weight=ft.FontWeight.BOLD,
                                                                ),
                                                                ft.Text(
                                                                    f"Aguardando Checklist de {verificar_status('turno')}",
                                                                    size=12,
                                                                    color="#7B341E",
                                                                    weight=ft.FontWeight.W_500,
                                                                ),
                                                            ],
                                                        ),
                                                    ],
                                                ),
                                            ],
                                        ),
                                    ),

                                    # Card vermelho
                                    ft.Container(
                                        margin=ft.Margin(0, 12, 0, 0),
                                        padding=12,
                                        bgcolor="#B70F33",
                                        border_radius=16,
                                        width=340,
                                        on_click=identificar_status,
                                        content=ft.Row(
                                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                            controls=[
                                                ft.Row(
                                                    spacing=12,
                                                    controls=[
                                                        ft.Container(
                                                            width=46,
                                                            height=46,
                                                            bgcolor="white10",
                                                            border_radius=12,
                                                            alignment=ft.Alignment.CENTER,
                                                            border=ft.Border(
                                                                top=ft.BorderSide(1, "white24"),
                                                                bottom=ft.BorderSide(1, "white24"),
                                                                left=ft.BorderSide(1, "white24"),
                                                                right=ft.BorderSide(1, "white24"),
                                                            ),
                                                            content=ft.Icon(
                                                                icon=ft.Icons.ASSIGNMENT_TURNED_IN_OUTLINED,
                                                                color="white",
                                                                size=20,
                                                            ),
                                                        ),
                                                        ft.Column(
                                                            spacing=2,
                                                            controls=[
                                                                ft.Text(
                                                                    "AÇÃO OBRIGATÓRIA",
                                                                    size=11,
                                                                    color="white70",
                                                                    weight=ft.FontWeight.W_500,
                                                                ),
                                                                ft.Text(
                                                                    f"{verificar_status("acao")} Checklist de Turno",
                                                                    size=14,
                                                                    color="white",
                                                                    weight=ft.FontWeight.BOLD,
                                                                ),
                                                            ],
                                                        ),
                                                    ],
                                                ),
                                                ft.Container(
                                                    width=36,
                                                    height=36,
                                                    bgcolor="white10",
                                                    shape=ft.BoxShape.CIRCLE,
                                                    alignment=ft.Alignment.CENTER,
                                                    content=ft.Icon(
                                                        icon=ft.Icons.ARROW_FORWARD,
                                                        color="white",
                                                        size=16,
                                                    ),
                                                ),
                                            ],
                                        ),

                                    ),

                                    ft.Column(
                                        width=340,
                                        spacing=12,
                                        controls=[
                                            ft.Row(
                                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                                controls=[
                                                    ft.Row(
                                                        spacing=6,
                                                        controls=[
                                                            ft.Icon(
                                                                icon=ft.Icons.ANALYTICS_OUTLINED,
                                                                color="white",
                                                                size=16,
                                                            ),
                                                            ft.Text(
                                                                "SITUAÇÃO DA FROTA HOJE",
                                                                size=12,
                                                                weight=ft.FontWeight.BOLD,
                                                                color="white",
                                                            ),
                                                        ],
                                                    ),
                                                    ft.Text(
                                                        "Atualizado agora",
                                                        size=11,
                                                        color="grey600",
                                                    ),
                                                ],
                                            ),

                                            ft.Row(
                                                alignment=ft.MainAxisAlignment.CENTER,
                                                spacing=10,
                                                controls=[
                                                    ft.Container(
                                                        bgcolor="white",
                                                        border_radius=16,
                                                        padding=12,
                                                        expand=True,
                                                        border=ft.Border(
                                                            top=ft.BorderSide(1, "#E2E8F0"),
                                                            bottom=ft.BorderSide(1, "#E2E8F0"),
                                                            left=ft.BorderSide(1, "#E2E8F0"),
                                                            right=ft.BorderSide(1, "#E2E8F0"),
                                                        ),
                                                        content=ft.Column(
                                                            spacing=6,
                                                            controls=[
                                                                ft.Row(
                                                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                                    controls=[
                                                                        ft.Text(
                                                                            "Sua Viatura Recente",
                                                                            size=10,
                                                                            color="grey600",
                                                                            weight=ft.FontWeight.W_500,
                                                                        ),
                                                                        ft.Container(
                                                                            content=ft.Icon(
                                                                                icon=ft.Icons.DIRECTIONS_CAR_OUTLINED,
                                                                                color="#10B981",
                                                                                size=14,
                                                                            ),
                                                                            bgcolor="#E6F4EA",
                                                                            padding=4,
                                                                            border_radius=6,
                                                                        ),
                                                                    ],
                                                                ),
                                                                ft.Text(
                                                                    viatura_recente.get('modelo', "Nenhuma"),
                                                                    size=18,
                                                                    weight=ft.FontWeight.BOLD,
                                                                    color="#1A252F",
                                                                ),
                                                                ft.Text(
                                                                    viatura_recente.get("prefixo",
                                                                                        "Sem histórico de utilização"),
                                                                    size=10,
                                                                    color="grey600",
                                                                ),
                                                                ft.Divider(height=10, color="#F1F5F9"),
                                                                ft.Row(
                                                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                                    controls=[
                                                                        ft.Text(
                                                                            "Status",
                                                                            size=10,
                                                                            color="grey500",
                                                                        ),
                                                                        ft.Container(
                                                                            content=ft.Row(
                                                                                spacing=4,
                                                                                controls=[
                                                                                    ft.Text(
                                                                                        "●",
                                                                                        color="#10B981",
                                                                                        size=8,
                                                                                    ),
                                                                                    ft.Text(
                                                                                        "Operacional",
                                                                                        size=9,
                                                                                        color="#10B981",
                                                                                        weight=ft.FontWeight.BOLD,
                                                                                    ),
                                                                                ],
                                                                                alignment=ft.MainAxisAlignment.CENTER,
                                                                            ),
                                                                            bgcolor="#E6F4EA",
                                                                            padding=4,
                                                                            border_radius=12,
                                                                        ),
                                                                    ],
                                                                ),
                                                            ],
                                                        ),
                                                    ),

                                                ],
                                            ),
                                        ],
                                    ),
                                ]
                            ),
                        ),
                    ]
                )
            )

        elif page.route == '/viaturas':
            montar_lista_viatura()
            if campo_busca.value:
                montar_lista_pesquisa()

            page.views.append(
                View(
                    route='/viaturas',
                    bgcolor='#1E293B',
                    padding=16,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    navigation_bar=ft.NavigationBar(
                        selected_index=1,
                        bgcolor="white",
                        indicator_color="#f5dede",
                        on_change=navegar_paginas,
                        destinations=[
                            ft.NavigationBarDestination(
                                icon=ft.Icons.HOME_OUTLINED,
                                selected_icon=ft.Icons.HOME,
                                label="Página inicial",
                            ),
                            ft.NavigationBarDestination(
                                icon=ft.Icons.DIRECTIONS_CAR_OUTLINED,
                                selected_icon=ft.Icons.DIRECTIONS_CAR,
                                label="Viaturas",
                            ),
                        ],
                    ),
                    controls=[
                        ft.Container(
                            padding=12,
                            bgcolor="#111C24",
                            border_radius=10,
                            content=ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Row(
                                        spacing=8,
                                        controls=[
                                            ft.Icon(
                                                ft.Icons.SHIELD_OUTLINED,
                                                color="#F59E0B",
                                                size=22,
                                            ),
                                            ft.Column(
                                                spacing=1,
                                                controls=[
                                                    ft.Text(
                                                        "PMSC OPERACIONAL",
                                                        size=11,
                                                        color="white",
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                    ft.Text(
                                                        "10º BPM / 7ª RPM",
                                                        size=9,
                                                        color="grey400",
                                                    ),
                                                ],
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ),
                        ft.Container(
                            margin=ft.Margin(0, 15, 0, 5),
                            content=ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Column(
                                        spacing=3,
                                        controls=[
                                            ft.Text(
                                                "SELEÇÃO DE VIATURAS",
                                                size=16,
                                                color="grey500",
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                            ft.Text(
                                                "Veículos disponíveis para assunção de serviço no 10º BPM",
                                                size=9,
                                                color="grey600",
                                            ),
                                        ],
                                    ),
                                    ft.Container(
                                        padding=8,
                                        bgcolor="#E2E8F0",
                                        border_radius=8,
                                        content=ft.Column(
                                            spacing=1,
                                            controls=[
                                                ft.Text(
                                                    str(quantidade_viaturas.value),
                                                    size=14,
                                                    color="#1E293B",
                                                    weight=ft.FontWeight.BOLD,
                                                ),
                                                ft.Text(
                                                    "Unidades",
                                                    size=9,
                                                    color="grey700",
                                                ),
                                            ],
                                        ),
                                    ),
                                ],
                            ),
                        ),
                        campo_busca,
                        list_view,
                        ft.Column(
                            spacing=8,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                txt_alarme,
                                botao_viatura,
                                ft.Text(
                                    "A assunção vinculará seu prefixo ao checklist operacional do turno.",
                                    size=9,
                                    color="grey500",
                                    text_align=ft.TextAlign.CENTER,
                                ),
                            ],
                        ),
                    ]
                )
            )

        elif page.route == "/checklist":
            if not usuario_logado:
                navegar("/")
                return

            registro_checklist.clear()

            verificacao = verificar_viatura(
                usuario_logado["id_policial"]
            )

            if verificacao is not None:
                registro_checklist.update(verificacao)
                viatura_selecionada.clear()

                viatura_selecionada.update(
                    registro_checklist["viatura"]
                )

            if not viatura_selecionada:
                navegar("/tela_inicial")
                return

            if registro_checklist:
                montar_checklist_close()


            else:

                campo_odometro.value = ""

                campo_observacoes.value = ""

                campo_calibragem.data = None

                campo_oleo.data = None

                campo_calibragem.controls = criar_opcoes(
                    lista_calibragem
                )

                campo_oleo.controls = criar_opcoes(

                    lista_oleo

                )

                check_giroflex.value = False

                check_sirene.value = False

                check_radio.value = False

                check_kit.value = False

            page.views.append(

                View(
                    route="/checklist",

                    bgcolor="#1E293B",

                    padding=10,

                    scroll=ft.ScrollMode.AUTO,

                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Column(
                                    width=370,
                                    spacing=10,
                                    controls=[
                                        ft.Container(
                                            padding=12,
                                            bgcolor="white",
                                            border_radius=14,
                                            content=ft.Row(
                                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                                controls=[
                                                    ft.Column(
                                                        spacing=5,
                                                        expand=True,
                                                        controls=[
                                                            ft.Column(
                                                                spacing=2,
                                                                controls=[
                                                                    ft.Text(
                                                                        usuario_logado['nome'],
                                                                        size=12,
                                                                        color="#1E293B",
                                                                        weight=ft.FontWeight.BOLD,
                                                                    ),
                                                                    ft.Text(
                                                                        f"Matrícula: {usuario_logado['matricula']} • 10º BPM",
                                                                        size=9,
                                                                        color="#94A3B8",
                                                                    ),
                                                                ],
                                                            ),
                                                            ft.Text(
                                                                f"Viatura: {viatura_selecionada['prefixo']} ({viatura_selecionada['modelo']})",
                                                                size=10,
                                                                color="#334155",
                                                                weight=ft.FontWeight.BOLD,
                                                            ),
                                                        ],
                                                    ),
                                                    ft.IconButton(
                                                        icon=ft.Icons.CANCEL_OUTLINED,
                                                        icon_color="#B70F33",
                                                        icon_size=22,
                                                        tooltip="Cancelar seleção da viatura",
                                                        bgcolor="#FFF0F2",
                                                        on_click=cancelar_viatura,
                                                        disabled=bool(registro_checklist),
                                                    ),
                                                ],
                                            ),
                                        ),

                                        ft.Container(
                                            width=370,
                                            padding=12,
                                            bgcolor="white",
                                            border_radius=14,
                                            content=ft.Column(
                                                spacing=10,
                                                controls=[
                                                    ft.Row(
                                                        spacing=7,
                                                        controls=[
                                                            ft.Icon(ft.Icons.SPEED, color="#31543D", size=16),
                                                            ft.Text(
                                                                "1. IDENTIFICAÇÃO & QUILOMETRAGEM",
                                                                size=12,
                                                                color="#1E293B",
                                                                weight=ft.FontWeight.BOLD,
                                                            ),
                                                        ],
                                                    ),
                                                    ft.Text("Odômetro de Partida", size=10, color="#64748B",
                                                            weight=ft.FontWeight.BOLD),
                                                    campo_odometro,

                                                ],
                                            ),
                                        ),
                                        ft.Container(
                                            width=370,
                                            padding=12,
                                            bgcolor="white",
                                            border_radius=14,
                                            content=ft.Column(
                                                spacing=10,
                                                controls=[
                                                    ft.Row(
                                                        spacing=7,
                                                        controls=[
                                                            ft.Icon(ft.Icons.TIRE_REPAIR, color="#31543D", size=16),
                                                            ft.Text(
                                                                "2. CONDIÇÕES MECÂNICAS E PNEUS",
                                                                size=12,
                                                                color="#1E293B",
                                                                weight=ft.FontWeight.BOLD,
                                                            ),
                                                        ],
                                                    ),
                                                    ft.Text("Estado dos Pneus", size=10, color="#64748B",
                                                            weight=ft.FontWeight.BOLD),
                                                    campo_calibragem,
                                                    ft.Text("Nível do Óleo", size=10, color="#64748B",
                                                            weight=ft.FontWeight.BOLD),
                                                    campo_oleo,

                                                ],
                                            ),
                                        ),

                                        ft.Container(
                                            width=370,
                                            padding=12,
                                            bgcolor="white",
                                            border_radius=14,
                                            content=ft.Column(
                                                spacing=10,
                                                controls=[
                                                    ft.Row(
                                                        spacing=7,
                                                        controls=[
                                                            ft.Icon(
                                                                ft.Icons.CHECKLIST_RTL,
                                                                color="#31543D",
                                                                size=16,
                                                            ),
                                                            ft.Text(
                                                                "3. EQUIPAMENTOS & SINALIZAÇÃO",
                                                                size=12,
                                                                color="#1E293B",
                                                                weight=ft.FontWeight.BOLD,
                                                            ),
                                                        ],
                                                    ),

                                                    ft.Row(
                                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                        controls=[
                                                            ft.Row(
                                                                spacing=8,
                                                                expand=True,
                                                                controls=[
                                                                    ft.Icon(
                                                                        ft.Icons.WB_SUNNY_OUTLINED,
                                                                        size=15,
                                                                        color="#64748B",
                                                                    ),
                                                                    ft.Column(
                                                                        spacing=1,
                                                                        controls=[
                                                                            ft.Text(
                                                                                "Giroflex / Luminosos",
                                                                                size=10,
                                                                                color="#334155",
                                                                                weight=ft.FontWeight.BOLD,
                                                                            ),
                                                                            ft.Text(
                                                                                "Frontal e traseiro funcionando",
                                                                                size=9,
                                                                                color="#94A3B8",
                                                                            ),
                                                                        ],
                                                                    ),
                                                                ],
                                                            ),
                                                            check_giroflex,
                                                        ],
                                                    ),

                                                    ft.Row(
                                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                        controls=[
                                                            ft.Row(
                                                                spacing=8,
                                                                expand=True,
                                                                controls=[
                                                                    ft.Icon(
                                                                        ft.Icons.VOLUME_UP_OUTLINED,
                                                                        size=15,
                                                                        color="#64748B",
                                                                    ),
                                                                    ft.Column(
                                                                        spacing=1,
                                                                        controls=[
                                                                            ft.Text(
                                                                                "Sirene Acústica",
                                                                                size=10,
                                                                                color="#334155",
                                                                                weight=ft.FontWeight.BOLD,
                                                                            ),
                                                                            ft.Text(
                                                                                "Módulos Yelp, Wail e Buzina",
                                                                                size=9,
                                                                                color="#94A3B8",
                                                                            ),
                                                                        ],
                                                                    ),
                                                                ],
                                                            ),
                                                            check_sirene,
                                                        ],
                                                    ),

                                                    ft.Row(
                                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                        controls=[
                                                            ft.Row(
                                                                spacing=8,
                                                                expand=True,
                                                                controls=[
                                                                    ft.Icon(
                                                                        ft.Icons.SPEAKER_OUTLINED,
                                                                        size=15,
                                                                        color="#64748B",
                                                                    ),
                                                                    ft.Column(
                                                                        spacing=1,
                                                                        controls=[
                                                                            ft.Text(
                                                                                "Rádio Transceptor",
                                                                                size=10,
                                                                                color="#334155",
                                                                                weight=ft.FontWeight.BOLD,
                                                                            ),
                                                                            ft.Text(
                                                                                "Canal COPOM operacional",
                                                                                size=9,
                                                                                color="#94A3B8",
                                                                            ),
                                                                        ],
                                                                    ),
                                                                ],
                                                            ),
                                                            check_radio,
                                                        ],
                                                    ),

                                                    ft.Row(
                                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                        controls=[
                                                            ft.Row(
                                                                spacing=8,
                                                                expand=True,
                                                                controls=[
                                                                    ft.Icon(
                                                                        ft.Icons.TIRE_REPAIR,
                                                                        size=15,
                                                                        color="#64748B",
                                                                    ),
                                                                    ft.Column(
                                                                        spacing=1,
                                                                        controls=[
                                                                            ft.Text(
                                                                                "Estepe, Macaco e Chave",
                                                                                size=10,
                                                                                color="#334155",
                                                                                weight=ft.FontWeight.BOLD,
                                                                            ),
                                                                            ft.Text(
                                                                                "Kit de emergência no porta-malas",
                                                                                size=9,
                                                                                color="#94A3B8",
                                                                            ),
                                                                        ],
                                                                    ),
                                                                ],
                                                            ),
                                                            check_kit,
                                                        ],
                                                    ),
                                                ],
                                            ),
                                        ),

                                        ft.Button(
                                            content="Finalizar Check-list",
                                            width=370,
                                            height=46,
                                            style=ft.ButtonStyle(
                                                bgcolor="#31543D",
                                                color="white",
                                                shape=ft.RoundedRectangleBorder(radius=10),
                                            ),
                                            on_click=finalizar_checklist,
                                        ),
                                    ],
                                )
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        )
                    ],
                )
            )

        page.update()

    list_view = ft.ListView(spacing=10, expand=True, )

    campo_busca = ft.TextField(
        hint_text="Buscar por prefixo...",
        prefix_icon=ft.Icons.SEARCH,

        height=44,
        text_size=11,
        bgcolor="white",
        border_radius=12,
        border_color="#E2E8F0",
        on_change=montar_lista_pesquisa,
    )

    botao_viatura = ft.Button(
        content="Selecione uma Viatura",
        height=46,
        width=370,
        style=ft.ButtonStyle(
            bgcolor="#CBD5E1",
            color="white",
            shape=ft.RoundedRectangleBorder(radius=10),
        ),
        on_click=confirmar_viatura,
    )

    campo_calibragem = ft.Row(
        spacing=6,
        controls=criar_opcoes(lista_calibragem)
    )

    campo_oleo = ft.Row(
        spacing=6,
        controls=criar_opcoes(lista_oleo)
    )

    page.on_route_change = route_change

    page.update()
    route_change()


if __name__ == "__main__":
    ft.run(main)
