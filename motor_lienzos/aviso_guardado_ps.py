"""Confirma únicamente avisos reconocibles de pérdida de datos durante Guardar PSD."""
import unicodedata
from pathlib import Path

import psutil
import win32con
import win32gui
import win32process


def normalize(label):
    return "".join(
        char for char in unicodedata.normalize("NFKD", label.casefold().replace("&", ""))
        if not unicodedata.combining(char)
    ).replace("’", "'")


def is_loss_warning(label):
    text = normalize(label)
    if any(word in text for word in ("sin guardar", "descartar", "unsaved", "discard", "reemplazar", "overwrite")):
        return False
    saving = any(word in text for word in ("guardar", "guardado", "save", "saving"))
    loss = any(word in text for word in (
        "perdera", "perder informacion", "perder datos", "perdida de datos",
        "data may be lost", "data will be lost", "information will be lost",
        "lose information", "losing information",
    ))
    return saving and loss


def dont_show(label):
    text = normalize(label)
    return any(word in text for word in (
        "no volver a mostrar", "no mostrar", "do not show", "don't show", "dont show",
    ))


def send(hwnd, message):
    return win32gui.SendMessageTimeout(hwnd, message, 0, 0, win32con.SMTO_ABORTIFHUNG, 250)


class SaveWarning:
    def __init__(self, executable):
        self.path = executable.resolve()
        self.confirmed = set()

    def belongs_to_photoshop(self, hwnd):
        try:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            return Path(psutil.Process(pid).exe()).resolve() == self.path
        except (OSError, psutil.Error, win32gui.error):
            return False

    def handle(self, hwnd):
        labels, buttons, checkboxes = [], [], []

        def child(h, unused):
            if not win32gui.IsWindowVisible(h):
                return True
            kind = win32gui.GetClassName(h).casefold()
            label = win32gui.GetWindowText(h)
            if kind == "static":
                labels.append(label)
            if kind == "button" and win32gui.IsWindowEnabled(h):
                style = win32gui.GetWindowLong(h, win32con.GWL_STYLE) & 0xF
                target = checkboxes if style in (2, 3, 5, 6) else buttons
                target.append((h, label))
            return True

        win32gui.EnumChildWindows(hwnd, child, 0)
        text = " ".join([win32gui.GetWindowText(hwnd), *labels])
        if not is_loss_warning(text):
            return
        ok = next((h for h, label in buttons if normalize(label).strip() in {"ok", "aceptar"}), None)
        if ok is None:
            return
        for check, label in checkboxes:
            if dont_show(label) and send(check, win32con.BM_GETCHECK)[1] != win32con.BST_CHECKED:
                send(check, win32con.BM_CLICK)
                if send(check, win32con.BM_GETCHECK)[1] != win32con.BST_CHECKED:
                    return
        send(ok, win32con.BM_CLICK)
        self.confirmed.add(hwnd)
        print("Photoshop: aviso de pérdida de datos confirmado.", flush=True)

    def poll(self):
        self.confirmed = {h for h in self.confirmed if win32gui.IsWindow(h)}

        def window(hwnd, unused):
            if hwnd in self.confirmed or not win32gui.IsWindowVisible(hwnd):
                return True
            if win32gui.GetClassName(hwnd) not in ("#32770", "OWL.Window", "DroverLord - Window Class", "PSFloatC"):
                return True
            if not win32gui.GetWindow(hwnd, win32con.GW_OWNER) or not self.belongs_to_photoshop(hwnd):
                return True
            try:
                self.handle(hwnd)
            except (OSError, win32gui.error):
                pass
            return True

        win32gui.EnumWindows(window, 0)
