import pygame as pg
from matrix_functions import *
from numba import njit


@njit(fastmath=True)
def any_func(arr, a, b):
    return np.any((arr == a) | (arr == b))


class Object3D:
    def __init__(self, render, vertices='', faces=''):
        self.render = render
        self.vertices = np.array(vertices)
        self.faces = faces
        #self.translate([0.0001, 0.0001, 0.0001])

        self.font = pg.font.SysFont('Arial', 30, bold=True)
        self.color_faces = [(pg.Color('orange'), face) for face in self.faces]
        self.movement_flag, self.draw_vertices = True, False
        self.label = ''
        self.light_direction = np.array([0, 0, 3], dtype=np.float64)
        self.light_direction /= np.linalg.norm(self.light_direction)
        self.selected_axis = None
        self.dragging = False

    def draw(self):
        self.screen_projection()
        # self.movement()

    def movement(self):
        if self.movement_flag:
            self.rotate_y(-(pg.time.get_ticks() % 0.005))
            self.translate([0.01, 0, 0])

    def screen_projection(self):
        camera_matrix = self.render.camera.camera_matrix()
        vertices_world = self.vertices
        vertices_view = vertices_world @ camera_matrix
        vertices_proj = vertices_view @ self.render.projection.projection_matrix
        w = vertices_proj[:, -1]
        w[w == 0] = 0.0001
        vertices_proj /= w.reshape(-1, 1)
        vertices_proj = vertices_proj @ self.render.projection.to_screen_matrix
        vertices_screen = vertices_proj[:, :2]
        polygons_to_draw = []
        for index, color_face in enumerate(self.color_faces):
            base_color, face = color_face
            if len(face) < 3:
                polygon = vertices_screen[face]
                pg.draw.line(
                    self.render.screen,
                    base_color,
                    polygon[0],
                    polygon[1],
                    2
                )
                continue

            face_vertices_view = vertices_view[face]
            # near clipping
            if np.any(face_vertices_view[:, 2] <= self.render.camera.near_plane):
                continue
            # normal
            normal = self.face_normal(face, vertices_view)
            # back-face culling
            camera_ray = face_vertices_view[0][:3]
            if np.dot(normal, camera_ray) >= 0:
                continue
            # lighting
            light = -self.light_direction
            ambient = 0.25
            diffuse = max(0, np.dot(normal, light))
            brightness = ambient + diffuse * 0.75
            brightness = brightness ** 0.7
            r = min(255, int(base_color.r * brightness))
            g = min(255, int(base_color.g * brightness))
            b = min(255, int(base_color.b * brightness))
            shaded_color = (r, g, b)
            polygon = vertices_screen[face]
            depth = np.mean(face_vertices_view[:, 2])
            polygons_to_draw.append((depth, shaded_color, polygon))
        polygons_to_draw.sort(key=lambda item: item[0], reverse=True)
        for depth, color, polygon in polygons_to_draw:
            pg.draw.polygon(self.render.screen, color, polygon)
            #pg.draw.polygon(self.render.screen, pg.Color('black'), polygon, 1)
    

    def face_normal(self, face, vertices):
        v0 = vertices[face[0]][:3]
        v1 = vertices[face[1]][:3]
        v2 = vertices[face[2]][:3]
        a = v1 - v0
        b = v2 - v0
        normal = np.cross(b, a)
        length = np.linalg.norm(normal)
        if length == 0:
            return normal
        return normal / length
    
    
    def center(self):
        return np.mean(self.vertices[:, :3], axis=0)

    def translate(self, pos):
        self.vertices = self.vertices @ translate(pos)
        

    def scale(self, scale_to):
        self.vertices = self.vertices @ scale(scale_to)

    def scale_x(self, scale_to):
        self.vertices = self.vertices @ scale_x(scale_to)

    def scale_y(self, scale_to):
        self.vertices = self.vertices @ scale_y(scale_to)

    def scale_z(self, scale_to):
        self.vertices = self.vertices @ scale_z(scale_to)

    def rotate_x(self, angle):
        center = self.center()

        self.vertices = (
            self.vertices
            @ translate([-center[0], -center[1], -center[2]])
            @ rotate_x(angle)
            @ translate(center)
        )

    def rotate_y(self, angle):
        center = self.center()

        self.vertices = (
            self.vertices
            @ translate([-center[0], -center[1], -center[2]])
            @ rotate_y(angle)
            @ translate(center)
        )

    def rotate_z(self, angle):
        center = self.center()

        self.vertices = (
            self.vertices
            @ translate([-center[0], -center[1], -center[2]])
            @ rotate_z(angle)
            @ translate(center)
        )


class Axes(Object3D):
    def __init__(self, render, parent=None):
        super().__init__(render)
        self.axis_vectors = {
            'x': np.array([1, 0, 0]),
            'y': np.array([0, 1, 0]),
            'z': np.array([0, 0, 1]),
        }
        # self.vertices = np.array([(0, 0, 0, 1), (1, 0, 0, 1), (0, 1, 0, 1), (0, 0, 1, 1)])
        # self.faces = np.array([(0, 1), (0, 2), (0, 3)])
        self.parent = parent
        if parent is None:
            self.vertices = np.array([(0, 0, 0, 1), (1, 0, 0, 1), (0, 1, 0, 1), (0, 0, 1, 1)])
            self.faces = np.array([(0, 1), (0, 2), (0, 3)])
        else:
            center = self.parent.center()
            
            self.vertices = np.array([
                [center[0], center[1], center[2], 1],
                [center[0] + 1, center[1], center[2], 1],
                [center[0], center[1] + 1, center[2], 1],
                [center[0], center[1], center[2] + 1, 1],
            ])
            #print(parent.vertices)
            self.faces = np.array([(0, 1), (0, 2), (0, 3)])
        self.colors = [pg.Color('red'), pg.Color('green'), pg.Color('blue')]
        self.color_faces = [(color, face) for color, face in zip(self.colors, self.faces)]
        self.draw_vertices = False
        self.label = 'XYZ'

        def point_line_distance(point, a, b):
            pa = point - a
            ba = b - a
            h = np.clip(np.dot(pa, ba) / np.dot(ba, ba), 0, 1)
            return np.linalg.norm(pa - ba * h)
        
        def check_axis_hit(self, mouse_pos, vertices_screen):
            threshold = 10
            axes = {
                'x': (vertices_screen[0], vertices_screen[1]),
                'y': (vertices_screen[0], vertices_screen[2]),
                'z': (vertices_screen[0], vertices_screen[3]),
            }
            for axis_name, (a, b) in axes.items():
                dist = self.point_line_distance(
                    np.array(mouse_pos),
                    np.array(a),
                    np.array(b)
                )
                if dist < threshold:
                    return axis_name
            return None