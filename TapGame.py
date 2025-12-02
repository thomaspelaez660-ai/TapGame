from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.core.window import Window
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.animation import Animation
from kivy.core.audio import SoundLoader
from kivy.uix.label import Label
from kivy.clock import Clock
import kivy

kivy.require('1.0.6')

class Mechanics(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"

        self.score = 0
        self.prev_score = 0
        self.tap_count = 0
        self.game_over_flag = False
        self.win_flag = False
        self.auto_button_unlocked = False
        self.auto_btn_widget = None
        self.secret_code = ""

        Window.clearcolor = (0, 0, 0, 1)

        # Load high score
        try:
            with open("/storage/emulated/0/high_score.txt") as f:
                self.high_score = int(f.read())
        except FileNotFoundError:
            self.high_score = 0

        # Load sounds
        self.game_over_sound = SoundLoader.load("/storage/emulated/0/TapGame/Game_Over.wav")
        self.you_win_sound = SoundLoader.load("/storage/emulated/0/TapGame/You_Win.wav")
        self.sound = SoundLoader.load("/storage/emulated/0/TapGame/tapped_button.wav")

        # High score label
        self.high_score_label = Label(text=f"High Score: {self.high_score}", font_size=40)
        self.add_widget(self.high_score_label)

        # Logo
        self.logo = Image(
            source="/storage/emulated/0/TapGame/logo.png",
            size_hint=(None, None),
            size=(700, 700)
        )
        self.add_widget(self.logo)

        # Score label
        self.label = Label(text=f"Score: {self.score}", font_size=40)
        self.add_widget(self.label)

        # Tap button
        self.button = Button(
            background_normal="/storage/emulated/0/TapGame/mybutton.png",
            background_down="/storage/emulated/0/TapGame/mybutton_pressed.png",
            border=(0, 0, 0, 0),
            size_hint=(None, None),
            size=(700, 700)
        )
        self.button.bind(on_press=self.add_points)
        self.button.bind(on_press=self.play_sound)
        self.button.bind(on_press=self.start_scoring)
        self.button.bind(on_release=self.stop_scoring)
        self.add_widget(self.button)

        # Bind keyboard input for Easter egg
        self._keyboard = Window.request_keyboard(self._keyboard_closed, self)
        if self._keyboard:
            self._keyboard.bind(on_key_down=self._on_key_down)

        Clock.schedule_interval(self.update, 1)

    # Keyboard callbacks
    def _keyboard_closed(self):
        if self._keyboard:
            self._keyboard.unbind(on_key_down=self._on_key_down)
            self._keyboard = None

    def _on_key_down(self, keyboard, keycode, text, modifiers):
        if text:
            self.secret_code += text.lower()
            if self.secret_code.endswith("autobtn"):
                self.unlock_auto_button()
        return True

    def update(self, dt):
        if self.score > 0 and not self.win_flag:
            self.score -= 1
            if self.score < 0:
                self.score = 0
            self.label.text = f"Score: {self.score}"

        if self.score < 1000:
            self.label.color = (1, 0, 0, 1)
        elif self.score < 5000:
            self.label.color = (1, 1, 0, 1)
        else:
            self.label.color = (0, 1, 0, 1)

        if self.prev_score > 0 and self.score <= 0 and not self.game_over_flag:
            self.game_over(None)

        self.prev_score = self.score
        self.You_Win(None)

    def start_scoring(self, *args):
        if hasattr(self, 'event'):
            try: self.event.cancel()
            except: pass
            del self.event
        self.event = Clock.schedule_interval(self.add_points, 0.1)

    def stop_scoring(self, *args):
        if hasattr(self, 'event'):
            try: self.event.cancel()
            except: pass
            del self.event

    def game_over(self, instance):
        self.button.disabled = True

        if self.score <= 0:
            self.text = Label(text="Game Over", font_size=40)
            self.btn = Button(
                background_normal="/storage/emulated/0/TapGame/Restart.png",
                background_down="/storage/emulated/0/TapGame/Restart_pressed.png",
                border=(0, 0, 0, 0),
                size_hint=(None, None),
                size=(700, 700)
            )
            self.btn.bind(on_press=self.restart)
            self.add_widget(self.text)
            self.add_widget(self.btn)
            self.remove_widget(self.logo)
            self.remove_widget(self.label)
            self.remove_widget(self.button)

            if self.game_over_sound:
                self.game_over_sound.play()

            self.game_over_flag = True

    def play_sound(self, instance):
        if self.sound:
            self.sound.play()

    def restart(self, instance):
        self.score = 0
        self.label.text = f"Score: {self.score}"

        self.button.disabled = False
        self.remove_widget(self.btn)
        self.remove_widget(self.text)
        self.add_widget(self.logo)
        self.add_widget(self.label)
        self.add_widget(self.button)

    def You_Win(self, instance):
        if self.score >= 99999 and not self.win_flag:
            self.button.disabled = True
            if hasattr(self, 'event'):
                self.event.cancel()

            self.win_label = Label(text="You Win!", font_size=40, opacity=0)
            self.add_widget(self.win_label, index=3)
            self.remove_widget(self.logo)

            self.win_flag = True
            if self.you_win_sound:
                self.you_win_sound.play()

            Clock.unschedule(self.update)
            anim = Animation(opacity=1, y=self.win_label.y + 50, duration=1)
            anim.start(self.win_label)

        self.game_over_flag = False

    # Easter egg: unlock AUTO MAX button
    def unlock_auto_button(self):
        if self.auto_button_unlocked:
            return
        self.auto_button_unlocked = True

        self.auto_btn_widget = Button(
            text="AUTO MAX",
            size=(700, 100),
            size_hint=(None, None),
            background_color=(1, 0.5, 0, 1)
        )
        self.auto_btn_widget.bind(on_press=self.max_score)
        self.add_widget(self.auto_btn_widget)
        print("Easter Egg Activated! AUTO button unlocked.")

    def max_score(self, instance):
        self.score = 99999
        self.label.text = f"Score: {self.score}"
        self.You_Win(None)

    def add_points(self, instance):
        self.tap_count += 1
        if self.tap_count >= 10:
            self.score += 10
            self.tap_count = 0

        self.score += 1
        self.label.text = f"Score: {self.score}"

        if self.score > self.high_score:
            self.high_score = self.score
            self.high_score_label.text = f"High Score: {self.high_score}"
            with open("/storage/emulated/0/high_score.txt", "w") as f:
                f.write(str(self.high_score))

class TapGame(App):
    def build(self):
        return Mechanics()

if __name__ == '__main__':
    TapGame().run()