# Калькулятор с окном и кнопками (библиотека Kivy).
# Работает и на ПК, и на телефоне в Pydroid 3 (нужно поставить kivy через Pip).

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
from kivy.utils import platform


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
        for tekst, tsvet in knopki:
            b = Button(
                text=tekst,
                font_size="24sp",
                background_normal="",  # убрать стандартную серую картинку, чтобы цвет был чистым
                background_color=tsvet,
            )
            # При нажатии вызываем нашу функцию press
            b.bind(on_press=self.press)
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
