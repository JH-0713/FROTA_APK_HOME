import asyncio
import flet as ft
from flet import ListView, Colors, Text, View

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

    def navegar(route):
        asyncio.create_task(
            page.push_route(route)
        )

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
                txt_erro.value = user_log[0]['msg']

            else:
                txt_matricula.value = ""
                txt_senha.value = ""
                txt_erro.value = user_log[0]['msg']

    def route_change(e=None):
        if page.route == "/":
            page.views.append(
                ft.View(
                    route="/",
                    padding=0,
                    controls=[
                        ft.Column(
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
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        )
                    ]
                )
            )

        elif page.route == "/tela_pesquisa":
            page.views.append(
                View(
                    route="/tela_pesquisa",
                    padding=0,
                    controls=[]
                )
            )


    async def view_pop(e):
        if e.view is not None:
            page.views.remove(e.view)
            top_view = page.views[-1]
            await page.push_route(top_view.route)

    list_view = ListView(width=373, height=450)

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    page.update()
    route_change()


ft.run(main)