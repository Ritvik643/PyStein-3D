from itertools import cycle
from camera import Camera
from settings import *
import random


class PlayerAttribs:
    def __init__(self, eng=None):
        self.health = 80 if (eng and eng.app.difficulty_hard) else PLAYER_INIT_HEALTH
        self.ammo = PLAYER_INIT_AMMO
        self.weapons = {ID.KNIFE_0: 1, ID.PISTOL_0: 0, ID.RIFLE_0: 0}
        self.weapon_id = ID.KNIFE_0
        self.num_level = 0

    def update(self, player):
        self.health = player.health
        self.ammo = player.ammo
        self.weapons = player.weapons
        self.weapon_id = player.weapon_id


class Player(Camera):
    def __init__(self, eng, position=PLAYER_POS, yaw=0, pitch=0):
        self.app = eng.app
        self.eng = eng
        self.sound = eng.sound
        self.play = eng.sound.play
        super().__init__(position, yaw, pitch)

        # these maps will update when instantiated LevelMap
        self.door_map, self.wall_map, self.item_map = None, None, None

        # attribs
        self.health = self.eng.player_attribs.health
        self.ammo = self.eng.player_attribs.ammo
        #
        self.tile_pos: Tuple[int, int] = None

        # weapon
        self.weapons = self.eng.player_attribs.weapons
        self.weapon_id = self.eng.player_attribs.weapon_id
        self.weapon_cycle = cycle(self.eng.player_attribs.weapons.keys())
        #
        self.is_shot = False
        #
        self.key = None

    def handle_events(self, event):
        if event.type == pg.KEYDOWN:
            # door interaction
            if event.key == KEYS['INTERACT']:
                self.interact_with_door()

            # switch weapon by keys
            if event.key == pg.K_1:
                self.switch_weapon(weapon_id=ID.KNIFE_0)
            elif event.key == pg.K_2:
                # Cycle between guns if player has both, otherwise select the owned one
                if self.weapons[ID.RIFLE_0] and self.weapons[ID.PISTOL_0]:
                    if self.weapon_id == ID.PISTOL_0:
                        self.switch_weapon(weapon_id=ID.RIFLE_0)
                    else:
                        self.switch_weapon(weapon_id=ID.PISTOL_0)
                elif self.weapons[ID.RIFLE_0]:
                    self.switch_weapon(weapon_id=ID.RIFLE_0)
                elif self.weapons[ID.PISTOL_0]:
                    self.switch_weapon(weapon_id=ID.PISTOL_0)

        # weapon by mouse wheel
        if event.type == pg.MOUSEWHEEL:
            weapon_id = next(self.weapon_cycle)
            if self.weapons[weapon_id]:
                self.switch_weapon(weapon_id=weapon_id)

        # shooting
        if event.type == pg.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.do_shot()

    def update(self):
        self.mouse_control()
        self.keyboard_control()
        super().update()
        #
        self.check_health()
        self.update_tile_position()
        self.pick_up_item()

    def check_health(self):
        if self.health <= 0:
            self.play(self.sound.player_death)
            #
            pg.time.wait(2000)
            self.app.show_game_over_screen()

    def check_hit_on_npc(self):
        if WEAPON_SETTINGS[self.weapon_id]['miss_probability'] > random.random():
            return None

        if npc_pos := self.eng.ray_casting.run(
                start_pos=self.position,
                direction=self.forward,
                max_dist=WEAPON_SETTINGS[self.weapon_id]['max_dist'],
                npc_to_player_flag=False
        ):
            npc = self.eng.level_map.npc_map[npc_pos]
            npc.get_damage()

    def switch_weapon(self, weapon_id):
        if self.weapons[weapon_id]:
            self.weapon_instance.weapon_id = self.weapon_id = weapon_id

    def do_shot(self):
        if self.weapon_id == ID.KNIFE_0:
            self.is_shot = True
            self.check_hit_on_npc()
            #
            self.play(self.sound.player_attack[ID.KNIFE_0])

        elif self.ammo:
            consumption = WEAPON_SETTINGS[self.weapon_id]['ammo_consumption']
            if not self.is_shot and self.ammo >= consumption:
                self.is_shot = True
                self.check_hit_on_npc()
                #
                self.ammo -= consumption
                self.ammo = max(0, self.ammo)
                #
                self.play(self.sound.player_attack[self.weapon_id])

    def update_tile_position(self):
        self.tile_pos = int(self.position.x), int(self.position.z)

    def pick_up_item(self):
        if self.tile_pos not in self.item_map:
            return None

        item = self.item_map[self.tile_pos]
        #
        if item.tex_id == ID.MED_KIT:
            val = 20 if self.app.difficulty_hard else ITEM_SETTINGS[ID.MED_KIT]['value']
            self.health += val
            self.health = min(self.health, MAX_HEALTH_VALUE)
        #
        elif item.tex_id == ID.AMMO:
            self.ammo += ITEM_SETTINGS[ID.AMMO]['value']
            self.ammo = min(self.ammo, MAX_AMMO_VALUE)
        #
        elif item.tex_id == ID.PISTOL_ICON:
            self.weapons[ID.PISTOL_0] = 1
            self.switch_weapon(weapon_id=ID.PISTOL_0)
        #
        elif item.tex_id == ID.RIFLE_ICON:
            self.weapons[ID.RIFLE_0] = 1
            self.switch_weapon(weapon_id=ID.RIFLE_0)
        #
        elif item.tex_id == ID.KEY:
            self.key = 1
        #
        self.play(self.sound.pick_up[item.tex_id])
        #
        del self.item_map[self.tile_pos]

    def interact_with_door(self):
        pos = self.position + self.forward
        int_pos = int(pos.x), int(pos.z)

        if int_pos not in self.door_map:
            return None

        door = self.door_map[int_pos]
        #
        if self.key and door.tex_id == ID.KEY_DOOR:
            #
            door.is_closed = not door.is_closed
            self.play(self.sound.player_missed)
            # next level
            pg.time.wait(300)
            #
            self.eng.player_attribs.update(player=self)
            self.eng.player_attribs.num_level += 1
            self.eng.player_attribs.num_level %= NUM_LEVELS
            self.eng.new_game()
        else:
            door.is_moving = True
            self.play(self.sound.open_door)

    def mouse_control(self):
        mouse_pos = pg.mouse.get_pos()
        center_x = int(WIN_RES.x // 2)
        center_y = int(WIN_RES.y // 2)
        
        mouse_dx = mouse_pos[0] - center_x
        mouse_dy = mouse_pos[1] - center_y
        
        if mouse_dx:
            self.rotate_yaw(delta_x=mouse_dx * MOUSE_SENSITIVITY * self.app.mouse_sensitivity)
        if mouse_dy:
            self.rotate_pitch(delta_y=mouse_dy * MOUSE_SENSITIVITY * self.app.mouse_sensitivity)
            
        if mouse_dx or mouse_dy:
            pg.mouse.set_pos(center_x, center_y)

    def keyboard_control(self):
        key_state = pg.key.get_pressed()
        vel = PLAYER_SPEED * self.app.delta_time
        next_step = glm.vec2()
        #
        if key_state[KEYS['FORWARD']]:
            next_step += self.move_forward(vel)
        if key_state[KEYS['BACK']]:
            next_step += self.move_back(vel)
        if key_state[KEYS['STRAFE_R']]:
            next_step += self.move_right(vel)
        if key_state[KEYS['STRAFE_L']]:
            next_step += self.move_left(vel)
            
        # Keyboard rotation (supports Left/Right arrow keys and Q/E keys)
        rot_speed = PLAYER_ROT_SPEED * self.app.delta_time * self.app.mouse_sensitivity
        if key_state[pg.K_LEFT] or key_state[KEYS['UP']]:
            self.rotate_yaw(delta_x=-rot_speed)
        if key_state[pg.K_RIGHT] or key_state[KEYS['DOWN']]:
            self.rotate_yaw(delta_x=rot_speed)
        #
        self.move(next_step=next_step)

    def move(self, next_step):
        if not self.is_collide(dx=next_step[0]):
            self.position.x += next_step[0]

        if not self.is_collide(dz=next_step[1]):
            self.position.z += next_step[1]

    def is_collide(self, dx=0, dz=0):
        int_pos = (
            int(self.position.x + dx + (
                PLAYER_SIZE if dx > 0 else -PLAYER_SIZE if dx < 0 else 0)
                ),
            int(self.position.z + dz + (
                PLAYER_SIZE if dz > 0 else -PLAYER_SIZE if dz < 0 else 0)
                )
        )
        # check doors
        if int_pos in self.door_map:
            return self.door_map[int_pos].is_closed
        # check walls
        return int_pos in self.wall_map
