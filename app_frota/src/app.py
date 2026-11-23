import flet as ft
from routes.route import *

def main(page: ft.Page):
    page.title = "PMSC Operacional - Login"
    page.window.width = 400
    page.window.height = 740
    page.window.resizable = False
    page.window.maximized = False
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.padding = 16
    page.bgcolor = "#1E293B"

    txt_matricula = ft.TextField(
        hint_text="Ex: joaquin12@gmail.com",
        prefix_icon=ft.Icons.BADGE,
        border_radius=ft.BorderRadius.all(8),
        border_color=ft.Colors.GREY_400,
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
        height=48,
        text_size=14,
    )

    txt_erro = ft.Text("", color="red", size=12, weight=ft.FontWeight.BOLD)

    tela_principal = ft.Column(
        controls=[],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    # ---------------- DADOS DAS VIATURAS ----------------

    veiculos = get_viaturas()

    estado_viaturas = {
        "filtro": "Todos",
        "busca": "",
        "selecionada": None,
    }

    lista_veiculos = ft.Column(spacing=10)
    filtros_container = ft.Row(spacing=6, scroll=ft.ScrollMode.AUTO)

    # ---------------- DADOS E CONTROLES DO CHECK-LIST ----------------

    estado_checklist = {
        "combustivel": "3/4",
        "pneus": "Excelente",
        "oleo": "Normal",
        "freios": "OK (Regular)",
        "foto": "",
    }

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

    status_equipamentos = {
        "Giroflex / Luminosos": True,
        "Sirene Acústica": True,
        "Rádio Transceptor": True,
        "Estepe, Macaco e Chave": True,
    }

    controles_equipamentos = {}

    def selecionar_opcao(grupo, valor):
        estado_checklist[grupo] = valor
        mostrar_checklist()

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
            user_log = logar_user(matricula, senha)

            if user_log[1] == 201:
                mudar_para_dashboard()

            else:
                txt_matricula.value = ""
                txt_senha.value = ""
                txt_erro.value = user_log[0]['msg']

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

    def atualizar_equipamento(nome, valor):
        status_equipamentos[nome] = valor

    def anexar_foto(e):
        page.snack_bar = ft.SnackBar(
            content=ft.Text(
                "Para anexar fotos, precisamos configurar o seletor de arquivos nesta versão."
            )
        )
        page.snack_bar.open = True
        page.update()

    def finalizar_checklist(e):
        prefixo = estado_viaturas["selecionada"]
        if not prefixo:
            page.snack_bar = ft.SnackBar(
                content=ft.Text("Selecione uma viatura antes de finalizar o checklist.")
            )
        elif not campo_odometro.value or not campo_odometro.value.isdigit():
            page.snack_bar = ft.SnackBar(
                content=ft.Text("Informe uma quilometragem válida.")
            )
        else:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"Checklist da viatura {prefixo} preenchido. Ainda não foi salvo em banco de dados.")
            )
        page.snack_bar.open = True
        page.update()

    def mostrar_checklist():
        page.appbar = None
        navigation_bar.selected_index = 0

        prefixo = estado_viaturas["selecionada"]
        veiculo_selecionado = next(
            (v for v in veiculos if v["prefixo"] == prefixo), None
        )

        if veiculo_selecionado:
            texto_viatura = f"Viatura: {veiculo_selecionado['prefixo']} ({veiculo_selecionado['modelo']})"
            km_inicial = veiculo_selecionado["km"].replace(".", "").replace(" km", "")
            if campo_odometro.value == "45210":
                campo_odometro.value = km_inicial
        else:
            texto_viatura = "Viatura: nenhuma selecionada"

        nome_policial = (
            "Cb. Jefferson Silva"
            if txt_matricula.value == "342.910-2"
            else "Policial Militar"
        )
        matricula = txt_matricula.value or "Não informada"

        controles_equipamentos.clear()
        linhas_equipamentos = []
        dados_equipamentos = [
            ("Giroflex / Luminosos", ft.Icons.WB_SUNNY_OUTLINED, "Frontal e traseiro funcionando"),
            ("Sirene Acústica", ft.Icons.VOLUME_UP_OUTLINED, "Módulos Yelp, Wail e Buzina"),
            ("Rádio Transceptor", ft.Icons.SPEAKER_OUTLINED, "Canal COPOM operacional"),
            ("Estepe, Macaco e Chave", ft.Icons.TIRE_REPAIR, "Kit de emergência no porta-malas"),
        ]

        for nome, icone, descricao in dados_equipamentos:
            chave = ft.Switch(
                value=status_equipamentos[nome],
                active_color="#31543D",
                on_change=lambda e, n=nome: atualizar_equipamento(n, e.control.value),
            )
            controles_equipamentos[nome] = chave
            linhas_equipamentos.append(
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            spacing=8,
                            expand=True,
                            controls=[
                                ft.Icon(icone, size=15, color="#64748B"),
                                ft.Column(
                                    spacing=1,
                                    controls=[
                                        ft.Text(nome, size=10, color="#334155", weight=ft.FontWeight.BOLD),
                                        ft.Text(descricao, size=9, color="#94A3B8"),
                                    ],
                                ),
                            ],
                        ),
                        chave,
                    ],
                )
            )

        tela_principal.controls = [
            ft.Column(
                width=370,
                spacing=10,
                controls=[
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
                                                ft.Text(nome_policial, size=12, color="#1E293B",
                                                        weight=ft.FontWeight.BOLD),
                                                ft.Text(f"Matrícula: {matricula} • 10º BPM", size=9, color="#94A3B8"),
                                            ],
                                        ),
                                        ft.Container(
                                            padding=6,
                                            bgcolor="#E6F7F0",
                                            border_radius=10,
                                            content=ft.Text("Em Serviço", size=9, color="#059669",
                                                            weight=ft.FontWeight.BOLD),
                                        ),
                                    ],
                                ),
                                ft.Text(texto_viatura, size=10, color="#334155", weight=ft.FontWeight.BOLD),
                            ],
                        ),
                    ),

                    criar_secao_checklist(
                        "1. IDENTIFICAÇÃO & QUILOMETRAGEM",
                        ft.Icons.SPEED,
                        [
                            ft.Text("Odômetro de Partida", size=10, color="#64748B", weight=ft.FontWeight.BOLD),
                            campo_odometro,
                            ft.Text("Nível de Combustível", size=10, color="#64748B", weight=ft.FontWeight.BOLD),
                            criar_opcoes("combustivel", ["1/4", "1/2", "3/4", "Cheio"]),
                        ],
                    ),

                    criar_secao_checklist(
                        "2. CONDIÇÕES MECÂNICAS E PNEUS",
                        ft.Icons.TIRE_REPAIR,
                        [
                            ft.Text("Estado dos Pneus", size=10, color="#64748B", weight=ft.FontWeight.BOLD),
                            criar_opcoes("pneus", ["Excelente", "Regular", "Troca/Crítico"]),
                            ft.Text("Nível do Óleo", size=10, color="#64748B", weight=ft.FontWeight.BOLD),
                            criar_opcoes("oleo", ["Normal", "Baixo", "Crítico"]),
                            ft.Text("Freios e Fluidos", size=10, color="#64748B", weight=ft.FontWeight.BOLD),
                            criar_opcoes("freios", ["OK (Regular)", "Atenção"]),
                        ],
                    ),

                    criar_secao_checklist(
                        "3. EQUIPAMENTOS & SINALIZAÇÃO",
                        ft.Icons.CHECKLIST_RTL,
                        linhas_equipamentos,
                    ),

                    criar_secao_checklist(
                        "4. OBSERVAÇÕES / AVARIAS",
                        ft.Icons.EDIT_NOTE,
                        [
                            campo_observacoes,
                            ft.OutlinedButton(
                                content=ft.Row(
                                    alignment=ft.MainAxisAlignment.CENTER,
                                    controls=[
                                        ft.Icon(ft.Icons.ADD_A_PHOTO_OUTLINED, size=14),
                                        ft.Text("Anexar Foto de Avaria", size=10),
                                    ],
                                ),
                                on_click=anexar_foto,
                            ),
                        ],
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
        ]
        page.update()

    # ---------------- FUNÇÕES DE NAVEGAÇÃO ----------------

    def mostrar_pagina(titulo, descricao, icone):
        tela_principal.controls = [
            ft.Container(
                margin=ft.Margin(0, 20, 0, 0),
                padding=20,
                bgcolor="white",
                border_radius=15,
                width=370,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=12,
                    controls=[
                        ft.Icon(icon=icone, size=40, color="#1A252F"),
                        ft.Text(
                            titulo,
                            size=18,
                            color="#1A252F",
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            descricao,
                            size=12,
                            color="grey700",
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                ),
            )
        ]
        page.update()

    def navegar_paginas(e):
        pagina = e.control.selected_index

        if pagina == 0:
            mostrar_checklist()
        elif pagina == 1:
            mudar_para_dashboard()
        elif pagina == 2:
            mostrar_viaturas()

    # A NavigationBar é criada depois da função navegar_paginas.
    navigation_bar = ft.NavigationBar(
        selected_index=1,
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
    )

    # ---------------- TELA DE VIATURAS ----------------

    def selecionar_viatura(veiculo):
        if not veiculo["disponivel"]:
            return

        estado_viaturas["selecionada"] = veiculo["prefixo"]
        atualizar_lista_viaturas()

    def criar_card_viatura(veiculo):
        selecionada = (
                estado_viaturas["selecionada"] == veiculo["prefixo"]
        )
        status = veiculo["status"]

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
            )
        ]



        conteudo_card.extend(
            [
                ft.Divider(height=12, color="#F1F5F9"),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            spacing=5,
                            controls=[
                                ft.Icon(ft.Icons.SPEED, size=12, color="grey600"),
                                ft.Text(
                                    veiculo["km"],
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
                                        if not veiculo["disponivel"]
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
        )

        return ft.Container(
            padding=12,
            bgcolor="#F8FAFC" if not veiculo["disponivel"] else "white",
            border_radius=14,
            border=ft.Border.all(
                1,
                "#059669" if selecionada else "#E2E8F0",
            ),
            opacity=0.65 if not veiculo["disponivel"] else 1,
            content=ft.Column(spacing=0, controls=conteudo_card),
            on_click=(
                lambda e, v=veiculo: selecionar_viatura(v)
                if v["disponivel"]
                else None
            ),
        )

    def atualizar_lista_viaturas():
        filtro = estado_viaturas["filtro"]
        busca = estado_viaturas["busca"].lower()

        filtrados = []

        for veiculo in veiculos:
            print(veiculo)
            corresponde_filtro = (
                    filtro == "Todos" or veiculo['viatura']["status"] == filtro
            )
            corresponde_busca = (
                    busca in veiculo['viatura']["prefixo"].lower()
                    or busca in veiculo['viatura']["placa"].lower()
                    or busca in veiculo['carro_modelo']["modelo"].lower()
            )

            if corresponde_filtro and corresponde_busca:
                filtrados.append(veiculo)

        lista_veiculos.controls = [
            criar_card_viatura(v) for v in filtrados
        ]

        if not filtrados:
            lista_veiculos.controls = [
                ft.Container(
                    padding=20,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "Nenhuma viatura encontrada.",
                        color="grey600",
                        size=12,
                    ),
                )
            ]

        filtros_container.controls = []

        nomes_filtros = [
            "Todos",
            "Operacional",
            "Atenção",
            "Oficina",
        ]

        for nome in nomes_filtros:
            quantidade = (
                len(veiculos)
                if nome == "Todos"
                else sum(1 for v in veiculos if v["status"] == nome)
            )
            ativo = filtro == nome

            filtros_container.controls.append(
                ft.Container(
                    padding=ft.Padding(10, 7, 10, 7),
                    bgcolor="#1E293B" if ativo else "white",
                    border_radius=20,
                    border=ft.Border.all(
                        1,
                        "#1E293B" if ativo else "#E2E8F0",
                    ),
                    content=ft.Text(
                        f"{nome} ({quantidade})",
                        size=10,
                        color="white" if ativo else "#475569",
                        weight=(
                            ft.FontWeight.BOLD
                            if ativo
                            else ft.FontWeight.NORMAL
                        ),
                    ),
                    on_click=lambda e, n=nome: alterar_filtro_viaturas(n),
                )
            )

        prefixo = estado_viaturas["selecionada"]
        botao_viatura.disabled = prefixo is None
        botao_viatura.content = (
            f"Confirmar {prefixo}"
            if prefixo
            else "Selecione uma Viatura"
        )
        page.update()

    def alterar_filtro_viaturas(nome):
        estado_viaturas["filtro"] = nome
        atualizar_lista_viaturas()

    def pesquisar_viaturas(e):
        estado_viaturas["busca"] = e.control.value or ""
        atualizar_lista_viaturas()

    def confirmar_viatura(e):
        prefixo = estado_viaturas["selecionada"]

        if prefixo:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"Viatura {prefixo} selecionada!")
            )
            page.snack_bar.open = True
            navigation_bar.selected_index = 0
            mostrar_checklist()

    campo_busca = ft.TextField(
        hint_text="Buscar por prefixo, modelo ou placa...",
        prefix_icon=ft.Icons.SEARCH,
        suffix_icon=ft.Icons.TUNE,
        height=44,
        text_size=11,
        bgcolor="white",
        border_radius=12,
        border_color="#E2E8F0",
        on_change=pesquisar_viaturas,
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

    def mostrar_viaturas():
        page.appbar = None

        estado_viaturas["selecionada"] = None
        estado_viaturas["filtro"] = "Todos"
        estado_viaturas["busca"] = ""
        campo_busca.value = ""

        tela_principal.controls = [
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
                        ft.Row(
                            spacing=4,
                            controls=[
                                ft.Text("●", color="#10B981", size=9),
                                ft.Text(
                                    "Conectado",
                                    size=9,
                                    color="white",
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
            filtros_container,
            lista_veiculos,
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

        atualizar_lista_viaturas()

    # ---------------- DASHBOARD ORIGINAL ----------------

    def mudar_para_dashboard():
        page.appbar = ft.AppBar(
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
                    # on_click=lambda _: mudar_para_login(),
                )
            ],
        )

        page.navigation_bar = navigation_bar
        navigation_bar.selected_index = 1

        tela_principal.controls = [
            ft.Container(
                margin=ft.Margin(0, 20, 0, 0),
                padding=16,
                bgcolor="white",
                border_radius=15,
                width=370,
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
                                                "JS"
                                                if txt_matricula.value == "342.910-2"
                                                else "PM",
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
                                                            "Cb. Jefferson Silva"
                                                            if txt_matricula.value == "342.910-2"
                                                            else "Policial Militar",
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
                                                    f"Matrícula: {txt_matricula.value if txt_matricula.value else 'Não informada'}",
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
                width=368,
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
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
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

        page.update()

    # ---------------- VOLTAR PARA LOGIN ----------------

    # def mudar_para_login():
    #     page.appbar = None
    #     page.navigation_bar = None
    #     navigation_bar.selected_index = 1
    #     estado_viaturas["selecionada"] = None
    #     txt_matricula.value = ""
    #     txt_senha.value = ""
    #     txt_erro.value = ""
    #
    #     tela_principal.controls = [
    #         header_title,
    #         ft.Divider(height=16, color="transparent"),
    #         card_content,
    #     ]
    #     page.update()



    # ---------------- COMPONENTES DO LOGIN ----------------

    tela_principal.controls = [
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
    ]

    page.add(tela_principal)

if __name__ == "__main__":
    ft.run(main)