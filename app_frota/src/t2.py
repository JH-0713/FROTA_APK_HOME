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

    usuario_logado = {}
    viatura_selecionada = {}
    veiculos = []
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

    def efetuar_login():
        if not txt_matricula.value or not txt_senha.value:
            txt_erro.value = "Por favor, preencha todos os campos!"
        else:
            resposta, codigo = logar_user(txt_matricula.value, txt_senha.value)
            if codigo == 201:
                usuario_logado.update(resposta['user'])
                usuario_logado.pop('senha', None)
                txt_senha.value = ""
                txt_matricula.value = ""
                navegar('/tela_inicial')
            txt_erro.value = resposta.get('msg', 'Erro no login')
        page.update()

    campo_odometro = ft.TextField(
        value="45210",
        hint_text="Informe a quilometragem",
        suffix=ft.Text("KM", size=10, color="#64748B"),
        keyboard_type=ft.KeyboardType.NUMBER,
        text_size=12,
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

    def criar_opcoes(grupo, opcoes):
        controles = []
        for opcao in opcoes:
            ativo = estado_checklist[grupo] == opcao
            controles.append(
                ft.Container(
                    expand=True,
                    padding=ft.Padding(5, 10, 5, 10),
                    bgcolor="#31543D" if ativo else "#F8FAFC",
                    border=ft.Border.all(
                        1, "#31543D" if ativo else "#E2E8F0"
                    ),
                    border_radius=10,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        opcao,
                        size=10,
                        color="white" if ativo else "#64748B",
                        weight=ft.FontWeight.BOLD if ativo else ft.FontWeight.NORMAL,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    on_click=lambda e, g=grupo, v=opcao: selecionar_opcao(g, v),
                )
            )
        return ft.Row(spacing=6, controls=controles)

    def criar_secao_checklist(titulo, icone, controles):
        return ft.Container(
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
                            ft.Icon(icone, color="#31543D", size=16),
                            ft.Text(
                                titulo,
                                size=12,
                                color="#1E293B",
                                weight=ft.FontWeight.BOLD,
                            ),
                        ],
                    ),
                    *controles,
                ],
            ),
        )

    def selecionar_opcao(grupo, valor):
        estado_checklist[grupo] = valor
        route_change()

    def atualizar_equipamento(nome, valor):
        status_equipamentos[nome] = valor

    def finalizar_checklist(e):
        try:
            km = float(campo_odometro.value)
            if km < 0:
                raise ValueError()
        except (ValueError, TypeError):
            page.open(ft.SnackBar(ft.Text('Informe uma quilometragem válida.')))
            return
        page.open(ft.SnackBar(ft.Text('Checklist preenchido. Ainda não salvo no banco.')))

    def selecionar_viatura(veiculo):
        if viatura_selecionada.get('id_viatura') != veiculo['id_viatura']:
            campo_odometro.value = str(veiculo['km_atual'])
            campo_observacoes.value = ''

            estado_checklist.update(
                combustivel='3/4',
                pneus='Excelente',
                oleo='Normal',
                freios='OK (Regular)'
            )

            for nome in status_equipamentos:
                status_equipamentos[nome] = True


        viatura_selecionada.update(veiculo)
        montar_viatura()
        page.update()

    def montar_viatura(e=None):
        list_view.controls.clear()
        busca = (campo_busca.value or '').lower().strip()
        for veiculo in veiculos:
            if not any(busca in str(veiculo[c]).lower() for c in ('prefixo', 'placa', 'modelo')):
                continue
            selecionada = (
                    viatura_selecionada.get("id_viatura") == veiculo["id_viatura"]
            )
            status = {"disponivel": "Operacional", "atencao": "Atenção", "oficina": "Oficina"}.get(
                veiculo["status_atual"], veiculo["status_atual"])

            if status == "Operacional":
                cor = "#059669"
                fundo = "#E6F7F0"
                icone = ft.Icons.DIRECTIONS_CAR
            elif status == "Atenção":
                cor = "#D97706"
                fundo = "#FFF7E6"
                icone = ft.Icons.SHIELD_OUTLINED
            else:
                cor = "#E05270"
                fundo = "#FFF0F2"
                icone = ft.Icons.BUILD_OUTLINED

            conteudo_card = [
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
                                    content=ft.Icon(icone, color=cor, size=17),
                                ),
                                ft.Column(
                                    spacing=2,
                                    controls=[
                                        ft.Row(
                                            spacing=6,
                                            controls=[
                                                ft.Text(
                                                    veiculo["prefixo"],
                                                    size=12,
                                                    weight=ft.FontWeight.BOLD,
                                                    color="#1A252F",
                                                ),
                                                ft.Container(
                                                    content=ft.Text(
                                                        veiculo["placa"],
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
                                            veiculo["modelo"],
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
                                    ft.Text("●", color=cor, size=8),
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
                ft.Divider(height=12, color="#F1F5F9"),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            spacing=5,
                            controls=[
                                ft.Icon(ft.Icons.SPEED, size=12, color="grey600"),
                                ft.Text(
                                    f'{veiculo["km_atual"]} km',
                                    size=9,
                                    color="grey600",
                                ),
                            ],
                        ),
                        ft.Row(
                            spacing=5,
                            controls=[
                                ft.Icon(
                                    ft.Icons.RADIO_BUTTON_CHECKED
                                    if selecionada
                                    else ft.Icons.RADIO_BUTTON_UNCHECKED,
                                    color="#059669" if selecionada else "#94A3B8",
                                    size=14,
                                ),
                                ft.Text(
                                    "Selecionada"
                                    if selecionada
                                    else (
                                        "Indisponível"
                                        if not (veiculo["status_atual"] != "oficina")
                                        else "Toque p/ selecionar"
                                    ),
                                    size=9,
                                    color="#059669"
                                    if selecionada
                                    else "grey600",
                                ),
                            ],
                        ),
                    ],
                ),
            ]

            list_view.controls.append(
                ft.Container(
                    padding=12,
                    bgcolor="#F8FAFC" if not (veiculo["status_atual"] != "oficina") else "white",
                    border_radius=14,
                    border=ft.Border.all(
                        1,
                        "#059669" if selecionada else "#E2E8F0",
                    ),
                    opacity=0.65 if not (veiculo["status_atual"] != "oficina") else 1,
                    content=ft.Column(spacing=0, controls=conteudo_card),
                    on_click=(
                        lambda e, v=veiculo: selecionar_viatura(v)
                        if v["status_atual"] != "oficina"
                        else None
                    ),
                )
            )
        if not list_view.controls:
            list_view.controls.append(ft.Text('Nenhuma viatura encontrada.', color='grey600', size=12))
        botao_viatura.disabled = not viatura_selecionada
        botao_viatura.content = f"Confirmar {viatura_selecionada['prefixo']}" if viatura_selecionada else 'Selecione uma Viatura'
        if e is not None:
            page.update()

    def confirmar_viatura(e):
        if viatura_selecionada:
             navegar('/checklist')

    def navegar_paginas(e):
        if e.control.selected_index == 0:
            if viatura_selecionada:
                return navegar('/checklist')
            else:
                return navegar('/viaturas')

        elif e.control.selected_index == 1:
            return navegar('/tela_inicial')

        elif e.control.selected_index == 2:
            return navegar('/viaturas')

    def sair(e):
        usuario_logado.clear()
        viatura_selecionada.clear()
        navegar('/')

    def cadastrar_checklist(e):
        if not usuario_logado:
            page.go('/login')

        if not viatura_selecionada:
            page.go('/viaturas')
            return

        if (
                not campo_odometro.value
                or not campo_combustivel.value
                or not campo_pneus.value
                or not campo_oleo.value
                or not campo_freios.value
        ):
            txt_checklist.value = "Preencha todos os campos obrigatórios."
            txt_checklist.color = "red"
            page.update()
            return

        try:
            dados = {
                "id_usuario": usuario_logado["id_usuario"],
                "id_viatura": viatura_selecionada["id_viatura"],
                "odometro": int(campo_odometro.value),
                "combustivel": campo_combustivel.value,
                "pneus": campo_pneus.value,
                "oleo": campo_oleo.value,
                "freios": campo_freios.value,
                "giroflex": campo_giroflex.value,
                "sirene": campo_sirene.value,
                "radio": campo_radio.value,
                "estepe": campo_estepe.value,
                "observacoes": campo_observacoes.value,
            }

            resultado = requests.post(
                f"{api_url}/cadastrar_checklist",
                json=dados,
                timeout=10,
            )

            if resultado.status_code in (200, 201):
                txt_checklist.value = "Checklist cadastrada com sucesso!"
                txt_checklist.color = "green"
            else:
                txt_checklist.value = "Erro ao cadastrar checklist."
                txt_checklist.color = "red"

        except Exception as erro:
            txt_checklist.value = str(erro)
            txt_checklist.color = "red"

        page.update()

    list_view = ft.ListView(spacing=10, expand=True)

    campo_busca = ft.TextField(
        hint_text="Buscar por prefixo, modelo ou placa...",
        prefix_icon=ft.Icons.SEARCH,

        height=44,
        text_size=11,
        bgcolor="white",
        border_radius=12,
        border_color="#E2E8F0",
        on_change=montar_viatura,
    )

    botao_viatura = ft.Button(
        content="Selecione uma Viatura",
        disabled=True,
        height=46,
        width=370,
        style=ft.ButtonStyle(
            bgcolor="#CBD5E1",
            color="white",
            shape=ft.RoundedRectangleBorder(radius=10),
        ),
        on_click=confirmar_viatura,
    )

    campo_combustivel = ft.SegmentedButton(
        selected=set(),
        allow_empty_selection=True,
        allow_multiple_selection=False,
        segments=[
            ft.Segment(value="1/4", label=ft.Text("1/4", size=10)),
            ft.Segment(value="1/2", label=ft.Text("1/2", size=10)),
            ft.Segment(value="3/4", label=ft.Text("3/4", size=10)),
            ft.Segment(value="Cheio", label=ft.Text("Cheio", size=10)),
        ],
    )

    campo_pneus = ft.SegmentedButton(
        selected=set(),
        allow_empty_selection=True,
        allow_multiple_selection=False,
        segments=[
            ft.Segment(value="ok", label=ft.Text("Excelente", size=10)),
            ft.Segment(value="intermediario", label=ft.Text("Regular", size=10)),
            ft.Segment(value="ruim", label=ft.Text("Troca/Crítico", size=10)),
        ],
    )

    campo_oleo = ft.SegmentedButton(
        selected=set(),
        allow_empty_selection=True,
        allow_multiple_selection=False,
        segments=[
            ft.Segment(value="alto", label=ft.Text("Alto", size=10)),
            ft.Segment(value="medio", label=ft.Text("Normal", size=10)),
            ft.Segment(value="baixo", label=ft.Text("Baixo", size=10)),
        ],
    )

    campo_freios = ft.SegmentedButton(
        selected=set(),
        allow_empty_selection=True,
        allow_multiple_selection=False,
        segments=[
            ft.Segment(value="ok", label=ft.Text("OK (Regular)", size=10)),
            ft.Segment(value="atencao", label=ft.Text("Atenção", size=10)),
        ],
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

    check_kit_emergencia = ft.Switch(
        value=False,
        active_color="#31543D",
    )

    campo_observacoes = ft.TextField(
        hint_text="Descreva possíveis avarias ou observações...",
        multiline=True,
        min_lines=3,
        max_lines=5,
        border_radius=8,
        border_color="#CBD5E1",
        color="#334155",
        text_size=12,
    )

    txt_checklist = ft.Text(
        value="",
        size=11,
        weight=ft.FontWeight.BOLD,
    )

    def route_change(e=None):
        page.views.clear()
        if page.route != '/' and not usuario_logado:
            page.run_task(navegar, '/')
            return
        if page.route == '/checklist' and not viatura_selecionada:
            page.run_task(navegar, '/viaturas')
            return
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
                                                    on_click=efetuar_login,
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
                page.run_task(navegar, '/')

            else:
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
                            selected_index=1,
                            bgcolor="white",
                            indicator_color="#f5dede",
                            on_change=navegar_paginas,
                            destinations=[
                                ft.NavigationBarDestination(
                                    icon=ft.Icon(ft.Icons.CHECKLIST_OUTLINED, color='black'),
                                    selected_icon=ft.Icon(ft.Icons.CHECKLIST_OUTLINED, color='black'),
                                    label="Check-list",
                                ),
                                ft.NavigationBarDestination(
                                    icon=ft.Icon(ft.Icons.HOME_OUTLINED, color='black'),
                                    selected_icon=ft.Icon(ft.Icons.HOME_OUTLINED, color='black'),
                                    label="Página inicial",
                                ),
                                ft.NavigationBarDestination(
                                    icon=ft.Icon(ft.Icons.DIRECTIONS_CAR_OUTLINED, color='black'),
                                    selected_icon=ft.Icon(ft.Icons.DIRECTIONS_CAR_OUTLINED, color='black'),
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
                                                                        "Aguardando Checklist de Abertura",
                                                                        size=12,
                                                                        color="#7B341E",
                                                                        weight=ft.FontWeight.W_500,
                                                                    ),
                                                                ],
                                                            ),
                                                            ft.Container(
                                                                content=ft.Text(
                                                                    "Pendente",
                                                                    size=10,
                                                                    color="#7B341E",
                                                                    weight=ft.FontWeight.BOLD,
                                                                ),
                                                                bgcolor="#FEF3C7",
                                                                padding=6,
                                                                border_radius=12,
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
                                            on_click=lambda e: page.run_task(navegar, "/viaturas"),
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
                                                                        "Iniciar Checklist de Turno",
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

                                                # Linha dos dois cards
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
                                                                        "M-0124",
                                                                        size=18,
                                                                        weight=ft.FontWeight.BOLD,
                                                                        color="#1A252F",
                                                                    ),
                                                                    ft.Text(
                                                                        "Renault Duster • 45.210 km",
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
                                                                                "Último Alerta",
                                                                                size=10,
                                                                                color="grey600",
                                                                                weight=ft.FontWeight.W_500,
                                                                            ),
                                                                            ft.Container(
                                                                                content=ft.Icon(
                                                                                    icon=ft.Icons.WARNING_AMBER_ROUNDED,
                                                                                    color="#D97706",
                                                                                    size=14,
                                                                                ),
                                                                                bgcolor="#FEF3C7",
                                                                                padding=4,
                                                                                border_radius=6,
                                                                            ),
                                                                        ],
                                                                    ),
                                                                    ft.Text(
                                                                        "RP-09",
                                                                        size=18,
                                                                        weight=ft.FontWeight.BOLD,
                                                                        color="#1A252F",
                                                                    ),
                                                                    ft.Text(
                                                                        "Óleo Baixo verificado",
                                                                        size=10,
                                                                        color="#7B341E",
                                                                        weight=ft.FontWeight.W_500,
                                                                    ),
                                                                    ft.Divider(height=10, color="#F1F5F9"),
                                                                    ft.Row(
                                                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                                        controls=[
                                                                            ft.Text(
                                                                                "Ação",
                                                                                size=10,
                                                                                color="grey500",
                                                                            ),
                                                                            ft.Container(
                                                                                content=ft.Row(
                                                                                    spacing=4,
                                                                                    controls=[
                                                                                        ft.Text(
                                                                                            "●",
                                                                                            color="#D97706",
                                                                                            size=8,
                                                                                        ),
                                                                                        ft.Text(
                                                                                            "Atenção",
                                                                                            size=9,
                                                                                            color="#D97706",
                                                                                            weight=ft.FontWeight.BOLD,
                                                                                        ),
                                                                                    ],
                                                                                    alignment=ft.MainAxisAlignment.CENTER,
                                                                                ),
                                                                                bgcolor="#FEF3C7",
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
            veiculos.clear()
            dados = get_viaturas()
            if isinstance(dados, list):
                veiculos.extend(dados)
            montar_viatura()
            page.views.append(
                ft.View(
                    route='/viaturas',
                    bgcolor='#1E293B',
                    padding=16,
                    navigation_bar=ft.NavigationBar(
                        selected_index=2,
                        bgcolor="white",
                        indicator_color="#f5dede",
                        on_change=navegar_paginas,
                        destinations=[
                            ft.NavigationBarDestination(
                                icon=ft.Icons.CHECKLIST_OUTLINED,
                                selected_icon=ft.Icons.CHECKLIST,
                                label="Check-list",
                            ),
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
                                                        "10º BPM",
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
                                                color="#1E293B",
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
                                                    str(len(veiculos)),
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
                            controls=[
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
        elif page.route == '/checklist':
            page.views.append(
                View(
                    route='/checklist',
                    bgcolor='#1E293B',
                    padding=16,
                    scroll=ft.ScrollMode.AUTO,
                    navigation_bar=ft.NavigationBar(
                        selected_index=0,
                        bgcolor="white",
                        indicator_color="#f5dede",
                        on_change=navegar_paginas,
                        destinations=[
                            ft.NavigationBarDestination(
                                icon=ft.Icons.CHECKLIST_OUTLINED,
                                selected_icon=ft.Icons.CHECKLIST,
                                label="Check-list",
                            ),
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
                        ft.Column(
                            width=370,
                            spacing=10,
                            controls=[
                                # INFORMAÇÕES DO USUÁRIO E DA VIATURA

                                ft.Container(
                                    padding=12,
                                    bgcolor="white",
                                    border_radius=14,
                                    content=ft.Column(
                                        spacing=5,
                                        controls=[
                                            ft.Row(
                                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                                controls=[
                                                    ft.Column(
                                                        spacing=2,
                                                        controls=[
                                                            ft.Text(
                                                                str(usuario_logado.get("nome", "")),
                                                                size=12,
                                                                color="#1E293B",
                                                                weight=ft.FontWeight.BOLD,
                                                            ),
                                                            ft.Text(
                                                                f"Matrícula: {usuario_logado.get('matricula', '')} • 10º BPM",
                                                                size=9,
                                                                color="#94A3B8",
                                                            ),
                                                        ],
                                                    ),
                                                    ft.Container(
                                                        padding=6,
                                                        bgcolor="#E6F7F0",
                                                        border_radius=10,
                                                        content=ft.Text(
                                                            "Em Serviço",
                                                            size=9,
                                                            color="#059669",
                                                            weight=ft.FontWeight.BOLD,
                                                        ),
                                                    ),
                                                ],
                                            ),
                                            ft.Text(
                                                f"Viatura: {viatura_selecionada.get('prefixo', '')} "
                                                f"({viatura_selecionada.get('modelo', '')})",
                                                size=10,
                                                color="#334155",
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                        ],
                                    ),
                                ),

                                # 1. IDENTIFICAÇÃO E QUILOMETRAGEM

                                ft.Container(
                                    padding=12,
                                    bgcolor="white",
                                    border_radius=14,
                                    content=ft.Column(
                                        spacing=10,
                                        controls=[
                                            ft.Row(
                                                spacing=8,
                                                controls=[
                                                    ft.Icon(
                                                        ft.Icons.SPEED,
                                                        size=18,
                                                        color="#31543D",
                                                    ),
                                                    ft.Text(
                                                        "1. IDENTIFICAÇÃO & QUILOMETRAGEM",
                                                        size=11,
                                                        color="#1E293B",
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                ],
                                            ),
                                            ft.Divider(
                                                height=1,
                                                color="#E2E8F0",
                                            ),
                                            ft.Text(
                                                "Odômetro de Partida",
                                                size=10,
                                                color="#64748B",
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                            campo_odometro,
                                            ft.Text(
                                                "Nível de Combustível",
                                                size=10,
                                                color="#64748B",
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                            campo_combustivel,
                                        ],
                                    ),
                                ),

                                # 2. CONDIÇÕES MECÂNICAS E PNEUS

                                ft.Container(
                                    padding=12,
                                    bgcolor="white",
                                    border_radius=14,
                                    content=ft.Column(
                                        spacing=10,
                                        controls=[
                                            ft.Row(
                                                spacing=8,
                                                controls=[
                                                    ft.Icon(
                                                        ft.Icons.TIRE_REPAIR,
                                                        size=18,
                                                        color="#31543D",
                                                    ),
                                                    ft.Text(
                                                        "2. CONDIÇÕES MECÂNICAS E PNEUS",
                                                        size=11,
                                                        color="#1E293B",
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                ],
                                            ),
                                            ft.Divider(
                                                height=1,
                                                color="#E2E8F0",
                                            ),
                                            ft.Text(
                                                "Estado dos Pneus",
                                                size=10,
                                                color="#64748B",
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                            campo_pneus,
                                            ft.Text(
                                                "Nível do Óleo",
                                                size=10,
                                                color="#64748B",
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                            campo_oleo,
                                            ft.Text(
                                                "Freios e Fluidos",
                                                size=10,
                                                color="#64748B",
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                            campo_freios,
                                        ],
                                    ),
                                ),

                                # 3. EQUIPAMENTOS E SINALIZAÇÃO

                                ft.Container(
                                    padding=12,
                                    bgcolor="white",
                                    border_radius=14,
                                    content=ft.Column(
                                        spacing=10,
                                        controls=[
                                            ft.Row(
                                                spacing=8,
                                                controls=[
                                                    ft.Icon(
                                                        ft.Icons.CHECKLIST_RTL,
                                                        size=18,
                                                        color="#31543D",
                                                    ),
                                                    ft.Text(
                                                        "3. EQUIPAMENTOS & SINALIZAÇÃO",
                                                        size=11,
                                                        color="#1E293B",
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                ],
                                            ),
                                            ft.Divider(
                                                height=1,
                                                color="#E2E8F0",
                                            ),

                                            # GIROFLEX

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
                                                    campo_giroflex,
                                                ],
                                            ),

                                            # SIRENE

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
                                                    campo_sirene,
                                                ],
                                            ),

                                            # RÁDIO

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
                                                    campo_radio,
                                                ],
                                            ),

                                            # ESTEPE, MACACO E CHAVE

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
                                                    campo_estepe,
                                                ],
                                            ),
                                        ],
                                    ),
                                ),

                                # 4. OBSERVAÇÕES E AVARIAS

                                ft.Container(
                                    padding=12,
                                    bgcolor="white",
                                    border_radius=14,
                                    content=ft.Column(
                                        spacing=10,
                                        controls=[
                                            ft.Row(
                                                spacing=8,
                                                controls=[
                                                    ft.Icon(
                                                        ft.Icons.EDIT_NOTE,
                                                        size=18,
                                                        color="#31543D",
                                                    ),
                                                    ft.Text(
                                                        "4. OBSERVAÇÕES / AVARIAS",
                                                        size=11,
                                                        color="#1E293B",
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                ],
                                            ),
                                            ft.Divider(
                                                height=1,
                                                color="#E2E8F0",
                                            ),
                                            campo_observacoes,
                                        ],
                                    ),
                                ),

                                # BOTÃO DE CADASTRO

                                txt_checklist,

                                ft.Button(
                                    content="Finalizar Check-list",
                                    width=370,
                                    height=46,
                                    style=ft.ButtonStyle(
                                        bgcolor="#31543D",
                                        color="white",
                                        shape=ft.RoundedRectangleBorder(
                                            radius=10,
                                        ),
                                    ),
                                    on_click=cadastrar_checklist,
                                ),
                            ],
                        ),
                    ],
                )
            )
        page.update()

    page.on_route_change = route_change
    route_change()


if __name__ == '__main__':
    ft.run(main)
