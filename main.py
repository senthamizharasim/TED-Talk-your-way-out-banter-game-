import random
import sys
import pygame
from constants import (
    BG_COLOR,
    COLOR_DANGER,
    COLOR_SAFE,
    FPS,
    HEIGHT,
    TEXT_PRIMARY,
    TEXT_SUCCESS,
    TURN_TIME_LIMIT,
    WIDTH,
)
from engine.encounter import Encounter
from engine.save_manager import SaveManager
from engine.sound_fx import SoundFX
from ui.choice_menu import ChoiceMenu
from ui.dialogue_box import DialogueBox
from ui.meter_bar import MeterBar
from ui.portrait_box import PortraitBox
from ui.select_menu import EPISODES, SelectMenu
from ui.title_screen import TitleScreen


def load_encounter(
    filepath: str,
    dialogue_box: DialogueBox,
    portrait_box: PortraitBox,
    choice_menu: ChoiceMenu,
) -> Encounter:
    encounter = Encounter.from_json(filepath)
    node = encounter.current_node
    dialogue_box.set_dialogue(encounter.opponent_name, node["line"], mood=node["speaker_mood"])
    portrait_box.set_state(encounter.portrait_prefix, node["speaker_mood"])
    choice_menu.set_choices(node.get("choices", []))
    return encounter


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    canvas = pygame.Surface((WIDTH, HEIGHT))
    pygame.display.set_caption("Ted: Talk Your Way Out of Trouble")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("arial", 20)
    title_font = pygame.font.SysFont("arial", 25, bold=True)
    menu_title_font = pygame.font.SysFont("arial", 32, bold=True)
    hero_font = pygame.font.SysFont("arial", 54, bold=True)
    badge_font = pygame.font.SysFont("arial", 13, bold=True)

    sfx = SoundFX()
    save_manager = SaveManager()
    title_screen = TitleScreen(hero_font, menu_title_font, font, badge_font)
    select_menu = SelectMenu(menu_title_font, title_font, font, badge_font)

    anger_bar = MeterBar(x=50, y=55, width=320, height=22, max_val=100.0, reverse_colors=False)
    timer_bar = MeterBar(x=50, y=275, width=860, height=14, max_val=TURN_TIME_LIMIT, reverse_colors=True)
    portrait_box = PortraitBox(x=50, y=100, size=155, label_font=badge_font)
    dialogue_box = DialogueBox(x=220, y=100, width=690, height=155, font=font, speaker_font=title_font)
    choice_menu = ChoiceMenu(x=50, y=310, width=860, font=font, tag_font=badge_font)

    state = "TITLE"
    current_file = ""
    encounter: Encounter | None = None
    time_left = TURN_TIME_LIMIT
    feedback_text = ""
    victory_banner = ""
    shake_timer = 0.0
    shake_intensity = 0

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if state == "TITLE":
                if title_screen.handle_event(event):
                    sfx.play("good")
                    state = "MENU"
                continue

            if state == "MENU":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    state = "TITLE"
                    continue
                chosen_file = select_menu.handle_event(event)
                if chosen_file is not None:
                    current_file = chosen_file
                    encounter = load_encounter(current_file, dialogue_box, portrait_box, choice_menu)
                    time_left = TURN_TIME_LIMIT
                    sfx.play("good")
                    state = "PLAYER_TURN"
                continue

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                state = "MENU"
                continue

            if encounter is None:
                continue

            if state in ("VICTORY", "GAME_OVER"):
                if (event.type == pygame.KEYDOWN and event.key == pygame.K_r) or (
                    event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                ):
                    encounter = load_encounter(current_file, dialogue_box, portrait_box, choice_menu)
                    time_left = TURN_TIME_LIMIT
                    state = "PLAYER_TURN"
                continue

            advance_pressed = (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE) or (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and dialogue_box.rect.collidepoint(event.pos)
            )

            if not dialogue_box.is_finished and advance_pressed:
                dialogue_box.skip()
                continue

            if state == "PLAYER_TURN":
                picked = choice_menu.handle_event(event)
                if picked is not None:
                    choices = encounter.current_node.get("choices", [])
                    base_delta = choices[picked]["base_anger_delta"]
                    quick_bonus = -5 if time_left > 5.0 and base_delta < 0 else 0

                    delta, reaction, reaction_mood, callout = encounter.apply_choice(picked, quick_bonus)
                    dialogue_box.set_dialogue(encounter.opponent_name, reaction, mood=reaction_mood)
                    portrait_box.set_state(encounter.portrait_prefix, reaction_mood)

                    if delta > 0:
                        sfx.play("bad")
                        shake_timer = 0.35
                        shake_intensity = 10 if delta >= 20 else 6
                    else:
                        sfx.play("good")

                    speed_tag = " [QUICK-WITTED -5]" if quick_bonus < 0 else ""
                    feedback_text = f"{callout}Anger {delta:+d}{speed_tag} | Press SPACE or click dialogue"
                    state = "RESULT"

            elif state == "RESULT" and advance_pressed:
                if encounter.status != "ONGOING":
                    state = encounter.status
                    if state == "VICTORY":
                        sfx.play("win")
                        is_best = save_manager.record_victory(encounter.encounter_id, encounter.anger)
                        record_note = " (NEW BEST SCORE!)" if is_best else ""
                        victory_banner = f"YOU TALKED YOUR WAY OUT!{record_note} Press R to replay or ESC for menu."
                    else:
                        sfx.play("bad")
                else:
                    node = encounter.current_node
                    dialogue_box.set_dialogue(encounter.opponent_name, node["line"], mood=node["speaker_mood"])
                    portrait_box.set_state(encounter.portrait_prefix, node["speaker_mood"])
                    choice_menu.set_choices(node.get("choices", []))
                    time_left = TURN_TIME_LIMIT
                    state = "PLAYER_TURN"

        if state not in ("TITLE", "MENU") and encounter is not None:
            prev_chars = int(dialogue_box.visible_chars)
            dialogue_box.update(dt)
            curr_chars = int(dialogue_box.visible_chars)
            if curr_chars > prev_chars and curr_chars % 3 == 0:
                sfx.play("blip")

            if shake_timer > 0:
                shake_timer = max(0.0, shake_timer - dt)

            if state == "PLAYER_TURN" and dialogue_box.is_finished:
                time_left -= dt
                if time_left <= 0:
                    time_left = 0.0
                    delta, reaction, reaction_mood, callout = encounter.apply_timeout()
                    dialogue_box.set_dialogue(encounter.opponent_name, reaction, mood=reaction_mood)
                    portrait_box.set_state(encounter.portrait_prefix, reaction_mood)
                    sfx.play("bad")
                    shake_timer = 0.35
                    shake_intensity = 8
                    feedback_text = f"{callout}Anger {delta:+d} | Press SPACE or click dialogue"
                    state = "RESULT"

            anger_bar.update(encounter.anger)
            timer_bar.update(time_left)

        canvas.fill(BG_COLOR)

        if state == "TITLE":
            title_screen.draw(canvas, save_manager.cleared_count(), len(EPISODES))
        elif state == "MENU":
            select_menu.draw(canvas, save_manager.data)
        elif encounter is not None:
            header = f"{encounter.opponent_name}'s Anger: {encounter.anger}/{encounter.max_anger}"
            canvas.blit(title_font.render(header, True, TEXT_PRIMARY), (50, 18))
            esc_hint = badge_font.render("[ESC] Episode Select", True, (165, 175, 195))
            canvas.blit(esc_hint, (WIDTH - esc_hint.get_width() - 50, 24))

            anger_bar.draw(canvas)
            portrait_box.draw(canvas)
            dialogue_box.draw(canvas)
            timer_bar.draw(canvas)

            if state == "PLAYER_TURN":
                choice_menu.draw(canvas)
            elif state == "RESULT":
                canvas.blit(font.render(feedback_text, True, TEXT_SUCCESS), (50, 335))
            elif state == "VICTORY":
                canvas.blit(title_font.render(victory_banner, True, COLOR_SAFE), (50, 335))
            elif state == "GAME_OVER":
                msg = "BUSTED! You got caught red-handed. Press R to retry or ESC for menu."
                canvas.blit(title_font.render(msg, True, COLOR_DANGER), (50, 335))

        offset_x = random.randint(-shake_intensity, shake_intensity) if shake_timer > 0 else 0
        offset_y = random.randint(-shake_intensity, shake_intensity) if shake_timer > 0 else 0
        screen.fill(BG_COLOR)
        screen.blit(canvas, (offset_x, offset_y))
        pygame.display.flip()


if __name__ == "__main__":
    main()