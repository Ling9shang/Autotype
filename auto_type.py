import sys
import threading
import keyboard  # pip install keyboard

text = ""
index = 0
emitting = False
stop_event = threading.Event()

MODIFIER_KEYS = {
    'shift', 'left shift', 'right shift',
    'ctrl', 'left ctrl', 'right ctrl',
    'alt', 'left alt', 'right alt',
    'windows', 'left windows', 'right windows',
    'caps lock', 'num lock', 'scroll lock',
}


def type_char(ch: str) -> None:
    if ch == '\n':
        keyboard.send('enter')
    elif ch == '\t':
        keyboard.send('tab')
    else:
        keyboard.write(ch)


def prompt_for_text() -> str:
    print("[AutoType] 请输入/粘贴要自动输入的内容，多行支持；单独一行输入 END 结束输入：", flush=True)
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def emit_next_char() -> None:
    global index, emitting
    if index >= len(text):
        if not stop_event.is_set():
            print("\n[AutoType] 内容已全部输出，按 Esc 退出。", flush=True)
            stop_event.set()
        return

    ch = text[index]
    emitting = True
    try:
        type_char(ch)
    finally:
        emitting = False

    index += 1
    if index >= len(text):
        print("\n[AutoType] 内容已全部输出。", flush=True)
        stop_event.set()


def on_key_event(event: keyboard.KeyboardEvent) -> None:
    if stop_event.is_set():
        return
    if event.event_type != 'down':
        return
    if event.name and event.name.lower() == 'esc':
        on_escape()
        return
    if emitting:
        return
    if event.name in MODIFIER_KEYS:
        return
    emit_next_char()


def on_escape() -> None:
    if stop_event.is_set():
        return
    print("\n[AutoType] 检测到 Esc，正在退出...", flush=True)
    stop_event.set()


def main() -> None:
    global text, index

    stop_event.clear()
    index = 0

    print("[AutoType] 启动")
    text = prompt_for_text().strip("\r\n")
    if not text:
        print("[AutoType] 未提供内容，程序结束。", flush=True)
        sys.exit(0)

    input("[AutoType] 将光标移动到目标输入框，准备好后按 Enter。此后每按一次键盘会输出下一个字符。")

    keyboard.hook(on_key_event, suppress=True)

    stop_event.wait()
    keyboard.unhook(on_key_event)
    keyboard.unhook_all_hotkeys()
    print("[AutoType] 已退出。", flush=True)
    sys.exit(0)


if __name__ == "__main__":
    main()