import flet as ft
import pymysql.cursors
import bcrypt
from functools import partial

# =========================================================================
# CONFIGURAÇÕES DE CONEXÃO COM O BANCO DE DADOS
# =========================================================================
DB_CONFIG = {
    'host': '193.203.175.193',
    'user': 'u800760756_padaria',
    'password': '?KYU[=SWA4Yz',
    'database': 'u800760756_agilizepadaria',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor,
    'connect_timeout': 10
}

def db_query(query, params=None, fetch=None):
    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            if query.strip().upper().startswith(('SELECT', 'SHOW')):
                result = cursor.fetchone() if fetch == 'one' else cursor.fetchall()
            else:
                conn.commit()
                result = cursor.lastrowid
        return result
    except pymysql.Error as e:
        print(f"Erro de Banco de Dados: {e}")
        return {'error': str(e)}
    finally:
        if 'conn' in locals() and conn.open:
            conn.close()

# =========================================================================
# TELA PRINCIPAL DA APLICAÇÃO
# =========================================================================
def main(page: ft.Page):
    page.title = "Comanda Digital"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_maximizable = True
    page.window_maximized = True

    # --- FUNÇÕES DE LÓGICA (BACKEND) ---

    def criar_nova_comanda(e):
        nome_cliente = txt_nome_cliente.value.strip()
        if not nome_cliente:
            page.snack_bar = ft.SnackBar(ft.Text("O nome do cliente é obrigatório!"), bgcolor=ft.colors.RED_500)
            page.snack_bar.open = True
            page.update()
            return
        
        # TODO: Adicionar a lógica completa de criar cliente/comanda aqui
        print(f"Lógica para criar comanda para: {nome_cliente}")
        page.snack_bar = ft.SnackBar(ft.Text(f"Comanda para {nome_cliente} criada (simulação)!"), bgcolor=ft.colors.GREEN_500)
        page.snack_bar.open = True
        txt_nome_cliente.value = "" 
        
        atualizar_lista_comandas()
        page.update()


    def adicionar_produto(e, comanda_id):
        # TODO: Pegar valores do dropdown de produto e campo de quantidade
        print(f"Adicionando produto na comanda ID: {comanda_id}")
        page.snack_bar = ft.SnackBar(ft.Text("Produto adicionado (simulação)!"))
        page.snack_bar.open = True
        
        atualizar_detalhes_comanda(comanda_id)
        page.update()


    # --- FUNÇÕES DE ATUALIZAÇÃO DA INTERFACE (VIEWS) ---

    def atualizar_detalhes_comanda(comanda_id):
        view_detalhes_comanda.controls.clear()
        comanda_ativa = db_query("SELECT c.*, cl.nome as nome_cliente FROM comandas c JOIN clientes cl ON c.id_cliente = cl.id WHERE c.id = %s", (comanda_id,), fetch='one')
        
        if comanda_ativa:
            itens_comanda = db_query("SELECT ci.*, p.nome as nome_produto, p.unidade_medida FROM comanda_itens ci JOIN produtos p ON ci.id_produto = p.id WHERE ci.id_comanda = %s", (comanda_id,))
            todos_produtos = db_query("SELECT id, nome, preco, unidade_medida FROM produtos ORDER BY nome")
            opcoes_produtos = [ft.dropdown.Option(prod['id'], f"{prod['nome']} - R${prod['preco']}/{prod['unidade_medida']}") for prod in todos_produtos]
            tabela_itens = ft.DataTable(
                columns=[
                    ft.DataColumn(ft.Text("Produto")),
                    ft.DataColumn(ft.Text("Qtd/Peso")),
                    ft.DataColumn(ft.Text("Subtotal"), numeric=True),
                ],
                rows=[
                    ft.DataRow(cells=[
                        ft.DataCell(ft.Text(item['nome_produto'])),
                        ft.DataCell(ft.Text(f"{item['quantidade']:.3f} {item['unidade_medida']}" if item['unidade_medida'] == 'KG' else f"{int(item['quantidade'])} {item['unidade_medida']}")),
                        ft.DataCell(ft.Text(f"R$ {item['subtotal']:.2f}")),
                    ]) for item in itens_comanda
                ] if itens_comanda else []
            )
            view_detalhes_comanda.controls.extend([
                ft.Text(f"Comanda #{comanda_ativa['id']}", size=24, weight=ft.FontWeight.BOLD),
                ft.Text(f"Cliente: {comanda_ativa['nome_cliente']}", size=18),
                ft.Divider(),
                ft.Text("Adicionar Produto", weight=ft.FontWeight.BOLD),
                ft.Dropdown(label="Selecione o produto", options=opcoes_produtos),
                ft.TextField(label="Quantidade/Peso", keyboard_type=ft.KeyboardType.NUMBER),
                ft.ElevatedButton("Adicionar", on_click=partial(adicionar_produto, comanda_id=comanda_id)),
                ft.Divider(),
                ft.Text("Itens Consumidos", weight=ft.FontWeight.BOLD),
                ft.Column([tabela_itens], scroll=ft.ScrollMode.ADAPTIVE, expand=True),
                ft.Text(f"Total: R$ {comanda_ativa['valor_total']:.2f}", size=22, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.RIGHT)
            ])
        else:
            view_detalhes_comanda.controls.append(ft.Text("Comanda não encontrada."))
        page.update()


    def selecionar_comanda(e, comanda_id):
        for ctrl in lista_comandas_abertas.controls:
            ctrl.bgcolor = ft.colors.WHITE if ctrl.data != comanda_id else ft.colors.BLUE_GREY_50
        atualizar_detalhes_comanda(comanda_id)


    def atualizar_lista_comandas():
        lista_comandas_abertas.controls.clear()
        comandas = db_query("SELECT c.id, cl.nome as nome_cliente FROM comandas c JOIN clientes cl ON c.id_cliente = cl.id WHERE c.status = 'aberta' ORDER BY c.data_abertura DESC")
        
        if comandas:
            for comanda in comandas:
                lista_comandas_abertas.controls.append(
                    ft.Container(
                        data=comanda['id'],
                        content=ft.Column([
                            ft.Text(f"Comanda #{comanda['id']}", weight=ft.FontWeight.BOLD),
                            ft.Text(f"Cliente: {comanda['nome_cliente']}")
                        ]),
                        padding=10,
                        border=ft.border.all(1, ft.colors.OUTLINE),
                        border_radius=5,
                        on_click=lambda e, comanda_id=comanda['id']: selecionar_comanda(e, comanda_id=comanda_id),
                        ink=True,
                    )
                )
        else:
            lista_comandas_abertas.controls.append(ft.Text("Nenhuma comanda aberta."))
        page.update()


    # --- DEFINIÇÃO DOS ELEMENTOS DA INTERFACE (LAYOUT) ---
    txt_nome_cliente = ft.TextField(label="Nome do Cliente")
    form_nova_comanda = ft.Container(
        content=ft.Column([
            ft.Text("Criar Nova Comanda", size=20, weight=ft.FontWeight.BOLD),
            txt_nome_cliente,
            ft.TextField(label="Telefone (Opcional)"),
            ft.ElevatedButton("Iniciar Comanda", on_click=criar_nova_comanda, icon=ft.icons.ADD)
        ]),
        padding=20,
        border=ft.border.all(1, ft.colors.OUTLINE),
        border_radius=10,
    )
    
    lista_comandas_abertas = ft.Column(scroll=ft.ScrollMode.ADAPTIVE, spacing=10)
    coluna_esquerda = ft.Column([
        form_nova_comanda,
        ft.Divider(height=20),
        ft.Text("Comandas Abertas", size=20, weight=ft.FontWeight.BOLD),
        lista_comandas_abertas
    ], expand=1)

    view_detalhes_comanda = ft.Column(expand=2)
    coluna_direita = ft.Container(
        content=view_detalhes_comanda,
        padding=20,
        border=ft.border.all(1, ft.colors.OUTLINE),
        border_radius=10,
    )

    # --- TELA DE LOGIN ---
    def login_click(e):
        username = user_input.value.strip()
        password_str = pass_input.value
        user_data = db_query("SELECT id, nome_completo, senha, setor FROM usuarios WHERE nome_usuario = %s", (username,), fetch='one')
        if user_data and bcrypt.checkpw(password_str.encode('utf-8'), user_data['senha'].encode('utf-8')):
            page.session.set("user_info", user_data)
            page.go("/comanda")
        else:
            status_text.value = "Usuário ou senha inválidos."
            page.update()

    user_input = ft.TextField(label="Usuário", autofocus=True)
    pass_input = ft.TextField(label="Senha", password=True, on_submit=login_click)
    status_text = ft.Text(color="red")
    
    view_login = ft.View(
        route="/",
        controls=[ft.Column([
            ft.Text("Comanda Digital", size=32, weight=ft.FontWeight.BOLD),
            user_input, pass_input, status_text,
            ft.ElevatedButton("Entrar", on_click=login_click)
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20, width=350)
        ],
        vertical_alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    # --- TELA PRINCIPAL (COMANDAS) ---
    view_comanda = ft.View(
        route="/comanda",
        controls=[
            ft.AppBar(title=ft.Text("Comanda Digital"), bgcolor=ft.colors.SURFACE_VARIANT),
            ft.Row([coluna_esquerda, coluna_direita], expand=True, vertical_alignment=ft.CrossAxisAlignment.START)
        ]
    )
    
    # --- GERENCIADOR DE ROTAS ---
    def route_change(route):
        page.views.clear()
        page.views.append(view_login)
        if page.route == "/comanda":
            atualizar_lista_comandas()
            coluna_direita.content = ft.Column([
                ft.Icon(name="info_outline", size=40, color=ft.colors.GREY),
                ft.Text("Selecione uma comanda na lista à esquerda para ver os detalhes.", size=16)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, expand=True)
            page.views.append(view_comanda)
        page.update()

    page.on_route_change = route_change
    page.go(page.route)

# --- INICIALIZAÇÃO DO APP ---
ft.app(target=main)