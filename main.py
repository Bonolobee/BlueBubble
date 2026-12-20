from datetime import datetime
import random
import flet as ft


def main(page: ft.Page):
    page.title = "BlueBubble — iMessage Style for Android"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F2F2F7"
    page.padding = 0

    # Each message tuple is: (role, text, time_str, status)
    # status is used for "me" messages: "Delivered" or "Read"
    contacts = {
        "Thabo": [
            ("them", "Hey! Are you bringing the laptop to class today?", "09:12", ""),
            ("me", "Yep, already packed in my bag!", "09:13", "Read"),
        ],
        "Lerato": [
            ("them", "Did you finish the Unit 6 forum post?", "Yesterday", ""),
        ],
        "Sipho": [
            ("them", "Send me a message when you're ready to test the app.", "Mon", ""),
        ],
    }

    current_contact = "Thabo"
    sender_mode = "me"  # "me" = blue bubble, "them" = grey bubble

    chat_list = ft.ListView(
        expand=True,
        spacing=10,
        padding=ft.Padding.all(16),
        auto_scroll=True,
    )

    def build_bubble(role: str, text: str, time_str: str, status: str) -> ft.Control:
        is_me = role == "me"
        bubble_color = "#007AFF" if is_me else "#E5E5EA"
        text_color = ft.Colors.WHITE if is_me else ft.Colors.BLACK
        meta_color = "#E0EFFF" if is_me else "#6E6E73"
        meta_line = f"{time_str} • {status}" if (is_me and status) else time_str

        bubble = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(text, color=text_color, size=15),
                    ft.Text(meta_line, color=meta_color, size=11),
                ],
                spacing=2,
                tight=True,
            ),
            bgcolor=bubble_color,
            padding=ft.Padding.symmetric(horizontal=14, vertical=10),
            border_radius=ft.BorderRadius.only(
                top_left=18,
                top_right=18,
                bottom_left=4 if is_me else 18,
                bottom_right=18 if is_me else 4,
            ),
            width=320,
        )

        return ft.Row(
            controls=[bubble],
            alignment=ft.MainAxisAlignment.END if is_me else ft.MainAxisAlignment.START,
        )

    def render_messages():
        chat_list.controls.clear()
        for role, text, time_str, status in contacts[current_contact]:
            chat_list.controls.append(build_bubble(role, text, time_str, status))
        page.update()

    def append_chat_message(text: str):
        now_str = datetime.now().strftime("%H:%M")
        msg_status = "Delivered" if sender_mode == "me" else ""
        contacts[current_contact].append((sender_mode, text, now_str, msg_status))
        render_messages()

    def mark_sent_as_read():
        updated = []
        for role, text, time_str, status in contacts[current_contact]:
            if role == "me":
                updated.append((role, text, time_str, "Read"))
            else:
                updated.append((role, text, time_str, status))
        contacts[current_contact] = updated

    contact_title = ft.Text(current_contact, size=18, weight=ft.FontWeight.BOLD)
    status_text = ft.Text("iMessage-style • Active", size=12, color="#007AFF")

    def refresh_contact_dropdown():
        contact_dropdown.options = [ft.dropdown.Option(name) for name in contacts]
        contact_dropdown.value = current_contact

    def on_contact_change(e):
        nonlocal current_contact
        if e.control.value:
            current_contact = e.control.value
            contact_title.value = current_contact
            render_messages()

    contact_dropdown = ft.Dropdown(
        value=current_contact,
        width=140,
        options=[ft.dropdown.Option(name) for name in contacts],
        on_select=on_contact_change,
    )

    mode_label = ft.Text("Me (Blue)", size=13, color="#007AFF")
    mode_button = ft.TextButton(
        content=mode_label,
        on_click=lambda e: toggle_sender(),
    )

    def toggle_sender():
        nonlocal sender_mode
        sender_mode = "them" if sender_mode == "me" else "me"
        if sender_mode == "me":
            mode_label.value = "Me (Blue)"
            mode_label.color = "#007AFF"
        else:
            mode_label.value = "Reply (Grey)"
            mode_label.color = "#6E6E73"
            mark_sent_as_read()
        render_messages()

    def on_mark_read_click(e):
        mark_sent_as_read()
        render_messages()

    def clear_chat(e):
        contacts[current_contact].clear()
        render_messages()

    # --- Add New Contact Dialog ---
    new_contact_error = ft.Text("", size=12, color=ft.Colors.RED_700)
    new_contact_field = ft.TextField(
        label="Contact name",
        hint_text="e.g., Kabelo",
        autofocus=True,
    )

    def close_add_contact(e=None):
        new_contact_error.value = ""
        new_contact_field.value = ""
        add_contact_dialog.open = False
        page.update()

    def save_new_contact(e=None):
        nonlocal current_contact
        name = (new_contact_field.value or "").strip()
        if not name:
            new_contact_error.value = "Please enter a contact name."
            page.update()
            return
        if name in contacts:
            new_contact_error.value = f"'{name}' already exists."
            page.update()
            return

        contacts[name] = [
            ("them", f"Hey! This is {name}.", datetime.now().strftime("%H:%M"), "")
        ]
        current_contact = name
        contact_title.value = current_contact
        refresh_contact_dropdown()
        new_contact_error.value = ""
        new_contact_field.value = ""
        add_contact_dialog.open = False
        render_messages()

    new_contact_field.on_submit = save_new_contact

    add_contact_dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("New Contact"),
        content=ft.Column(
            controls=[new_contact_field, new_contact_error],
            tight=True,
            spacing=8,
            width=280,
        ),
        actions=[
            ft.TextButton(content=ft.Text("Cancel"), on_click=close_add_contact),
            ft.TextButton(content=ft.Text("Add"), on_click=save_new_contact),
        ],
    )
    page.overlay.append(add_contact_dialog)

    def open_add_contact(e):
        new_contact_error.value = ""
        new_contact_field.value = ""
        add_contact_dialog.open = True
        page.update()
        new_contact_field.focus()

    # --- iMessage-style Mini-Games (Tic-Tac-Toe & Rock Paper Scissors) ---
    ttt_board = [""] * 9
    ttt_turn = "X"
    ttt_status_text = ft.Text("Turn: X", size=14, weight=ft.FontWeight.BOLD)
    ttt_result_summary = ""
    ttt_cells: list[ft.Button] = []

    def check_ttt_winner(board: list[str]) -> str | None:
        lines = [
            (0, 1, 2),
            (3, 4, 5),
            (6, 7, 8),
            (0, 3, 6),
            (1, 4, 7),
            (2, 5, 8),
            (0, 4, 8),
            (2, 4, 6),
        ]
        for a, b, c in lines:
            if board[a] and board[a] == board[b] == board[c]:
                return board[a]
        if "" not in board:
            return "Draw"
        return None

    def sync_ttt_ui():
        for idx, btn in enumerate(ttt_cells):
            val = ttt_board[idx]
            btn.content = ft.Text(
                val,
                size=22,
                weight=ft.FontWeight.BOLD,
                color="#007AFF" if val == "X" else "#FF3B30",
            )
        page.update()

    def reset_ttt(e=None):
        nonlocal ttt_board, ttt_turn, ttt_result_summary
        ttt_board = [""] * 9
        ttt_turn = "X"
        ttt_result_summary = ""
        ttt_status_text.value = "Turn: X"
        sync_ttt_ui()

    def on_ttt_cell_click(idx: int):
        nonlocal ttt_turn, ttt_result_summary
        if ttt_board[idx] or ttt_result_summary:
            return
        ttt_board[idx] = ttt_turn
        winner = check_ttt_winner(ttt_board)
        if winner == "Draw":
            ttt_result_summary = "Game Pigeon: Tic-Tac-Toe ended in a Draw!"
            ttt_status_text.value = "Result: Draw!"
        elif winner:
            ttt_result_summary = f"Game Pigeon: Player {winner} won Tic-Tac-Toe!"
            ttt_status_text.value = f"Winner: {winner}!"
        else:
            ttt_turn = "O" if ttt_turn == "X" else "X"
            ttt_status_text.value = f"Turn: {ttt_turn}"
        sync_ttt_ui()

    for i in range(9):
        ttt_cells.append(
            ft.Button(
                content=ft.Text("", size=22),
                width=68,
                height=68,
                on_click=lambda e, pos=i: on_ttt_cell_click(pos),
            )
        )

    ttt_grid = ft.Column(
        controls=[
            ft.Row(controls=ttt_cells[0:3], spacing=6, alignment=ft.MainAxisAlignment.CENTER),
            ft.Row(controls=ttt_cells[3:6], spacing=6, alignment=ft.MainAxisAlignment.CENTER),
            ft.Row(controls=ttt_cells[6:9], spacing=6, alignment=ft.MainAxisAlignment.CENTER),
        ],
        spacing=6,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    rps_status = ft.Text("Pick Rock, Paper, or Scissors!", size=14, weight=ft.FontWeight.BOLD)
    rps_last_summary = ""

    def play_rps(choice: str):
        nonlocal rps_last_summary
        bot_choice = random.choice(["Rock", "Paper", "Scissors"])
        beats = {"Rock": "Scissors", "Paper": "Rock", "Scissors": "Paper"}

        if choice == bot_choice:
            outcome = "Tie!"
        elif beats[choice] == bot_choice:
            outcome = "You win!"
        else:
            outcome = "Bot wins!"

        rps_last_summary = f"Game Pigeon RPS: You chose {choice}, Bot chose {bot_choice} — {outcome}"
        rps_status.value = f"You: {choice} vs Bot: {bot_choice} ({outcome})"
        page.update()

    games_tabs = ft.Tabs(
        length=2,
        selected_index=0,
        height=310,
        content=ft.Column(
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="Tic-Tac-Toe"),
                        ft.Tab(label="Rock Paper Scissors"),
                    ]
                ),
                ft.TabBarView(
                    expand=True,
                    controls=[
                        ft.Column(
                            controls=[
                                ttt_status_text,
                                ttt_grid,
                                ft.TextButton(
                                    content=ft.Text("Restart Board"),
                                    on_click=reset_ttt,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=8,
                        ),
                        ft.Column(
                            controls=[
                                rps_status,
                                ft.Row(
                                    controls=[
                                        ft.Button(
                                            content=ft.Text("🪨 Rock"),
                                            on_click=lambda e: play_rps("Rock"),
                                        ),
                                        ft.Button(
                                            content=ft.Text("📄 Paper"),
                                            on_click=lambda e: play_rps("Paper"),
                                        ),
                                        ft.Button(
                                            content=ft.Text("✂️ Scissors"),
                                            on_click=lambda e: play_rps("Scissors"),
                                        ),
                                    ],
                                    spacing=6,
                                    alignment=ft.MainAxisAlignment.CENTER,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=14,
                        ),
                    ],
                ),
            ],
            expand=True,
        ),
    )

    def close_games_dialog(e=None):
        games_dialog.open = False
        page.update()

    def send_game_to_chat(e=None):
        tab_idx = games_tabs.selected_index or 0
        if tab_idx == 0:
            summary = ttt_result_summary or f"Game Pigeon: Tic-Tac-Toe in progress ({ttt_status_text.value})"
        else:
            summary = rps_last_summary or "Game Pigeon: Starting a round of Rock, Paper, Scissors!"

        games_dialog.open = False
        append_chat_message(summary)

    games_dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("iMessage Games"),
        content=ft.Container(content=games_tabs, width=320),
        actions=[
            ft.TextButton(content=ft.Text("Close"), on_click=close_games_dialog),
            ft.TextButton(
                content=ft.Text("Send to Chat", color="#007AFF"),
                on_click=send_game_to_chat,
            ),
        ],
    )
    page.overlay.append(games_dialog)

    def open_games_dialog(e):
        games_dialog.open = True
        page.update()

    # --- Message Input & Quick Emoji Bar ---
    message_input = ft.TextField(
        hint_text="iMessage...",
        expand=True,
        border=ft.InputBorder.OUTLINE,
        border_radius=ft.BorderRadius.all(20),
        filled=True,
        bgcolor=ft.Colors.WHITE,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=12),
    )

    def insert_emoji(emoji: str):
        current_text = message_input.value or ""
        message_input.value = f"{current_text}{emoji}"
        page.update()
        message_input.focus()

    emojis = ["👍", "😂", "❤️", "🔥", "🙏", "😊"]
    emoji_bar = ft.Container(
        content=ft.Row(
            controls=[
                ft.IconButton(
                    icon=ft.Icons.SPORTS_ESPORTS,
                    icon_color="#007AFF",
                    tooltip="Play iMessage Games",
                    on_click=open_games_dialog,
                ),
                *[
                    ft.TextButton(
                        content=ft.Text(em, size=18),
                        on_click=lambda e, symbol=em: insert_emoji(symbol),
                    )
                    for em in emojis
                ],
            ],
            spacing=4,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor="#F2F2F7",
        padding=ft.Padding.symmetric(horizontal=10, vertical=2),
    )

    def send_message(e=None):
        text = (message_input.value or "").strip()
        if not text:
            return
        message_input.value = ""
        append_chat_message(text)
        message_input.focus()

    message_input.on_submit = send_message

    send_button = ft.IconButton(
        icon=ft.Icons.ARROW_UPWARD,
        bgcolor="#007AFF",
        icon_color=ft.Colors.WHITE,
        on_click=send_message,
    )

    appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.CHAT_BUBBLE, color="#007AFF"),
        title=ft.Column(
            controls=[contact_title, status_text],
            spacing=0,
            tight=True,
        ),
        bgcolor=ft.Colors.WHITE,
        actions=[
            contact_dropdown,
            ft.IconButton(
                icon=ft.Icons.PERSON_ADD_ALT_1,
                tooltip="Add contact",
                on_click=open_add_contact,
            ),
            mode_button,
            ft.IconButton(
                icon=ft.Icons.DONE_ALL,
                tooltip="Mark sent messages as Read",
                on_click=on_mark_read_click,
            ),
            ft.IconButton(
                icon=ft.Icons.DELETE_OUTLINE,
                tooltip="Clear chat",
                on_click=clear_chat,
            ),
        ],
    )

    input_bar = ft.Container(
        content=ft.Column(
            controls=[
                emoji_bar,
                ft.Row(
                    controls=[message_input, send_button],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=4,
            tight=True,
        ),
        bgcolor=ft.Colors.WHITE,
        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
    )

    page.appbar = appbar
    page.add(
        ft.Column(
            controls=[chat_list, input_bar],
            expand=True,
            spacing=0,
        )
    )

    render_messages()


ft.run(main)