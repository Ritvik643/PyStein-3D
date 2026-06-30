from player import Player, PlayerAttribs
from scene import Scene
from shader_program import ShaderProgram
from path_finding import PathFinder
from ray_casting import RayCasting
from level_map import LevelMap
from textures import Textures
from sound import Sound
import pygame as pg


class Engine:
    def __init__(self, app, num_level=0):
        self.app = app
        self.ctx = app.ctx
        self.num_level = 0

        self.textures = Textures(self)
        self.sound = Sound(self)

        self.player_attribs = PlayerAttribs(self)
        self.player_attribs.num_level = num_level
        self.player: Player = None
        self.shader_program: ShaderProgram = None
        self.scene: Scene = None

        self.level_map: LevelMap = None
        self.ray_casting: RayCasting = None
        self.path_finder: PathFinder = None
        self.new_game()

    def new_game(self):
        pg.mixer.music.play(-1)
        self.player = Player(self)
        self.shader_program = ShaderProgram(self)
        self.level_map = LevelMap(
            self, tmx_file=f'level_{self.player_attribs.num_level}.tmx'
        )
        self.ray_casting = RayCasting(self)
        self.path_finder = PathFinder(self)
        self.scene = Scene(self)

    def update_npc_map(self):
        new_npc_map = {}
        for npc in self.level_map.npc_list:
            if npc.is_alive:
                new_npc_map[npc.tile_pos] = npc
            else:
                self.level_map.npc_list.remove(npc)
        #
        self.level_map.npc_map = new_npc_map

    def handle_events(self, event):
        self.player.handle_events(event=event)

    def update(self):
        self.update_npc_map()
        self.player.update()
        self.shader_program.update()
        self.scene.update()

    def render(self):
        self.scene.render()

    def save_state(self):
        state = {}
        # Save player attributes
        state['player_attribs_health'] = self.player_attribs.health
        state['player_attribs_ammo'] = self.player_attribs.ammo
        state['player_attribs_weapons'] = self.player_attribs.weapons.copy()
        state['player_attribs_weapon_id'] = self.player_attribs.weapon_id
        state['player_attribs_num_level'] = self.player_attribs.num_level
        
        # Save player positional state
        import glm
        state['player_pos'] = glm.vec3(self.player.position)
        state['player_yaw'] = self.player.yaw
        state['player_pitch'] = self.player.pitch
        state['player_health'] = self.player.health
        state['player_ammo'] = self.player.ammo
        state['player_weapons'] = self.player.weapons.copy()
        state['player_key'] = self.player.key
        
        # Save items map state (active item positions)
        state['item_tiles'] = set(self.level_map.item_map.keys())
        
        # Save doors state
        doors_state = {}
        for pos, door in self.level_map.door_map.items():
            doors_state[pos] = {
                'is_closed': door.is_closed,
                'is_moving': door.is_moving,
                'pos_y': door.pos.y
            }
        state['doors_state'] = doors_state
        
        # Save NPC state
        npcs_state = []
        for npc in self.level_map.npc_list:
            npcs_state.append({
                'is_alive': npc.is_alive,
                'health': npc.health,
                'pos': glm.vec3(npc.pos),
                'tile_pos': npc.tile_pos,
                'is_player_spotted': npc.is_player_spotted
            })
        state['npcs_state'] = npcs_state
        
        return state

    def restore_state(self, state):
        # Restore player attributes
        self.player_attribs.health = state['player_attribs_health']
        self.player_attribs.ammo = state['player_attribs_ammo']
        self.player_attribs.weapons = state['player_attribs_weapons']
        self.player_attribs.weapon_id = state['player_attribs_weapon_id']
        self.player_attribs.num_level = state['player_attribs_num_level']
        
        # Restore player positional state
        self.player.position = state['player_pos']
        self.player.yaw = state['player_yaw']
        self.player.pitch = state['player_pitch']
        self.player.health = state['player_health']
        self.player.ammo = state['player_ammo']
        self.player.weapons = state['player_weapons']
        self.player.weapon_id = state['player_attribs_weapon_id']
        self.player.switch_weapon(state['player_attribs_weapon_id'])
        self.player.key = state['player_key']
        
        # Explicitly restore maps and update vectors/matrix
        self.player.door_map = self.level_map.door_map
        self.player.wall_map = self.level_map.wall_map
        self.player.item_map = self.level_map.item_map
        self.player.update_vectors()
        self.player.update_view_matrix()
        
        # Restore items
        item_tiles = state['item_tiles']
        for pos in list(self.level_map.item_map.keys()):
            if pos not in item_tiles:
                del self.level_map.item_map[pos]
                
        # Restore doors
        doors_state = state['doors_state']
        for pos, door in self.level_map.door_map.items():
            if pos in doors_state:
                door.is_closed = doors_state[pos]['is_closed']
                door.is_moving = doors_state[pos]['is_moving']
                door.pos.y = doors_state[pos]['pos_y']
                door.m_model = door.get_model_matrix()
                
        # Restore NPCs
        npcs_state = state['npcs_state']
        new_npc_list = []
        new_npc_map = {}
        
        for i, npc in enumerate(self.level_map.npc_list):
            if i < len(npcs_state):
                npc_s = npcs_state[i]
                npc.is_alive = npc_s['is_alive']
                npc.health = npc_s['health']
                npc.pos = npc_s['pos']
                npc.tile_pos = npc_s['tile_pos']
                npc.is_player_spotted = npc_s['is_player_spotted']
                npc.m_model = npc.get_model_matrix()
                if npc.is_alive:
                    new_npc_list.append(npc)
                    new_npc_map[npc.tile_pos] = npc
                    
        self.level_map.npc_list = new_npc_list
        self.level_map.npc_map = new_npc_map
        
        # Update the number of instances for instanced meshes in self.scene
        self.scene.instanced_item_mesh.num_instances = len(self.scene.items)
        self.scene.instanced_npc_mesh.num_instances = len(self.scene.npc)
        self.scene.instanced_door_mesh.num_instances = len(self.scene.doors)
