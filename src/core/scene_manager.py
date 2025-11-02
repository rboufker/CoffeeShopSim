import pygame

class Scene:
    def handle_event(self, event): ...
    def update(self, dt): ...
    def draw(self): ...

class SceneManager:
    def __init__(self):
        self.current = None

    def switch(self, new_scene):
        self.current = new_scene

    def handle_event(self, event):
        if self.current:
            self.current.handle_event(event)

    def update(self, dt):
        if self.current:
            self.current.update(dt)

    def draw(self):
        if self.current:
            self.current.draw()
