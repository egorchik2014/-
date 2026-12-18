import json
import random
from datetime import datetime
from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Ellipse
from kivy.core.window import Window

try:
    from jnius import autoclass
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    WallpaperManager = autoclass('android.app.WallpaperManager')
    Bitmap = autoclass('android.graphics.Bitmap')
    BitmapConfig = autoclass('android.graphics.Bitmap$Config')
    Canvas = autoclass('android.graphics.Canvas')
    Paint = autoclass('android.graphics.Paint')
    ColorAndroid = autoclass('android.graphics.Color')
    Intent = autoclass('android.content.Intent')
    IS_ANDROID = True
except Exception:
    IS_ANDROID = False


class SnowLayer(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.flakes = []
        with self.canvas:
            Color(1, 1, 1, 0.85)
            for _ in range(45):
                x = random.randint(0, int(Window.width))
                y = random.randint(0, int(Window.height))
                s = random.randint(6, 14)
                dot = Ellipse(pos=(x, y), size=(s, s))
                self.flakes.append([dot, random.uniform(1.5, 4.0)])
        Clock.schedule_interval(self.move, 1 / 30.0)

    def move(self, dt):
        for item in self.flakes:
            dot, speed = item
            x, y = dot.pos
            y -= speed
            if y < -15:
                y = Window.height + 10
                x = random.randint(0, int(Window.width))
            dot.pos = (x, y)


class NewYearLauncherApp(App):
    def build(self):
        self.root = FloatLayout()
        if self.is_active_until_jan7():
            self.open_ny_desktop()
        else:
            self.open_start_screen()
        return self.root

    def is_active_until_jan7(self):
        try:
            with open("ny_state.json", "r") as f:
                data = json.load(f)
            if not data.get("active"):
                return False
            now = datetime.now()
            if now.month == 12 or (now.month == 1 and now.day <= 7):
                return True
            self.save_active(False)
            return False
        except Exception:
            return False

    def save_active(self, state):
        with open("ny_state.json", "w") as f:
            json.dump({"active": state}, f)

    def open_start_screen(self):
        self.root.clear_widgets()
        box = BoxLayout(orientation='vertical', padding=30, spacing=15,
                        size_hint=(0.85, 0.45), pos_hint={'center_x': 0.5, 'center_y': 0.5})
        box.add_widget(Label(text="Введи дату Нового года\n(31.12 или 01.01)", halign='center', font_size=18))
        self.inp = TextInput(hint_text="31.12", multiline=False, font_size=22, halign='center')
        box.add_widget(self.inp)
        btn = Button(text="Активировать", background_color=(0.85, 0.15, 0.2, 1), font_size=18)
        btn.bind(on_press=self.verify_date)
        box.add_widget(btn)
        self.msg = Label(text="")
        box.add_widget(self.msg)
        self.root.add_widget(box)

    def verify_date(self, instance):
        val = self.inp.text.strip().lower()
        if val in ["31.12", "01.01", "1.01", "31 декабря", "1 января"]:
            self.root.add_widget(SnowLayer())
            self.show_permission_popup()
        else:
            self.msg.text = "Введи 31.12 или 01.01"

    def show_permission_popup(self):
        content = BoxLayout(orientation='vertical', padding=15, spacing=10)
        content.add_widget(Label(
            text="Разрешить изменить системные\nобои телефона и включить\nновогодний стол до 7 января?",
            halign='center'
        ))
        row = BoxLayout(spacing=10, size_hint_y=0.4)
        no_btn = Button(text="Отмена")
        yes_btn = Button(text="Разрешить", background_color=(0.1, 0.7, 0.4, 1))
        row.add_widget(no_btn)
        row.add_widget(yes_btn)
        content.add_widget(row)

        popup = Popup(title="Запрос на изменение устройства", content=content, size_hint=(0.85, 0.4))
        no_btn.bind(on_press=popup.dismiss)
        yes_btn.bind(on_press=lambda x: self.apply_wallpaper_and_ui(popup))
        popup.open()

    def apply_wallpaper_and_ui(self, popup):
        popup.dismiss()
        self.save_active(True)
        if IS_ANDROID:
            try:
                activity = PythonActivity.mActivity
                wm = WallpaperManager.getInstance(activity)
                bmp = Bitmap.createBitmap(720, 1280, BitmapConfig.ARGB_8888)
                canvas = Canvas(bmp)
                canvas.drawRGB(10, 42, 26)
                paint = Paint()
                paint.setColor(ColorAndroid.WHITE)
                for _ in range(90):
                    canvas.drawCircle(random.randint(0, 720), random.randint(0, 1280), random.randint(3, 8), paint)
                wm.setBitmap(bmp)
            except Exception:
                pass
        self.open_ny_desktop()

    def open_ny_desktop(self):
        self.root.clear_widgets()
        with self.root.canvas.before:
            Color(0.04, 0.18, 0.11, 1)
            Rectangle(pos=self.root.pos, size=Window.size)

        layout = BoxLayout(orientation='vertical', padding=15, spacing=10)
        layout.add_widget(Label(text="*** С НОВЫМ ГОДОМ! (До 7 января) ***", size_hint_y=0.1, font_size=18))

        scroll = ScrollView()
        grid = GridLayout(cols=3, spacing=10, size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))

        for name, pkg in self.load_phone_apps():
            b = Button(text=f"* {name}", size_hint_y=None, height=85, background_color=(0.15, 0.45, 0.28, 0.9))
            b.bind(on_press=lambda inst, p=pkg: self.run_app(p))
            grid.add_widget(b)

        scroll.add_widget(grid)
        layout.add_widget(scroll)

        off_btn = Button(text="Отключить новогодний режим", size_hint_y=0.1, background_color=(0.75, 0.2, 0.2, 1))
        off_btn.bind(on_press=self.turn_off)
        layout.add_widget(off_btn)

        self.root.add_widget(layout)
        self.root.add_widget(SnowLayer())

    def load_phone_apps(self):
        items = []
        if IS_ANDROID:
            try:
                pm = PythonActivity.mActivity.getPackageManager()
                intent = Intent(Intent.ACTION_MAIN, None)
                intent.addCategory(Intent.CATEGORY_LAUNCHER)
                apps = pm.queryIntentActivities(intent, 0)
                for i in range(apps.size()):
                    info = apps.get(i)
                    items.append((info.loadLabel(pm).toString()[:12], info.activityInfo.packageName))
            except Exception:
                pass
        return items if items else [("Телефон", ""), ("Камера", ""), ("Настройки", "")]

    def run_app(self, pkg):
        if IS_ANDROID and pkg:
            try:
                pm = PythonActivity.mActivity.getPackageManager()
                intent = pm.getLaunchIntentForPackage(pkg)
                if intent:
                    PythonActivity.mActivity.startActivity(intent)
            except Exception:
                pass

    def turn_off(self, instance):
        self.save_active(False)
        self.open_start_screen()


if __name__ == '__main__':
    NewYearLauncherApp().run()
