import os
import sys
import subprocess

# Auto-relaunch inside virtual environment if packages are missing
try:
    import moderngl as mgl
except ImportError:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    venv_dir = os.path.join(script_dir, '.venv')
    if os.name == 'nt':
        python_exe = os.path.join(venv_dir, 'Scripts', 'python.exe')
    else:
        python_exe = os.path.join(venv_dir, 'bin', 'python')
        
    if os.path.exists(python_exe):
        print("Relaunching in virtual environment (.venv) to load dependencies...")
        result = subprocess.run([python_exe] + sys.argv)
        sys.exit(result.returncode)
    else:
        print("Error: Required dependencies (moderngl, etc.) not found in system Python and no .venv found.")
        print("Please launch the game using: python3 run.py")
        sys.exit(1)

from engine import Engine
from settings import *


class Game:
    def __init__(self):
        pg.init()
        
        # User settings
        self.mouse_sensitivity = 1.0  # multiplier: 1.0 is default (100%)
        self.sound_enabled = True     # Toggle music and sound on/off
        self.difficulty_hard = False  # Hard mode toggle
        
        self.show_main_menu()
        
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MAJOR_VERSION, MAJOR_VERSION)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MINOR_VERSION, MINOR_VERSION)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_PROFILE_MASK, pg.GL_CONTEXT_PROFILE_CORE)
        pg.display.gl_set_attribute(pg.GL_DEPTH_SIZE, DEPTH_SIZE)

        pg.display.set_mode(WIN_RES, flags=pg.OPENGL | pg.DOUBLEBUF)
        self.ctx = mgl.create_context()

        self.ctx.enable(flags=mgl.DEPTH_TEST | mgl.BLEND)
        self.ctx.gc_mode = 'auto'

        self.clock = pg.time.Clock()
        self.delta_time = 0
        self.time = 0

        pg.event.set_grab(True)
        pg.mouse.set_visible(False)
        pg.mouse.set_pos(int(WIN_RES.x // 2), int(WIN_RES.y // 2))

        self.is_running = True
        self.fps_value = 0

        self.engine = Engine(self)

        self.anim_trigger = False
        self.anim_event = pg.USEREVENT + 0
        pg.time.set_timer(self.anim_event, SYNC_PULSE)

        self.sound_trigger = False
        self.sound_event = pg.USEREVENT + 1
        pg.time.set_timer(self.sound_event, 750)

    def update(self):
        self.engine.update()
        #
        self.delta_time = self.clock.tick()
        self.time = pg.time.get_ticks() * 0.001
        self.fps_value = int(self.clock.get_fps())
        pg.display.set_caption(f'{self.fps_value}')

    def render(self):
        self.ctx.clear(color=BG_COLOR)
        self.engine.render()
        pg.display.flip()

    def handle_events(self):
        self.anim_trigger, self.sound_trigger = False, False

        for event in pg.event.get():
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                self.is_running = False
            #
            if event.type == pg.KEYDOWN and (event.key == pg.K_LSHIFT or event.key == pg.K_RSHIFT):
                self.show_pause_menu()
                break
            #
            if event.type == self.anim_event:
                self.anim_trigger = True
            #
            if event.type == self.sound_event:
                self.sound_trigger = True
            #
            self.engine.handle_events(event=event)

    def run(self):
        while self.is_running:
            self.handle_events()
            self.update()
            self.render()
        pg.quit()
        sys.exit()

    def show_main_menu(self):
        # Create standard 2D window for menu
        screen = pg.display.set_mode((int(WIN_RES.x), int(WIN_RES.y)))
        pg.display.set_caption("PyStein 3D - Main Menu")
        
        # Load theme music
        try:
            pg.mixer.init()
            pg.mixer.music.load('assets/sounds/theme.ogg')
            pg.mixer.music.set_volume(0.15 if self.sound_enabled else 0.0)
            pg.mixer.music.play(-1)
        except Exception as e:
            print("Could not load/play music in menu:", e)
            
        # Try loading the screenshot background
        bg_image = None
        bg_path = 'screenshot/LaunchPage.jpeg'
        try:
            bg_image = pg.image.load(bg_path)
            bg_image = pg.transform.scale(bg_image, (int(WIN_RES.x), int(WIN_RES.y)))
        except Exception as e:
            print(f"Could not load menu background image: {e}")
            
        # Try loading menu sounds for hover/select
        hover_sound = None
        select_sound = None
        hover_sound_played = False
        try:
            hover_sound = pg.mixer.Sound('assets/sounds/p_missed.wav')
            hover_sound.set_volume(0.2)
            select_sound = pg.mixer.Sound('assets/sounds/p_open_door.wav')
            select_sound.set_volume(0.4)
        except Exception as e:
            print("Could not load menu sounds:", e)
            
        # Set up menu loop variables
        in_menu = True
        pg.font.init()
        font = pg.font.SysFont('Impact', 40)
        
        menu_items = ['START GAME', 'SETTINGS', 'HOW TO PLAY', 'EXIT']
        selected_index = 0
        
        # Pre-calculate rects for collision checks
        item_rects = []
        for i, item in enumerate(menu_items):
            text_surf = font.render(item, True, (0, 0, 0))
            text_rect = text_surf.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 80 + i * 65))
            item_rects.append(text_rect)
        
        # Mouse cursor settings for menu
        pg.mouse.set_visible(True)
        pg.event.set_grab(False)
        
        # Timing
        clock = pg.time.Clock()
        
        while in_menu:
            # Events
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    sys.exit()
                elif event.type == pg.KEYDOWN:
                    if event.key == pg.K_UP or event.key == pg.K_w:
                        selected_index = (selected_index - 1) % len(menu_items)
                        if hover_sound and not hover_sound_played and self.sound_enabled:
                            hover_sound.play()
                            hover_sound_played = True
                    elif event.key == pg.K_DOWN or event.key == pg.K_s:
                        selected_index = (selected_index + 1) % len(menu_items)
                        if hover_sound and not hover_sound_played and self.sound_enabled:
                            hover_sound.play()
                            hover_sound_played = True
                    elif event.key == pg.K_RETURN or event.key == pg.K_SPACE:
                        if select_sound and self.sound_enabled:
                            select_sound.play()
                            pg.time.wait(200)
                        if selected_index == 0:
                            in_menu = False
                        elif selected_index == 1:
                            self.show_settings_menu()
                            # Restore mouse/event state for main menu
                            pg.mouse.set_visible(True)
                            pg.event.set_grab(False)
                        elif selected_index == 2:
                            self.show_how_to_play()
                            pg.mouse.set_visible(True)
                            pg.event.set_grab(False)
                        else:
                            pg.quit()
                            sys.exit()
                elif event.type == pg.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_pos = pg.mouse.get_pos()
                        for i, rect in enumerate(item_rects):
                            if rect.collidepoint(mouse_pos):
                                if select_sound and self.sound_enabled:
                                    select_sound.play()
                                    pg.time.wait(200)
                                if i == 0:
                                    in_menu = False
                                elif i == 1:
                                    self.show_settings_menu()
                                    pg.mouse.set_visible(True)
                                    pg.event.set_grab(False)
                                elif i == 2:
                                    self.show_how_to_play()
                                    pg.mouse.set_visible(True)
                                    pg.event.set_grab(False)
                                else:
                                    pg.quit()
                                    sys.exit()
                                    
            # Track mouse hover
            mouse_pos = pg.mouse.get_pos()
            for i, rect in enumerate(item_rects):
                if rect.collidepoint(mouse_pos) and selected_index != i:
                    selected_index = i
                    if hover_sound and not hover_sound_played and self.sound_enabled:
                        hover_sound.play()
                        hover_sound_played = True
                        
            # Render background
            if bg_image:
                screen.blit(bg_image, (0, 0))
            else:
                screen.fill((20, 20, 20))
                
            # Draw semi-transparent overlay box for menu options
            overlay = pg.Surface((400, 300))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            overlay_rect = overlay.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 175))
            screen.blit(overlay, overlay_rect)
            
            # Draw menu items
            for i, item in enumerate(menu_items):
                color = (255, 215, 0) if i == selected_index else (180, 180, 180)
                text_surf = font.render(item, True, color)
                text_rect = text_surf.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 80 + i * 65))
                screen.blit(text_surf, text_rect)
                
                if i == selected_index:
                    indicator_surf = font.render(">", True, (255, 69, 0))
                    ind_rect = indicator_surf.get_rect(right=text_rect.left - 20, centery=text_rect.centery)
                    screen.blit(indicator_surf, ind_rect)
                    
            pg.display.flip()
            clock.tick(60)
            
        # Transition to OpenGL
        pg.display.quit()
        pg.display.init()

    def show_settings_menu(self):
        screen = pg.display.set_mode((int(WIN_RES.x), int(WIN_RES.y)))
        pg.display.set_caption("PyStein 3D - Settings")
        
        bg_image = None
        bg_path = 'screenshot/LaunchPage.jpeg'
        try:
            bg_image = pg.image.load(bg_path)
            bg_image = pg.transform.scale(bg_image, (int(WIN_RES.x), int(WIN_RES.y)))
        except Exception as e:
            print(f"Could not load settings background: {e}")
            
        pg.font.init()
        font = pg.font.SysFont('Impact', 40)
        title_font = pg.font.SysFont('Impact', 55)
        
        in_settings = True
        clock = pg.time.Clock()
        
        selected_index = 0
        menu_items = ['MUSIC & SOUND', 'DIFFICULTY', 'SENSITIVITY', 'BACK']
        
        # Select sound (only plays if sound enabled)
        select_sound = None
        try:
            select_sound = pg.mixer.Sound('assets/sounds/p_open_door.wav')
            select_sound.set_volume(0.4)
        except Exception as e:
            print("Could not load setting select sound:", e)
            
        while in_settings:
            # Events
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    sys.exit()
                elif event.type == pg.KEYDOWN:
                    if event.key == pg.K_UP or event.key == pg.K_w:
                        selected_index = (selected_index - 1) % len(menu_items)
                    elif event.key == pg.K_DOWN or event.key == pg.K_s:
                        selected_index = (selected_index + 1) % len(menu_items)
                    elif event.key == pg.K_RETURN or event.key == pg.K_SPACE:
                        if select_sound and self.sound_enabled:
                            select_sound.play()
                        if selected_index == 0:  # Toggle Sound/Music
                            self.sound_enabled = not self.sound_enabled
                            pg.mixer.music.set_volume(0.15 if self.sound_enabled else 0.0)
                        elif selected_index == 1:  # Toggle Difficulty
                            self.difficulty_hard = not self.difficulty_hard
                        elif selected_index == 3:  # Back
                            in_settings = False
                    elif event.key == pg.K_LEFT or event.key == pg.K_a:
                        if selected_index == 1:  # Toggle Difficulty
                            self.difficulty_hard = not self.difficulty_hard
                        elif selected_index == 2:  # Decrease Sensitivity
                            self.mouse_sensitivity = max(0.01, self.mouse_sensitivity - 0.1)
                            self.mouse_sensitivity = round(self.mouse_sensitivity, 2)
                    elif event.key == pg.K_RIGHT or event.key == pg.K_d:
                        if selected_index == 1:  # Toggle Difficulty
                            self.difficulty_hard = not self.difficulty_hard
                        elif selected_index == 2:  # Increase Sensitivity
                            self.mouse_sensitivity = min(5.0, self.mouse_sensitivity + 0.1)
                            self.mouse_sensitivity = round(self.mouse_sensitivity, 2)
                elif event.type == pg.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_pos = pg.mouse.get_pos()
                        for i, rect in enumerate(item_rects):
                            if rect.collidepoint(mouse_pos):
                                if select_sound and self.sound_enabled:
                                    select_sound.play()
                                if i == 0:  # Toggle Sound
                                    self.sound_enabled = not self.sound_enabled
                                    pg.mixer.music.set_volume(0.15 if self.sound_enabled else 0.0)
                                elif i == 1:  # Toggle Difficulty
                                    self.difficulty_hard = not self.difficulty_hard
                                elif i == 2:  # Click on Sensitivity: Left half decreases, Right half increases
                                    if mouse_pos[0] < rect.centerx:
                                        self.mouse_sensitivity = max(0.01, self.mouse_sensitivity - 0.1)
                                        self.mouse_sensitivity = round(self.mouse_sensitivity, 2)
                                    else:
                                        self.mouse_sensitivity = min(5.0, self.mouse_sensitivity + 0.1)
                                        self.mouse_sensitivity = round(self.mouse_sensitivity, 2)
                                elif i == 3:  # Back
                                    in_settings = False
            
            # Render background
            if bg_image:
                screen.blit(bg_image, (0, 0))
            else:
                screen.fill((20, 20, 20))
                
            # Draw overlay box
            overlay = pg.Surface((600, 360))
            overlay.set_alpha(190)
            overlay.fill((0, 0, 0))
            overlay_rect = overlay.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 100))
            screen.blit(overlay, overlay_rect)
            
            # Draw Settings title
            t_surf = title_font.render("SETTINGS", True, (255, 69, 0))
            t_rect = t_surf.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 - 10))
            screen.blit(t_surf, t_rect)
            
            # Draw menu items
            item_rects = []
            for i, item in enumerate(menu_items):
                color = (255, 215, 0) if i == selected_index else (180, 180, 180)
                
                if i == 0:
                    text_str = f"{item}: {'ON' if self.sound_enabled else 'OFF'}"
                elif i == 1:
                    text_str = f"{item}: {'HARD' if self.difficulty_hard else 'NORMAL'}"
                elif i == 2:
                    sens_percent = int(self.mouse_sensitivity * 100)
                    text_str = f"{item}:   <  {sens_percent}%  >"
                else:
                    text_str = item
                    
                text_surf = font.render(text_str, True, color)
                text_rect = text_surf.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 50 + i * 55))
                screen.blit(text_surf, text_rect)
                item_rects.append(text_rect)
                
                if i == selected_index:
                    indicator_surf = font.render(">", True, (255, 69, 0))
                    ind_rect = indicator_surf.get_rect(right=text_rect.left - 20, centery=text_rect.centery)
                    screen.blit(indicator_surf, ind_rect)
            
            # Highlight hovered item by mouse
            mouse_pos = pg.mouse.get_pos()
            for i, rect in enumerate(item_rects):
                if rect.collidepoint(mouse_pos) and selected_index != i:
                    selected_index = i
                    
            pg.display.flip()
            clock.tick(60)

    def show_how_to_play(self):
        screen = pg.display.set_mode((int(WIN_RES.x), int(WIN_RES.y)))
        pg.display.set_caption("PyStein 3D - How to Play")
        
        bg_image = None
        bg_path = 'screenshot/LaunchPage.jpeg'
        try:
            bg_image = pg.image.load(bg_path)
            bg_image = pg.transform.scale(bg_image, (int(WIN_RES.x), int(WIN_RES.y)))
        except Exception as e:
            print(f"Could not load how to play background: {e}")
            
        pg.font.init()
        title_font = pg.font.SysFont('Impact', 55)
        text_font = pg.font.SysFont('Arial', 24, bold=True)
        back_font = pg.font.SysFont('Impact', 40)
        
        in_help = True
        clock = pg.time.Clock()
        
        # Select sound (only plays if sound enabled)
        select_sound = None
        try:
            select_sound = pg.mixer.Sound('assets/sounds/p_open_door.wav')
            select_sound.set_volume(0.4)
        except Exception as e:
            print("Could not load help select sound:", e)
            
        instructions = [
            "W, A, S, D / W, S, Q, E : Move & Strafe",
            "MOUSE / LEFT, RIGHT ARROWS : Turn Camera",
            "LEFT MOUSE BUTTON : Shoot / Attack",
            "KEY 1 : Equip Knife",
            "KEY 2 : Equip Gun (Cycles between Pistol & Rifle)",
            "KEY F : Interact with Doors",
            "SHIFT KEY : Pause Game",
            "",
            "GOAL: Defeat guards, find the key, and locate",
            "the exit door at the end of the map to escape!"
        ]
        
        back_surf_temp = back_font.render("BACK", True, (180, 180, 180))
        back_rect = back_surf_temp.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 230))
        
        while in_help:
            # Events
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    sys.exit()
                elif event.type == pg.KEYDOWN:
                    if event.key in (pg.K_RETURN, pg.K_SPACE, pg.K_ESCAPE, pg.K_BACKSPACE):
                        if select_sound and self.sound_enabled:
                            select_sound.play()
                        in_help = False
                elif event.type == pg.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_pos = pg.mouse.get_pos()
                        if back_rect.collidepoint(mouse_pos):
                            if select_sound and self.sound_enabled:
                                select_sound.play()
                            in_help = False
            
            # Render background
            if bg_image:
                screen.blit(bg_image, (0, 0))
            else:
                screen.fill((20, 20, 20))
                
            # Draw overlay box
            overlay = pg.Surface((700, 480))
            overlay.set_alpha(205)
            overlay.fill((0, 0, 0))
            overlay_rect = overlay.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 50))
            screen.blit(overlay, overlay_rect)
            
            # Draw Title
            t_surf = title_font.render("HOW TO PLAY", True, (255, 69, 0))
            t_rect = t_surf.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 - 140))
            screen.blit(t_surf, t_rect)
            
            # Draw instructions
            for i, line in enumerate(instructions):
                color = (255, 215, 0) if "GOAL:" in line else (230, 230, 230)
                line_surf = text_font.render(line, True, color)
                line_rect = line_surf.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 - 80 + i * 35))
                screen.blit(line_surf, line_rect)
                
            # Draw Back Option
            mouse_pos = pg.mouse.get_pos()
            back_color = (255, 69, 0) if back_rect.collidepoint(mouse_pos) else (180, 180, 180)
            back_surf = back_font.render("BACK", True, back_color)
            back_rect = back_surf.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 230))
            screen.blit(back_surf, back_rect)
            
            pg.display.flip()
            clock.tick(60)
            
        # Re-set display mode to main menu
        screen = pg.display.set_mode((int(WIN_RES.x), int(WIN_RES.y)))
        pg.display.set_caption("PyStein 3D - Main Menu")

    def show_game_over_screen(self):
        # Create standard 2D window for menu
        screen = pg.display.set_mode((int(WIN_RES.x), int(WIN_RES.y)))
        pg.display.set_caption("PyStein 3D - Game Over")
        
        # Load theme music/death music if mixer is active
        try:
            pg.mixer.music.stop()
        except:
            pass
            
        # Try loading the graveyard image
        bg_image = None
        bg_path = 'screenshot/Screenshot 2026-06-29 at 9.33.58 PM.png'
        try:
            bg_image = pg.image.load(bg_path)
            # Scale to cover the bottom portion of the screen (height 500)
            bg_image = pg.transform.scale(bg_image, (int(WIN_RES.x), 500))
        except Exception as e:
            print(f"Could not load graveyard image: {e}")
            
        # No sound effects when you lose (Game Over screen is completely silent)
        pass
            
        # Fonts
        pg.font.init()
        title_font = pg.font.SysFont('Impact', 55)
        option_font = pg.font.SysFont('Impact', 35)
        
        menu_items = ['RETRY', 'EXIT']
        selected_index = 0
        
        # Pre-calculate rects for collision checks
        item_rects = []
        for i, item in enumerate(menu_items):
            text_surf = option_font.render(item, True, (0, 0, 0))
            text_rect = text_surf.get_rect(center=(WIN_RES.x // 2, 120 + i * 45))
            item_rects.append(text_rect)
            
        # Mouse cursor settings
        pg.mouse.set_visible(True)
        pg.event.set_grab(False)
        
        in_menu = True
        clock = pg.time.Clock()
        
        while in_menu:
            # Events
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    sys.exit()
                elif event.type == pg.KEYDOWN:
                    if event.key == pg.K_UP or event.key == pg.K_w:
                        selected_index = (selected_index - 1) % len(menu_items)
                    elif event.key == pg.K_DOWN or event.key == pg.K_s:
                        selected_index = (selected_index + 1) % len(menu_items)
                    elif event.key == pg.K_RETURN or event.key == pg.K_SPACE:
                        pg.time.wait(200)
                        if selected_index == 0:
                            in_menu = False
                        else:
                            pg.quit()
                            sys.exit()
                elif event.type == pg.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_pos = pg.mouse.get_pos()
                        for i, rect in enumerate(item_rects):
                            if rect.collidepoint(mouse_pos):
                                pg.time.wait(200)
                                if i == 0:
                                    in_menu = False
                                else:
                                    pg.quit()
                                    sys.exit()
                                    
            # Track mouse hover
            mouse_pos = pg.mouse.get_pos()
            for i, rect in enumerate(item_rects):
                if rect.collidepoint(mouse_pos) and selected_index != i:
                    selected_index = i
                        
            # Fill background top margin
            screen.fill((15, 10, 10))
            
            # Draw graveyard image at the bottom
            if bg_image:
                screen.blit(bg_image, (0, 220))
                
            # Draw "YOU LOSE" with drop shadow
            shadow_surf = title_font.render("YOU LOSE", True, (50, 0, 0))
            title_surf = title_font.render("YOU LOSE", True, (220, 20, 20))
            
            shadow_rect = shadow_surf.get_rect(center=(WIN_RES.x // 2 + 3, 50 + 3))
            title_rect = title_surf.get_rect(center=(WIN_RES.x // 2, 50))
            
            screen.blit(shadow_surf, shadow_rect)
            screen.blit(title_surf, title_rect)
            
            # Draw options
            for i, item in enumerate(menu_items):
                color = (255, 215, 0) if i == selected_index else (160, 160, 160)
                text_surf = option_font.render(item, True, color)
                text_rect = text_surf.get_rect(center=(WIN_RES.x // 2, 120 + i * 45))
                screen.blit(text_surf, text_rect)
                
                if i == selected_index:
                    indicator_surf = option_font.render(">", True, (255, 69, 0))
                    ind_rect = indicator_surf.get_rect(right=text_rect.left - 15, centery=text_rect.centery)
                    screen.blit(indicator_surf, ind_rect)
                    
            pg.display.flip()
            clock.tick(60)
            
        # Re-initialize OpenGL context for the retry
        pg.display.quit()
        pg.display.init()
        
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MAJOR_VERSION, MAJOR_VERSION)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MINOR_VERSION, MINOR_VERSION)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_PROFILE_MASK, pg.GL_CONTEXT_PROFILE_CORE)
        pg.display.gl_set_attribute(pg.GL_DEPTH_SIZE, DEPTH_SIZE)

        pg.display.set_mode(WIN_RES, flags=pg.OPENGL | pg.DOUBLEBUF)
        self.ctx = mgl.create_context()
        self.ctx.enable(flags=mgl.DEPTH_TEST | mgl.BLEND)
        self.ctx.gc_mode = 'auto'
        
        # Reset and recreate engine
        self.engine = Engine(self, num_level=self.engine.player_attribs.num_level)
        
        # Restart Pygame event timers
        pg.time.set_timer(self.anim_event, SYNC_PULSE)
        pg.time.set_timer(self.sound_event, 750)
        
        pg.event.set_grab(True)
        pg.mouse.set_visible(False)
        pg.mouse.set_pos(int(WIN_RES.x // 2), int(WIN_RES.y // 2))

    def show_pause_menu(self):
        # 1. Save state
        saved_state = self.engine.save_state()
        
        # 2. Exit OpenGL and enter 2D mode
        pg.display.quit()
        pg.display.init()
        screen = pg.display.set_mode((int(WIN_RES.x), int(WIN_RES.y)))
        pg.display.set_caption("PyStein 3D - Paused")
        
        # Try loading the screenshot background
        bg_image = None
        bg_path = 'screenshot/LaunchPage.jpeg'
        try:
            bg_image = pg.image.load(bg_path)
            bg_image = pg.transform.scale(bg_image, (int(WIN_RES.x), int(WIN_RES.y)))
        except Exception as e:
            print(f"Could not load pause background: {e}")
            
        pg.font.init()
        font = pg.font.SysFont('Impact', 40)
        title_font = pg.font.SysFont('Impact', 55)
        
        in_pause = True
        clock = pg.time.Clock()
        
        selected_index = 0
        menu_items = ['RESUME', 'SETTINGS', 'EXIT']
        
        # Select sound (only plays if sound enabled)
        select_sound = None
        try:
            select_sound = pg.mixer.Sound('assets/sounds/p_open_door.wav')
            select_sound.set_volume(0.4)
        except Exception as e:
            print("Could not load pause select sound:", e)
            
        while in_pause:
            # Events
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    sys.exit()
                elif event.type == pg.KEYDOWN:
                    if event.key == pg.K_UP or event.key == pg.K_w:
                        selected_index = (selected_index - 1) % len(menu_items)
                    elif event.key == pg.K_DOWN or event.key == pg.K_s:
                        selected_index = (selected_index + 1) % len(menu_items)
                    elif event.key == pg.K_RETURN or event.key == pg.K_SPACE:
                        if select_sound and self.sound_enabled:
                            select_sound.play()
                        if selected_index == 0:  # Resume
                            in_pause = False
                        elif selected_index == 1:  # Settings
                            self.show_settings_menu()
                            # Restore mouse/event state for pause menu
                            pg.mouse.set_visible(True)
                            pg.event.set_grab(False)
                        elif selected_index == 2:  # Exit
                            pg.quit()
                            sys.exit()
                elif event.type == pg.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_pos = pg.mouse.get_pos()
                        for i, rect in enumerate(item_rects):
                            if rect.collidepoint(mouse_pos):
                                if select_sound and self.sound_enabled:
                                    select_sound.play()
                                if i == 0:  # Resume
                                    in_pause = False
                                elif i == 1:  # Settings
                                    self.show_settings_menu()
                                    pg.mouse.set_visible(True)
                                    pg.event.set_grab(False)
                                elif i == 2:  # Exit
                                    pg.quit()
                                    sys.exit()
                                    
            # Render background
            if bg_image:
                screen.blit(bg_image, (0, 0))
            else:
                screen.fill((20, 20, 20))
                
            # Draw overlay box
            overlay = pg.Surface((400, 240))
            overlay.set_alpha(190)
            overlay.fill((0, 0, 0))
            overlay_rect = overlay.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 100))
            screen.blit(overlay, overlay_rect)
            
            # Draw Paused title
            t_surf = title_font.render("GAME PAUSED", True, (255, 69, 0))
            t_rect = t_surf.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 - 10))
            screen.blit(t_surf, t_rect)
            
            # Draw menu items
            item_rects = []
            for i, item in enumerate(menu_items):
                color = (255, 215, 0) if i == selected_index else (180, 180, 180)
                text_surf = font.render(item, True, color)
                text_rect = text_surf.get_rect(center=(WIN_RES.x // 2, WIN_RES.y // 2 + 80 + i * 65))
                screen.blit(text_surf, text_rect)
                item_rects.append(text_rect)
                
                if i == selected_index:
                    indicator_surf = font.render(">", True, (255, 69, 0))
                    ind_rect = indicator_surf.get_rect(right=text_rect.left - 20, centery=text_rect.centery)
                    screen.blit(indicator_surf, ind_rect)
            
            # Highlight hovered item by mouse
            mouse_pos = pg.mouse.get_pos()
            for i, rect in enumerate(item_rects):
                if rect.collidepoint(mouse_pos) and selected_index != i:
                    selected_index = i
                    
            pg.display.flip()
            clock.tick(60)
            
        # 3. Transition back to OpenGL and rebuild/restore the engine
        pg.display.quit()
        pg.display.init()
        
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MAJOR_VERSION, MAJOR_VERSION)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MINOR_VERSION, MINOR_VERSION)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_PROFILE_MASK, pg.GL_CONTEXT_PROFILE_CORE)
        pg.display.gl_set_attribute(pg.GL_DEPTH_SIZE, DEPTH_SIZE)

        pg.display.set_mode(WIN_RES, flags=pg.OPENGL | pg.DOUBLEBUF)
        self.ctx = mgl.create_context()
        self.ctx.enable(flags=mgl.DEPTH_TEST | mgl.BLEND)
        self.ctx.gc_mode = 'auto'
        
        pg.mouse.set_visible(False)
        pg.event.set_grab(True)
        pg.mouse.set_pos(int(WIN_RES.x // 2), int(WIN_RES.y // 2))
        
        # Instantiate new engine and restore
        self.engine = Engine(self, num_level=saved_state['player_attribs_num_level'])
        self.engine.restore_state(saved_state)
        
        # Restart Pygame event timers
        pg.time.set_timer(self.anim_event, SYNC_PULSE)
        pg.time.set_timer(self.sound_event, 750)


if __name__ == '__main__':
    game = Game()
    game.run()
