import math
from dataclasses import field

import flet as ft


def factorial(x):
    # 0以上の整数だけ計算できる（171!以上はfloatに収まらないのでエラー）
    if x < 0 or x % 1 != 0 or x > 170:
        raise ValueError
    return math.factorial(int(x))


MAX_DIGITS = 12  # 入力・表示できる桁数
#幅的には32桁ほど表示したいが、floatの精度が15桁程度なので、12桁に丸めることで計算の正確さを保つ。


# 表示中の数xを1つ受け取る科学計算
UNARY_FUNCS = {
    "x²": lambda x: x**2,
    "√x": math.sqrt,
    "1/x": lambda x: 1 / x,
    "x!": factorial,
    "ln": math.log,
    "log₁₀": math.log10,
    "sin": lambda x: math.sin(math.radians(x)),  # 度数法
    "cos": lambda x: math.cos(math.radians(x)),  # 度数法
}


def apply_unary(name, x):
    try:
        # 小数の誤差を丸める（sin 30° = 0.49999999999999994 → 0.5）
        return round(UNARY_FUNCS[name](x), 10)
    except (ValueError, ZeroDivisionError, OverflowError):
        return "Error"


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE
    style: ft.ButtonStyle = field(
        default_factory=lambda: ft.ButtonStyle(padding=0)
    )


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class SciButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_10
    color: ft.Colors = ft.Colors.WHITE
    style: ft.ButtonStyle = field(
        default_factory=lambda: ft.ButtonStyle(padding=0)
    )


@ft.control
class CalcApp(ft.Container):
    def init(self):
        self.reset()
        self.last_operator = None  # = の連続押し用：最後の演算子
        self.last_operand = 0  # = の連続押し用：最後の2つ目の数
        self.width = 500
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", size=20, color=ft.Colors.WHITE)
        self.content = ft.Column(
            controls=[
                ft.Row(controls=[self.result], alignment=ft.MainAxisAlignment.END),
                ft.Row(
                    controls=[
                        SciButton(content="x²", on_click=self.button_clicked),
                        SciButton(content="xʸ", on_click=self.button_clicked),
                        ExtraActionButton(content="←", on_click=self.button_clicked),
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="√x", on_click=self.button_clicked),
                        SciButton(content="1/x", on_click=self.button_clicked),
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="x!", on_click=self.button_clicked),
                        SciButton(content="π", on_click=self.button_clicked),
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="ln", on_click=self.button_clicked),
                        SciButton(content="log₁₀", on_click=self.button_clicked),
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="sin", on_click=self.button_clicked),
                        SciButton(content="cos", on_click=self.button_clicked),
                        DigitButton(content="+/-", on_click=self.button_clicked),
                        DigitButton(content="0", on_click=self.button_clicked),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )
        
    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")
        if data != "=":
            # = 以外を押したら、= の連続押しは終わり
            self.last_operator = None

        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()
            self.last_operator = None

        elif data == "←":
            if not self.new_operand:
                value = str(self.result.value)[:-1]
                if value in ("", "-"):#-だけ残る時も
                    value = "0"
                self.result.value = value

        elif data in UNARY_FUNCS:
            result = apply_unary(data, float(self.result.value))
            if result == "Error":
                self.result.value = "Error"
            else:
                self.result.value = self.format_number(result)
            self.new_operand = True

        elif data == "π":
            self.result.value = round(math.pi, 10)
            self.new_operand = True

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            value = str(self.result.value)
            if value == "0" or self.new_operand:
                # 最初に . を押したら 0. にする（"." だけだと float() で落ちる）
                self.result.value = "0." if data == "." else data
                self.new_operand = False
            elif data == "." and "." in value:
                pass  # 小数点は1つまで
            elif data != "." and sum(c.isdigit() for c in value) >= MAX_DIGITS:
                pass  # 12桁を超える入力は受け付けない
            else:
                self.result.value = value + data

        elif data in ("+", "-", "*", "/", "xʸ"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            self.operator_pressed = True
            if self.result.value == "Error":
                self.operand1 = "0"
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data == "=":
            if self.last_operator is not None:
                # 2回目以降の = ：答えに同じ計算をもう一度かける
                self.result.value = self.calculate(
                    float(self.result.value), self.last_operand, self.last_operator
                )
            else:
                operand2 = float(self.result.value)
                self.result.value = self.calculate(
                    self.operand1, operand2, self.operator
                )
                if self.operator_pressed:
                    # 次の = のために、演算子と2つ目の数を覚えておく
                    self.last_operator = self.operator
                    self.last_operand = operand2
            self.reset()

        elif data == "%":
            self.result.value = self.format_number(float(self.result.value) / 100)
            self.reset()

        elif data == "+/-":
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)

            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )

        self.update()

    def format_number(self, num):
        # 無限大（inf）や非数（nan）は計算できないのでエラー
        if math.isinf(num) or math.isnan(num):
            return "Error"
        # 大きすぎる・小さすぎる数は指数表示（例：1.2345679e+20）
        if num != 0 and (abs(num) >= 10**MAX_DIGITS or abs(num) < 1e-9):
            return f"{num:.8g}"
        # 12桁に丸めて小数の誤差を消す（0.1 + 0.2 → 0.3）
        num = float(f"{num:.{MAX_DIGITS}g}")
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)

        elif operator == "-":
            return self.format_number(operand1 - operand2)

        elif operator == "*":
            return self.format_number(operand1 * operand2)

        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

        elif operator == "xʸ":
            try:
                result = operand1**operand2
            except (ZeroDivisionError, OverflowError):
                return "Error"
            # 負の数の小数乗（例：(-8)^0.5）は複素数になるのでエラー
            if isinstance(result, complex):
                return "Error"
            return self.format_number(round(result, 10))

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True
        self.operator_pressed = False


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"

    calc = CalcApp()

    page.add(calc)


if __name__ == "__main__":
    ft.run(main)
