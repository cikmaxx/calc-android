# Калькулятор с окном и кнопками (библиотека Kivy).
# Кнопки с цифрами могут иметь фоном фотографии из папки photos рядом с main.py.
# Работает и на ПК, и на телефоне (в том числе в виде отдельного .apk).

import sys
import os

if sys.platform.startswith("win"):
    # Только для Windows: чтобы графика работала даже со старым драйвером OpenGL
    os.environ.setdefault("KIVY_GL_BACKEND", "angle_sdl2")

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, Rectangle
from kivy.core.window import Window
from kivy.core.image import Image as CoreImage
from kivy.utils import platform


def find_photo_for_digit(digit):
    """Ищет фото photos/<цифра>.jpg (или .png) рядом с этим файлом. Если нет — вернёт None."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    # На Android приложение лежит в папке ANDROID_APP_PATH — проверим и её на всякий случай
    folders = [os.path.join(base_dir, "photos")]
    android_path = os.environ.get("ANDROID_APP_PATH")
    if android_path:
        folders.append(os.path.join(android_path, "photos"))
    for folder in folders:
        for ext in (".jpg", ".jpeg", ".png", ".webp"):
            p = os.path.join(folder, digit + ext)
            if os.path.isfile(p):
                return p
    return None


def _strip_border_image(group):
    """Убирает стандартную рамку-фон кнопки из canvas (где бы она ни лежала), оставляя текст."""
    for child in list(group.children):
        if type(child).__name__ == "BorderImage":
            group.remove(child)
        elif hasattr(child, "children"):
            _strip_border_image(child)


def _cover_uv(texture, btn_w, btn_h, focus_y=0.40):
    """
    Считает, какую часть картинки показать, чтобы она заполнила кнопку целиком
    без растягивания (как background-size: cover). focus_y — где искать центр сюжета
    по вертикали (0.40 = чуть выше середины, чтобы не срезать головы/лица на портретах).
    """
    tw, th = texture.size
    if btn_w <= 0 or btn_h <= 0 or tw <= 0 or th <= 0:
        return (0.0, 0.0, 1.0, 1.0)
    ta = tw / float(th)
    ba = btn_w / float(btn_h)
    if ta > ba:
        uw = ba / ta
        u0 = (1.0 - uw) / 2.0
        return (u0, 0.0, u0 + uw, 1.0)
    vh = ta / ba
    top = focus_y - vh / 2.0
    top = max(0.0, min(1.0 - vh, top))
    return (0.0, top, 1.0, top + vh)


def _uv_coords(texture, u0, v0, u1, v1):
    """Переводит доли картинки (0..1) в координаты текстуры OpenGL с учётом её uvpos/uvsize."""
    ux, uy = texture.uvpos
    uw, uh = texture.uvsize
    return [
        ux + u0 * uw, uy + v0 * uh,
        ux + u1 * uw, uy + v0 * uh,
        ux + u1 * uw, uy + v1 * uh,
        ux + u0 * uw, uy + v1 * uh,
    ]


class FotoButton(Button):
    """Кнопка с фотографией на весь фон, яркой цифрой с тёмной обводкой и затемнением при нажатии."""

    def __init__(self, photo_path=None, **kw):
        super().__init__(**kw)
        self._tex = None
        self._shadows = []
        if not photo_path:
            return
        tex = CoreImage(photo_path).texture
        tex.min_filter = "linear"
        tex.mag_filter = "linear"
        try:
            tex.wrap = "clamp_to_edge"
        except Exception:
            pass
        self._tex = tex

        # Убираем стандартный фон кнопки (иначе он накроет фотографию), белый текст оставляем
        _strip_border_image(self.canvas)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (1, 1, 1, 1)

        with self.canvas.before:
            self.fc = Color(1, 1, 1, 1)
            self.fr = Rectangle(texture=self._tex, pos=self.pos, size=self.size)
            Color(0, 0, 0, 0.82)
            # 8 сдвинутых копий текста вокруг центра = аккуратная тёмная обводка цифры
            for _ in range(8):
                self._shadows.append(Rectangle(pos=(0, 0), size=(10, 10)))

        self.bind(
            pos=self._upd_foto,
            size=self._upd_foto,
            texture=self._upd_foto,
            texture_size=self._upd_foto,
            state=self._upd_state,
        )
        self._upd_foto()

    def _upd_foto(self, *args):
        self.fr.pos = self.pos
        self.fr.size = self.size
        u0, v0, u1, v1 = _cover_uv(self._tex, self.width, self.height)
        self.fr.tex_coords = _uv_coords(self._tex, u0, v0, u1, v1)

        # Обводка ставится ровно вокруг белой цифры по той же формуле, что и у Label
        tw, th = self.texture_size
        bx = int(self.center_x - tw / 2.)
        by = int(self.center_y - th / 2.)
        off = max(1.6, th * 0.065)
        pts = [
            (off, 0), (-off, 0), (0, off), (0, -off),
            (off * 0.7, off * 0.7), (-off * 0.7, off * 0.7),
            (off * 0.7, -off * 0.7), (-off * 0.7, -off * 0.7),
        ]
        for r, (dx, dy) in zip(self._shadows, pts):
            r.texture = self.texture
            r.pos = (bx + dx, by + dy)
            r.size = (tw, th)

    def _upd_state(self, *args):
        # При нажатии фото слегка темнеет — видно, что кнопка нажата
        k = 0.62 if self.state == "down" else 1.0
        self.fc.rgba = (k, k, k, 1)


def reschitat(a, op, b):
    """Выполняет одно арифметическое действие. На 0 делить нельзя."""
    if op == "+":
        return a + b
    elif op == "-":
        return a - b
    elif op == "*":
        return a * b
    elif op == "/":
        if b == 0:
            raise ZeroDivisionError
        return a / b
    elif op == "%":  # остаток от деления
        if b == 0:
            raise ZeroDivisionError
        return a % b


def krasivo(chislo):
    """Убирает лишние нули: 12.0 -> '12', а 0.30000000004 -> '0.3'."""
    if abs(chislo - round(chislo)) < 1e-10:
        return str(int(round(chislo)))
    return str(round(chislo, 8))


class CalcApp(App):
    def build(self):
        self.title = "Калькулятор"

        # На компьютере делаем окно размером с телефон. На самом телефоне Kivy сам разворачивает на весь экран.
        if platform == "win":
            Window.size = (380, 560)

        Window.clearcolor = (0.13, 0.14, 0.16, 1)  # тёмный фон

        # Здесь будут храниться числа и состояние калькулятора:
        self.ekran = "0"        # что сейчас написано на экране
        self.pervoe = None      # первое число (запомненное)
        self.deystvie = None    # выбранный знак (+, -, *, /, %)
        self.novoe = True       # True = следующая цифра начнёт новое число

        # Главный вертикальный столбец: сверху экран, снизу кнопки
        glavnaya = BoxLayout(orientation="vertical", padding=12, spacing=12)

        # Экран калькулятора (надпись на тёмной плашке)
        ramka = BoxLayout(size_hint_y=0.24, padding=12)
        with ramka.canvas.before:
            Color(0.07, 0.08, 0.10, 1)
            self.fon = Rectangle(pos=ramka.pos, size=ramka.size)
        ramka.bind(pos=self.obnovit_fon, size=self.obnovit_fon)

        self.tablo = Label(
            text="0",
            font_size="34sp",
            halign="right",
            valign="middle",
            color=(0.45, 1, 0.55, 1),  # зелёные цифры
        )
        # Чтобы текст прижимался вправо и переносился внутри плашки:
        self.tablo.bind(size=lambda w, s: setattr(w, "text_size", (s[0], None)))
        ramka.add_widget(self.tablo)
        glavnaya.add_widget(ramka)

        # Сетка кнопок 4 колонки x 5 рядов
        setka = GridLayout(cols=4, spacing=8)
        knopki = [
            ("C", (0.75, 0.2, 0.2, 1)), ("<", (0.75, 0.2, 0.2, 1)),
            ("%", (0.35, 0.38, 0.5, 1)), ("/", (0.95, 0.55, 0.15, 1)),

            ("7", (0.24, 0.26, 0.30, 1)), ("8", (0.24, 0.26, 0.30, 1)),
            ("9", (0.24, 0.26, 0.30, 1)), ("*", (0.95, 0.55, 0.15, 1)),

            ("4", (0.24, 0.26, 0.30, 1)), ("5", (0.24, 0.26, 0.30, 1)),
            ("6", (0.24, 0.26, 0.30, 1)), ("-", (0.95, 0.55, 0.15, 1)),

            ("1", (0.24, 0.26, 0.30, 1)), ("2", (0.24, 0.26, 0.30, 1)),
            ("3", (0.24, 0.26, 0.30, 1)), ("+", (0.95, 0.55, 0.15, 1)),

            ("±", (0.24, 0.26, 0.30, 1)), ("0", (0.24, 0.26, 0.30, 1)),
            (".", (0.24, 0.26, 0.30, 1)), ("=", (0.2, 0.7, 0.3, 1)),
        ]
        self.knopki_po_tekstu = {}
        for tekst, tsvet in knopki:
            b = None
            if tekst.isdigit():
                photo_path = find_photo_for_digit(tekst)
                if photo_path:
                    try:
                        b = FotoButton(
                            photo_path=photo_path,
                            text=tekst,
                            font_size="26sp",
                            bold=True,
                        )
                    except Exception:
                        b = None  # если фото не загрузилось — ниже сделаем обычную кнопку
            if b is None:
                b = Button(
                    text=tekst,
                    font_size="24sp",
                    background_normal="",  # убрать стандартную серую картинку, чтобы цвет был чистым
                    background_color=tsvet,
                )
            # При нажатии вызываем нашу функцию press
            b.bind(on_press=self.press)
            self.knopki_po_tekstu[tekst] = b
            setka.add_widget(b)

        glavnaya.add_widget(setka)
        return glavnaya

    def obnovit_fon(self, widget, *args):
        # Перерисовываем плашку экрана, если окно поменяло размер
        self.fon.pos = widget.pos
        self.fon.size = widget.size

    def pokazat(self):
        self.tablo.text = self.ekran

    def press(self, knopka):
        """Срабатывает при каждом нажатии любой кнопки. knopka.text — её надпись."""
        t = knopka.text

        # Если было деление на ноль — следующая кнопка начинает всё заново
        if self.ekran == "Ошибка" and t != "C":
            self.ekran = "0"
            self.novoe = True

        if t.isdigit():
            if self.novoe:
                self.ekran = t
                self.novoe = False
            elif len(self.ekran) < 15:
                if self.ekran == "0":
                    self.ekran = t
                else:
                    self.ekran = self.ekran + t

        elif t == ".":
            if self.novoe:
                self.ekran = "0."
                self.novoe = False
            elif "." not in self.ekran:
                self.ekran = self.ekran + "."

        elif t == "C":
            self.ekran = "0"
            self.pervoe = None
            self.deystvie = None
            self.novoe = True

        elif t == "<":
            # Стереть последнюю цифру
            if not self.novoe:
                self.ekran = self.ekran[:-1]
                if self.ekran in ("", "-"):
                    self.ekran = "0"

        elif t == "±":
            # Поменять знак числа (+ / -)
            if self.ekran.startswith("-"):
                self.ekran = self.ekran[1:]
            elif self.ekran != "0":
                self.ekran = "-" + self.ekran

        elif t in ("/", "*", "-", "+", "%"):
            try:
                chislo = float(self.ekran)
            except ValueError:
                return
            # Если уже было выбрано действие и введено второе число — считаем сразу
            if self.pervoe is not None and self.deystvie is not None and not self.novoe:
                try:
                    self.ekran = krasivo(reschitat(self.pervoe, self.deystvie, chislo))
                except ZeroDivisionError:
                    self.ekran = "Ошибка"
                    self.pervoe = None
                    self.deystvie = None
                    self.novoe = True
                    self.pokazat()
                    return
            else:
                self.ekran = krasivo(chislo)
            self.pervoe = float(self.ekran)
            self.deystvie = t
            self.novoe = True

        elif t == "=":
            if self.pervoe is not None and self.deystvie is not None:
                try:
                    itog = reschitat(self.pervoe, self.deystvie, float(self.ekran))
                    self.ekran = krasivo(itog)
                except ZeroDivisionError:
                    self.ekran = "Ошибка"
                # Сбрасываем память действия, чтобы можно было продолжать считать с результатом
                self.pervoe = None
                self.deystvie = None
                self.novoe = True

        self.pokazat()


if __name__ == "__main__":
    CalcApp().run()
