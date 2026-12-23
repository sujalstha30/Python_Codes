import turtle
from svgpathtools import svg2paths  # type: ignore


class sketch_from_svg:

    def __init__(self, path, scale=1.0):
        self.path = path
        self.scale = scale
        self.pen = turtle.Turtle()
        self.screen = turtle.Screen()
        self.screen.colormode(255)
        self.pen.speed(0)

    def hex_to_rgb(self, hex_string):
        hex_string = hex_string.lstrip("#")
        if len(hex_string) == 6:
            r = int(hex_string[0:2], 16)
            g = int(hex_string[2:4], 16)
            b = int(hex_string[4:6], 16)
            return (r, g, b)
        return (0, 0, 0)

    def move_to(self, x, y):
        self.pen.up()
        self.pen.goto(x, y)
        self.pen.down()

    def draw(self):
        paths, attributes = svg2paths(self.path)

        for i, path in enumerate(paths):
            attr = attributes[i]
            color_hex = attr.get("fill", "#000000")

            if color_hex == "none" or not color_hex:
                continue

            color_rgb = self.hex_to_rgb(color_hex)
            self.pen.color(color_rgb)
            self.pen.fillcolor(color_rgb)
            self.pen.begin_fill()

            first_point = True
            for segment in path:
                # Sample points along each path segment
                for t in [i / 10.0 for i in range(11)]:
                    point = segment.point(t)
                    x = point.real * self.scale - 200
                    y = -point.imag * self.scale + 200

                    if first_point:
                        self.move_to(x, y)
                        first_point = False
                    else:
                        self.pen.goto(x, y)

            self.pen.end_fill()

        turtle.done()


pen = sketch_from_svg("Hanumanji.svg", scale=0.5)
pen.draw()