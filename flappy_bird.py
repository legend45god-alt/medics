from pathlib import Path
import random
import subprocess
import tkinter as tk


class FlappyBird:
    WIDTH = 480
    HEIGHT = 640
    GROUND_Y = 570
    BIRD_X = 130
    PIPE_WIDTH = 68
    PIPE_GAP = 165
    FRAME_MS = 20
    START_SOUND = Path(__file__).resolve().parent / "lavden-bhojyam.mp3"
    HIT_SOUND = Path(__file__).resolve().parent / "ma-chuda-gon.mp3"
    TAP_SOUND = Path(__file__).resolve().parent / "anime-ahh.mp3"

    def __init__(self, root):
        self.root = root
        self.root.title("Flappy Bird")
        self.root.resizable(True, True)
        self.root.minsize(320, 426)

        self.canvas = tk.Canvas(
            root,
            width=self.WIDTH,
            height=self.HEIGHT,
            highlightthickness=0,
            background="#70c5ce",
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self.handle_input)
        self.root.bind("<space>", self.handle_input)
        self.root.bind("<Up>", self.handle_input)

        self.best_score = 0
        self.reset()
        self.draw()
        self.root.after(self.FRAME_MS, self.update)

    def reset(self):
        self.bird_y = self.HEIGHT / 2
        self.bird_velocity = 0
        self.pipes = []
        self.score = 0
        self.spawn_timer = 0
        self.ground_offset = 0
        self.state = "ready"

    def handle_input(self, _event):
        if getattr(_event, "keysym", None):
            self.play_sound(self.TAP_SOUND)

        if self.state == "ready":
            self.state = "playing"
            self.play_sound(self.START_SOUND)
            self.flap()
        elif self.state == "playing":
            self.flap()
        elif self.state == "game_over":
            self.reset()
            self.state = "playing"
            self.play_sound(self.START_SOUND)
            self.flap()
        return "break"

    def play_sound(self, sound_path):
        subprocess.Popen(["afplay", str(sound_path)])

    def flap(self):
        self.bird_velocity = -7.2

    def add_pipe(self):
        gap_center = random.randint(205, self.GROUND_Y - 125)
        self.pipes.append(
            {"x": self.WIDTH + 20, "gap_center": gap_center, "scored": False}
        )

    def update(self):
        if self.state == "playing":
            self.bird_velocity += 0.38
            self.bird_y += self.bird_velocity

            self.spawn_timer += self.FRAME_MS
            if not self.pipes or (
                self.spawn_timer >= 1650
                and self.pipes[-1]["x"] < self.WIDTH - 210
            ):
                self.add_pipe()
                self.spawn_timer = 0

            for pipe in self.pipes:
                pipe["x"] -= 3
                if not pipe["scored"] and pipe["x"] + self.PIPE_WIDTH < self.BIRD_X:
                    pipe["scored"] = True
                    self.score += 1

            self.pipes = [
                pipe for pipe in self.pipes if pipe["x"] + self.PIPE_WIDTH > 0
            ]
            self.ground_offset = (self.ground_offset + 3) % 24

            if self.check_collision():
                self.state = "game_over"
                self.best_score = max(self.best_score, self.score)
                self.play_sound(self.HIT_SOUND)

        self.draw()
        self.root.after(self.FRAME_MS, self.update)

    def check_collision(self):
        bird_radius = 14
        if self.bird_y - bird_radius <= 0 or self.bird_y + bird_radius >= self.GROUND_Y:
            return True

        bird_left = self.BIRD_X - bird_radius
        bird_right = self.BIRD_X + bird_radius
        for pipe in self.pipes:
            pipe_left = pipe["x"]
            pipe_right = pipe_left + self.PIPE_WIDTH
            if bird_right > pipe_left and bird_left < pipe_right:
                gap_top = pipe["gap_center"] - self.PIPE_GAP / 2
                gap_bottom = pipe["gap_center"] + self.PIPE_GAP / 2
                if self.bird_y - bird_radius < gap_top or self.bird_y + bird_radius > gap_bottom:
                    return True
        return False

    def draw(self):
        canvas = self.canvas
        canvas.delete("all")
        scale = min(
            canvas.winfo_width() / self.WIDTH,
            canvas.winfo_height() / self.HEIGHT,
        )
        self.render_scale = scale

        canvas.create_oval(45, 80, 105, 105, fill="#ffffff", outline="")
        canvas.create_oval(75, 70, 145, 105, fill="#ffffff", outline="")
        canvas.create_oval(330, 125, 390, 150, fill="#ffffff", outline="")
        canvas.create_oval(365, 112, 435, 150, fill="#ffffff", outline="")

        for pipe in self.pipes:
            left = pipe["x"]
            right = left + self.PIPE_WIDTH
            gap_top = pipe["gap_center"] - self.PIPE_GAP / 2
            gap_bottom = pipe["gap_center"] + self.PIPE_GAP / 2
            cap = 9
            green = "#55b84a"
            dark_green = "#398d3a"
            canvas.create_rectangle(left, 0, right, gap_top, fill=green, outline=dark_green, width=3)
            canvas.create_rectangle(left - 5, gap_top - cap, right + 5, gap_top, fill=green, outline=dark_green, width=3)
            canvas.create_rectangle(left, gap_bottom, right, self.GROUND_Y, fill=green, outline=dark_green, width=3)
            canvas.create_rectangle(left - 5, gap_bottom, right + 5, gap_bottom + cap, fill=green, outline=dark_green, width=3)

        canvas.create_rectangle(0, self.GROUND_Y, self.WIDTH, self.HEIGHT, fill="#ded895", outline="")
        canvas.create_rectangle(0, self.GROUND_Y, self.WIDTH, self.GROUND_Y + 12, fill="#79c84a", outline="")
        for x in range(-24, self.WIDTH + 24, 24):
            offset_x = x - self.ground_offset
            canvas.create_line(offset_x, self.GROUND_Y + 16, offset_x - 12, self.HEIGHT, fill="#c6bd7e", width=2)

        canvas.create_oval(
            self.BIRD_X - 16,
            self.bird_y - 13,
            self.BIRD_X + 16,
            self.bird_y + 13,
            fill="#ffd43b",
            outline="#d49d18",
            width=2,
        )
        canvas.create_oval(
            self.BIRD_X + 5,
            self.bird_y - 9,
            self.BIRD_X + 10,
            self.bird_y - 4,
            fill="#ffffff",
            outline="#ffffff",
        )
        canvas.create_oval(
            self.BIRD_X + 7,
            self.bird_y - 8,
            self.BIRD_X + 9,
            self.bird_y - 6,
            fill="#222222",
            outline="#222222",
        )
        canvas.create_polygon(
            self.BIRD_X + 13,
            self.bird_y,
            self.BIRD_X + 24,
            self.bird_y + 3,
            self.BIRD_X + 13,
            self.bird_y + 6,
            fill="#f28c28",
            outline="#c66b16",
        )

        if self.state == "playing":
            canvas.create_text(
                self.WIDTH / 2,
                55,
                text=str(self.score),
                fill="white",
                font=self.scaled_font(36, "bold"),
            )
        elif self.state == "ready":
            self.draw_message("FLAPPY BIRD", "Press Space or click to fly")
        else:
            self.draw_message(
                "GAME OVER",
                f"Score: {self.score}   Best: {self.best_score}\nPress Space or click to restart",
            )

        canvas.scale("all", 0, 0, scale, scale)
        canvas.move(
            "all",
            (canvas.winfo_width() - self.WIDTH * scale) / 2,
            (canvas.winfo_height() - self.HEIGHT * scale) / 2,
        )

    def draw_message(self, title, subtitle):
        self.canvas.create_rectangle(
            35, 220, self.WIDTH - 35, 350, fill="#fff8dc", outline="#8b6f3d", width=3
        )
        self.canvas.create_text(
            self.WIDTH / 2,
            260,
            text=title,
            fill="#493b2a",
            font=self.scaled_font(28, "bold"),
        )
        self.canvas.create_text(
            self.WIDTH / 2,
            310,
            text=subtitle,
            fill="#493b2a",
            font=self.scaled_font(14),
            justify="center",
        )

    def scaled_font(self, size, *styles):
        return ("Arial", max(1, round(size * self.render_scale)), *styles)


if __name__ == "__main__":
    window = tk.Tk()
    FlappyBird(window)
    window.mainloop()
