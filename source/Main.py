import  arcade
import os

from arcade.types import Color

WINDOW_TITLE = "My Platformer Game"
TITLE_SIZE = 8
TITLE_SCALING =8 #Perbesar skala title sebesar 8x
MAP_WIDTH = 36
MAP_HEIGHT = 30

GRID_PIXEL_SIZE = TITLE_SIZE * TITLE_SCALING

WINDOW_WIDTH = int(MAP_WIDTH * TITLE_SIZE * (TITLE_SCALING / 2)) #36 * 8 * (8 / 2)
WINDOW_HEIGHT = int(MAP_HEIGHT * TITLE_SIZE * (TITLE_SCALING / 4))

CHARACTER_SCALING = 6
GRAVITY = 1
PLAYER_MOVEMENT_SPEED = 5
PLAYER_JUMP_SPEED = 20

FOLLOW_DECAY_CONST = 0.3 #CAMERA TARGET TO PLAYER
BASE_DIRECTORY = os.path.dirname(os.path.abspath((__file__)))

class GameView(arcade.View):
    def __init__(self):
        super().__init__()

        self.camera_sprites = arcade.Camera2D() #digunakan untuk scroling screen
        self.camera_bounds = self.window.rect
        self.camera_gui = arcade.Camera2D() #digunakan untuk scroling camera
        self.scene = self.create_scene()

        self.player_sprite = arcade.Sprite(
            os.path.join(BASE_DIRECTORY, "assets", "tile_0105.png"),
            scale=CHARACTER_SCALING
        )

        self.door_opened_sound = arcade.Sound(
            os.path.join(BASE_DIRECTORY, "sound", "door-open.wav")
        )

        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite,
            self.scene["ground"],
            GRAVITY
        )

        self.jump_sound = arcade.Sound(
            os.path.join(BASE_DIRECTORY, "sound","jumping-sound.mp3" )
        )

        self.score =  0

        #Kondisi tombol keyboard
        self.left_key_pressed = False
        self.right_key_pressed = False

        self.score_display = arcade.Text(
            "",
            x = 10,
            y = 10,
            color=arcade.csscolor.WHITE,
            font_size = 10
        )

    def create_scene(self):
        layer_option ={
            "ground": {
                "use_spatial_hash": True
            }
        }

        title_map = arcade.load_tilemap(
            os.path.join(BASE_DIRECTORY, "map.json"),
            scaling = TITLE_SCALING,
            layer_options = layer_option
        )

        if title_map.background_color:
            self.window.background_color = Color.from_iterable(title_map.background_color)

        self.camera_bounds = arcade.LRBT(
            self.window.width / 2.0,
            title_map.width * GRID_PIXEL_SIZE - self.window.width / 2.0,
            self.window.height / 2.0,
            title_map.height * GRID_PIXEL_SIZE
        )
        scene = arcade.Scene.from_tilemap(title_map)
        scene.add_sprite_list("closed")
        return scene

    def reset(self):
        self.score = 0
        self.scene = self.create_scene()

        self.player_sprite.position = (120, 100)

        self.scene.add_sprite("Player", self.player_sprite)

    def on_draw(self):
        self.clear()

        with self.camera_sprites.activate():
            self.scene.draw(pixelated=True)

        with self.camera_gui.activate():
            self.score_display.text = f"Key collected: {self.score}"
            self.score_display.draw()

    def update_player_movement_speed(self):
        self.player_sprite.change_x = 0

        if self.left_key_pressed and not self.right_key_pressed:
            self.player_sprite.change_x = -PLAYER_MOVEMENT_SPEED
        elif self.right_key_pressed and not self.left_key_pressed:
            self.player_sprite.change_x = PLAYER_MOVEMENT_SPEED

    def on_key_press(self, key: int, modifiers: int):
        if key == arcade.key.SPACE:
            if self.physics_engine.can_jump():
                self.player_sprite.change_y = PLAYER_JUMP_SPEED
                arcade.play_sound(self.jump_sound)

        elif key == arcade.key.A:
            self.left_key_pressed = True
            self.update_player_movement_speed()

        elif key == arcade.key.D:
            self.right_key_pressed = True
            self.update_player_movement_speed()

    def on_key_release(self, key: int, modifiers: int):
        if key == arcade.key.A:
            self.left_key_pressed = False
            self.update_player_movement_speed()
        elif key == arcade.key.D:
            self.right_key_pressed = False
            self.update_player_movement_speed()

    def camera_to_player(self):
        self.camera_sprites.position = arcade.math.smerp_2d(
            self.camera_sprites.position,
            self.player_sprite.position,
            self.window.delta_time,
            FOLLOW_DECAY_CONST
        )

        self.camera_sprites.view_data.position = arcade.camera.grips.constrain_xy(
            self.camera_sprites.view_data, self.camera_bounds
        )

    def on_update(self, delta_time: float):
        self.physics_engine.update()

        spike_hit_list = arcade.check_for_collision_with_list(
            self.player_sprite, self.scene["spikes"]
        )

        if spike_hit_list:
            self.player_sprite.position = (120, 100)

        on_hit_barrier = arcade.check_for_collision_with_list(
            self.player_sprite, self.scene["barrier"]
        )

        if on_hit_barrier:
            self.player_sprite.position = (120, 100)

        on_key_collected = arcade.check_for_collision_with_list(
            self.player_sprite, self.scene["keys"]
        )

        for key in on_key_collected:
            key.remove_from_sprite_lists()

            self.score += 1
            arcade.play_sound(self.door_opened_sound, volume=0.5)

            self.scene["door_opened"].visible = True
            self.scene["closed"].visible = False

        self.camera_to_player()

def main():
    window = arcade.Window(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
    game = GameView()
    game.reset()

    window.show_view(game)
    arcade.run()
main()