import tkinter as tk
from math import cos, sin, pi
import copy

class PlatoBody:
    def __init__(self):
        self.vertices = []
        self.edges = []

    def rotate_x(self, angle):
        c, s = cos(angle), sin(angle)
        for v in self.vertices:
            y = v[1] * c - v[2] * s
            z = v[1] * s + v[2] * c
            v[1], v[2] = y, z

    def rotate_y(self, angle):
        c, s = cos(angle), sin(angle)
        for v in self.vertices:
            x = v[0] * c + v[2] * s
            z = -v[0] * s + v[2] * c
            v[0], v[2] = x, z

    def rotate_z(self, angle):
        c, s = cos(angle), sin(angle)
        for v in self.vertices:
            x = v[0] * c - v[1] * s
            y = v[0] * s + v[1] * c
            v[0], v[1] = x, y

class Tetrahedron(PlatoBody):
    def __init__(self):
        super().__init__()
        a = 2.0
        self.vertices = [
            [a, a, a],
            [a, -a, -a],
            [-a, a, -a],
            [-a, -a, a]
        ]
        self.edges = [
            (0, 1), (0, 2), (0, 3),
            (1, 2), (2, 3), (3, 1)
        ]

class Dodecahedron(PlatoBody):
    def __init__(self):
        super().__init__()
        phi = (1 + 5**0.5) / 2
        r = 2.0
        self.vertices = []
        for i in [-1, 1]:
            for j in [-1, 1]:
                for k in [-1, 1]:
                    self.vertices.append([i * r, j * r, k * r])
        for i in [-1, 1]:
            for j in [-1, 1]:
                self.vertices.append([0, i * r / phi, j * r * phi])
                self.vertices.append([i * r / phi, j * r * phi, 0])
                self.vertices.append([i * r * phi, 0, j * r / phi])
        self._normalize_scale()
        self._build_edges()

    def _normalize_scale(self):
        scale = 1.5 / max(max(abs(v[i]) for v in self.vertices) for i in range(3))
        for v in self.vertices:
            v[0] *= scale
            v[1] *= scale
            v[2] *= scale

    def _build_edges(self):
        self.edges = []
        for i in range(len(self.vertices)):
            for j in range(i+1, len(self.vertices)):
                v1 = self.vertices[i]
                v2 = self.vertices[j]
                dist = sum((v1[k] - v2[k])**2 for k in range(3))**0.5
                if abs(dist - 2.0) < 0.5:
                    self.edges.append((i, j))

class ProjectionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Платоновы тела - 10 вариант")
        self.canvas = tk.Canvas(root, width=800, height=600, bg='black')
        self.canvas.pack()

        self.bodies = [Tetrahedron(), Dodecahedron()]
        self.angle_x = self.angle_y = self.angle_z = 0
        self.d = 5
        self.center_offset = [-2, 0, 20]
        self.dragging = False
        self.last_x = self.last_y = 0

        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)

        self.update()

    def on_mouse_down(self, event):
        self.dragging = True
        self.last_x, self.last_y = event.x, event.y

    def on_mouse_drag(self, event):
        if self.dragging:
            dx = event.x - self.last_x
            dy = event.y - self.last_y
            self.angle_y += dx * 0.01
            self.angle_x += dy * 0.01
            self.last_x, self.last_y = event.x, event.y

    def on_mouse_wheel(self, event):
        self.d -= event.delta * 0.001
        if self.d < 1:
            self.d = 1

    def central_projection(self, vertex):
        x, y, z = vertex
        if z <= 0:
            return None
        factor = self.d / z
        xp = x * factor
        yp = y * factor
        return xp, yp

    def draw_body(self, body, offset_x):
        body_copy = copy.deepcopy(body)
        for v in body_copy.vertices:
            v[0] += offset_x
            v[1] += 0
            v[2] += self.center_offset[2]

        body_copy.rotate_x(self.angle_x)
        body_copy.rotate_y(self.angle_y)
        body_copy.rotate_z(self.angle_z)

        projected = []
        for v in body_copy.vertices:
            proj = self.central_projection(v)
            if proj is None:
                return
            x, y = proj
            sx = 400 + x * 200
            sy = 300 - y * 200
            projected.append((sx, sy))

        for edge in body_copy.edges:
            try:
                x1, y1 = projected[edge[0]]
                x2, y2 = projected[edge[1]]
                self.canvas.create_line(x1, y1, x2, y2, fill='cyan', width=2)
            except:
                pass

    def update(self):
        self.canvas.delete("all")
        self.draw_body(self.bodies[0], -2.5)
        self.draw_body(self.bodies[1], 2.5)
        self.root.after(30, self.update)

if __name__ == "__main__":
    root = tk.Tk()
    app = ProjectionApp(root)
    root.mainloop()
