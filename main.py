import tkinter as tk
import tkinter.messagebox
from time import sleep
from random import choice
from PIL import ImageTk, Image

from settings import *

# NOTE: Define which players are AI-controlled.
# we keep the human as Green (flag 0) and make Red/Yellow/Blue (1,2,3) act automatically.
AI_PLAYER_FLAGS = {1, 2, 3}
AI_MOVE_DELAY_MS = 400  # small delay so UI updates remain visible

# NOTE Assign AI types to each non-human player.
# flag meanings in this codebase (based on colors list order): 0=Green, 1=Red, 2=Blue, 3=Yellow
# NOTE : We'll use Red=random, Blue=heuristic, Yellow=utility to match your 3 agent types.
AI_RANDOM = "random"
AI_HEURISTIC = "heuristic"
# Utility AI will be implemented; keep placeholder for now.
AI_UTILITY = "utility"

AI_AGENT_BY_FLAG = {
    1: AI_RANDOM,     # Red (random/reflex agent)
    2: AI_HEURISTIC,  # Blue (heuristic-based agent)
    3: AI_UTILITY,    # Yellow (utility-based agent)  # NOTE 
}

from board import *


class Coin:

    def __init__(self, master, x, y, color, path_list, flag):
        self.canvas = master
        self.curr_x = x
        self.curr_y = y
        self.home_x = x
        self.home_y = y
        self.color = color
        self.curr_index = -1
        self.coin = ImageTk.PhotoImage(Image.open('./assets/{}.png'.format(color)))
        self.img =  self.canvas.create_image(x, y, anchor=tk.NW, image=self.coin)
        self.canvas.tag_bind(self.img, '<1>', self.moveCoin)
        self.disable = True
        self.path_list = path_list
        self.flag = flag
        self.win = 0
        self.pad_x = 0

    def moveCoin(self, event):

        if self.disable:
            return

        roll = Dice.roll
        if len(roll) == 0:
            return
        # NOTE: Allow moving on a 6. The extra roll is handled after the move

        if len(roll) != 0 :
            n = len(self.path_list)
            max_moves = n - self.curr_index - 1
            if max_moves < roll[0]:
                return

        check = (False, 0, 0)
        congrats = False
        if self.is_at_home():
            if roll[0] == 6:  # NOTE: single-roll model
                check = self.can_attack(0)
                self.canvas.coords(self.img, self.path_list[0][0] + 4 + self.pad_x, self.path_list[0][1] + 4)
                self.curr_x = self.path_list[0][0]
                self.curr_y = self.path_list[0][1]
                self.curr_index = 0
                Dice.roll = []  # NOTE (changed): consume the roll after leaving home
        else:
            check = self.can_attack(self.curr_index + roll[0])
            for i in range(roll[0] - 1):
                self.curr_index += 1
                self.canvas.coords(self.img, self.path_list[self.curr_index][0] + 4, self.path_list[self.curr_index][1] + 4)
                self.curr_x = self.path_list[self.curr_index][0]
                self.curr_y = self.path_list[self.curr_index][1]
                self.canvas.update()
                sleep(0.05)

            self.curr_index += 1
            self.canvas.coords(self.img, self.path_list[self.curr_index][0] + 4 + self.pad_x, self.path_list[self.curr_index][1] + 4)
            self.curr_x = self.path_list[self.curr_index][0]
            self.curr_y = self.path_list[self.curr_index][1]
            if check[0]:
                colors[check[1]][check[2]].goto_home()

            self.canvas.update()
            sleep(0.05)
            Dice.roll = []  # NOTE: consume the roll after moving
            if self.curr_index == len(self.path_list) - 1:
                self.win = 1
                tkinter.messagebox.showinfo('INFO','!! Congratulations !!\nPlease Roll Dice Again')
                congrats = self.congratulations()

            if check[0]:
                tkinter.messagebox.showinfo('INFO','You killed another coin! Now you get another chance.\nPlease Roll Dice Again')
                congrats = self.congratulations()

        if self.is_player_won():
            tkinter.messagebox.showinfo('INFO','{} Wins'.format(self.color.title()))
            position.append(self.player.title())
            Dice.roll = []
            Dice.set(self.flag)

        if self.is_gameover():
            root.quit()
        
        if not check[0] and not congrats:
            if len(Dice.roll):
                Dice.check_move_possibility()
            self.next_turn()

    def congratulations(self):
        Dice.update_state()
        Dice.set(self.flag - 1)

        return True

    def change_state(self, flag):
        if flag == self.flag:
            self.disable = False
        else:
            self.disable = True

    def is_at_home(self):
        return self.curr_x == self.home_x and self.curr_y == self.home_y

    def check_home(self):
        count = 0
        for goti in colors[self.flag]:
            if goti.is_at_home():
                count += 1

        return count

    def is_player_won(self):
        reached = 0
        for goti in colors[self.flag]:
            if goti.win:
                reached += 1

        return reached is 4

    def is_gameover(self):
        color_reached = 0

        for i in range(4):
            game = 0
            for color in colors[i]:
                if color.win:
                    game += 1
            if game is 4:
                color_reached += 1

        if color_reached is 3:
            tkinter.messagebox.showinfo('Game Over', '\n\n1. {}\n\n2. {}\n\n3. {}'.format(*position))
        else:
            return False
        return True

    def can_attack(self, idx):
        max_pad = 0
        count_a = 0
        x = self.path_list[idx][0]
        y = self.path_list[idx][1]
        for i in range(4):
            for j in range(4):
                if colors[i][j].curr_x == x and colors[i][j].curr_y == y:
                        if colors[i][j].pad_x > max_pad:
                            max_pad = colors[i][j].pad_x
                        count_a += 1

        if not self.path_list[idx][2]:
            for i in range(4):
                count = 0
                jdx = 0
                for j in range(4):
                    if (colors[i][j].curr_x == x and colors[i][j].curr_y == y 
                        and colors[i][j].color != self.color):
                        count += 1
                        jdx = j
                        
                if count is not 0 and count is not 2:
                    self.pad_x = max_pad + 4
                    return (True, i, jdx)

        if count_a is not 0:
            self.pad_x = max_pad + 4
        else:
            self.pad_x = 0
        return (False, 0, 0)

    def goto_home(self):
        self.canvas.coords(self.img, self.home_x, self.home_y)
        self.curr_x = self.home_x
        self.curr_y = self.home_y
        self.curr_index = -1

    def next_turn(self):
        # NOTE: Turn logic now respects the Ludo rule:
        # - If you rolled a 6, you get an extra roll.
        # - If you roll 6 three times in a row, your turn is forfeited (handled in Dice.start).
        if len(Dice.roll) == 0:
            if Dice.extra_turn:
                # Same player continues; keep pieces enabled.
                return
            Dice.set(self.flag)

    def set_playername(self, player):
        self.player = player


class Dice:

    chance = 0
    roll = []  # NOTE: single-roll model; either [] or [1..6]
    append_state = False  # kept for compatibility (unused in new logic)
    # NOTE: track consecutive sixes for the CURRENT player's turn
    six_streak = 0
    # NOTE: whether the current player earned an extra roll (last roll was 6)
    extra_turn = False

    @classmethod
    def rolling(cls):
        # NOTE: Always roll exactly ONE die value.
        temp = choice(range(1, 7))
        cls.roll = [temp]

        dice = {
            1: 'de1.png',
            2: 'de2.png',
            3: 'de3.png',
            4: 'de4.png',
            5: 'de5.png',
            6: 'de6.png',
        }.get(cls.roll[-1], None)

        img = ImageTk.PhotoImage(Image.open('./assets/{}'.format(dice)))
        image_label = tk.Label(ludo.get_frame(), width=100, height=100, image=img, bg=Color.CYAN)
        image_label.image = img
        image_label.place(x=250, y=300)

        roll_label = tk.Label(
            ludo.get_frame(),
            text='{}'.format(' | '.join([str(x) for x in cls.roll])),
            font=(None, 20),
            width=30,
            height=3,
            borderwidth=3,
            relief=tk.RAISED
        )
        roll_label.place(x=100, y=200)

    @classmethod
    def start(cls):
        # NOTE: Enforce Ludo dice rules:
        # 1) A roll of 6 grants an extra roll (after the move).
        # 2) Three consecutive 6s forfeits the turn immediately.
        # 3) Prevent rolling again before making a move (if a roll is already pending).
        if len(cls.roll) != 0:
            return  # already rolled; player must move a coin first

        Dice.rolling()
        last = cls.roll[0]

        if last == 6:
            cls.six_streak += 1
            cls.extra_turn = True
            if cls.six_streak >= 3:
                # Forfeit turn
                cls.roll = []
                cls.six_streak = 0
                cls.extra_turn = False
                tkinter.messagebox.showinfo('INFO', 'Rolled 6 three times in a row. Turn forfeited!')
                Dice.update_panel()
                return
        else:
            cls.six_streak = 0
            cls.extra_turn = False

        Dice.check_move_possibility()

        # NOTEStep 3): If it's an AI player's turn, automatically select and move a legal coin
        # after the roll is shown. This is what lets AIs bring a coin out on their first 6.
        if cls.chance in AI_PLAYER_FLAGS and len(cls.roll) != 0:
            root.after(AI_MOVE_DELAY_MS, ai_take_action)

    @classmethod
    def update_panel(cls):
        root.update()
        sleep(0.5)
        Dice.set(cls.chance)
        cls.roll = []

    @classmethod
    def set(cls, flag):
        # NOTE: when we advance to the next player, reset streak/extra-turn flags
        cls.six_streak = 0
        cls.extra_turn = False
        flag += 1
        cls.chance = flag
        if flag == 4:
            cls.chance = flag = 0
        if colors[cls.chance][0].is_player_won():
            Dice.set(cls.chance)
        else:
            for i in range(4):
                for j in range(4):
                    colors[i][j].change_state(flag)

            next_label = tk.Label(ludo.get_frame(), text='{} turn'.format(turn[flag]), font=(None, 20), width=30, height=3,
                            borderwidth=3, relief=tk.SUNKEN)
            next_label.place(x=100, y=100)

            # NOTE : Disable manual ROLL button during AI turns.
            try:
                if cls.chance in AI_PLAYER_FLAGS:
                    button.config(state=tk.DISABLED)
                else:
                    button.config(state=tk.NORMAL)
            except Exception:
                pass

            roll_label = tk.Label(ludo.get_frame(), text='ROLL PLEASE', font=(None, 20), width=30, height=3, borderwidth=3, relief=tk.RAISED)
            roll_label.place(x=100, y=200)

            img = ImageTk.PhotoImage(Image.open('./assets/trans.png'))
            image_label = tk.Label(ludo.get_frame(), width=100, height=100, image=img, bg=Color.CYAN)
            image_label.image = img
            image_label.place(x=250, y=300)

            # NOTE : Auto-roll for AI-controlled players.
            if cls.chance in AI_PLAYER_FLAGS:
                root.after(AI_MOVE_DELAY_MS, cls.start)

    @classmethod
    def remove(cls):
        Dice.roll.pop(0)

    @classmethod
    def remove_by_index(cls, ex):
        del cls.roll[cls.roll.index(ex)]

    @classmethod
    def update_state(cls):
        cls.append_state = True

    @classmethod
    def check_move_possibility(cls):
        check_1 = 0
        check_2 = 0
        for goti in colors[cls.chance]:
            if goti.is_at_home():
                check_1 += 1
            else:
                max_moves = len(goti.path_list) - goti.curr_index - 1
                if max_moves < cls.roll[0]:
                    check_2 += 1

        if 6 not in cls.roll:
            if check_1 is 4 or check_1 + check_2 is 4:
                Dice.update_panel()
        else:
            if check_2 is 4:
                Dice.update_panel()


def align(x, y, color, path_list, flag):
    container = []
    for i in range(2):
        test = Coin(ludo.get_canvas(), x, y + i*2*Board.SQUARE_SIZE, color=color, path_list=path_list, flag=flag)
        container.append(test)
    for i in range(2):
        test = Coin(ludo.get_canvas(), x + 2*Board.SQUARE_SIZE, y + i*2*Board.SQUARE_SIZE, color=color, path_list=path_list, flag=flag)
        container.append(test)

    return container

def startgame():
    """Start the game without requiring nickname entry.

    NOTE (added): We keep the original UI/game flow, but remove the blocking
    nickname prompt step. If entry widgets exist (legacy path), we still
    respect them; otherwise we use the default `turn` list defined in code.
    """
    # NOTE: Only read from entry boxes if they exist (legacy support).
    if 'players' in globals() and len(players) == 4:
        for i in range(4):
            try:
                if players[i].get():
                    turn[i] = players[i].get()
            except Exception:
                pass

    # Keep coin ownership labels (if used elsewhere in UI/logic).
    for i in range(4):
        for j in range(4):
            colors[i][j].set_playername(turn[i])

    start_label = tk.Label(
        ludo.get_frame(),
        text="! START ! Let's Begin with {}".format(turn[0]),
        font=(None, 20),
        width=30,
        height=3,
        borderwidth=3,
        relief=tk.SUNKEN
    )
    start_label.place(x=100, y=100)

    # NOTE If the legacy nickname dialog exists, close it.
    if 'top' in globals():
        try:
            top.destroy()
        except Exception:
            pass

def create_enterpage():

    enter_label = tk.Label(top, text='Enter Your Nickname!', font=(None, 20), width=30, height=3,
                            borderwidth=3, relief=tk.RAISED)
    enter_label.place(x=20, y=20)

    enter_button = tk.Button(top, text='Enter', command=startgame, width=15, height=2)
    enter_button.place(x=230, y=500)

    for i in range(2):
        temp = tk.Entry(top, width=15)
        temp.place(x=87, y=220 + i*180)
        players.append(temp)

    for i in range(2):
        temp = tk.Entry(top, width=15)
        temp.place(x=387, y=400 - i*180)
        players.append(temp)

    global greenimg, redimg, blueimg, yellowimg

    greenimg = ImageTk.PhotoImage(Image.open('./assets/green2.png'))
    green_label = tk.Label(top, image=greenimg)
    green_label.place(x=107, y=130)

    redimg = ImageTk.PhotoImage(Image.open('./assets/red2.png'))
    red_label = tk.Label(top, image=redimg)
    red_label.place(x=107, y=310)

    blueimg = ImageTk.PhotoImage(Image.open('./assets/blue2.png'))
    blue_label = tk.Label(top, image=blueimg)
    blue_label.place(x=407, y=310)

    yellowimg = ImageTk.PhotoImage(Image.open('./assets/yellow2.png'))
    yellow_label = tk.Label(top, image=yellowimg)
    yellow_label.place(x=407, y=130)

def on_closing():
    if tkinter.messagebox.askokcancel("Quit", "Do you want to quit the game? If you want to continue the game, press Enter in the Nickname window"):
        top.destroy()
        root.destroy()

def on_closingroot():
    if tkinter.messagebox.askokcancel("Quit", "Do you want to quit the game?"):
        root.destroy() 


players = []
root = tk.Tk()
width = root.winfo_screenwidth()
height = root.winfo_screenheight()
root.geometry('{}x{}'.format(width, height))
root.title('Ludo')

ludo = LudoBoard(root)
ludo.create()

turn = ['Human Player', 'Random Agent', 'Heuristic Agent', 'Utility Agent']  # NOTE (added): display names for demo/report

# NOTE: Legend box mapping colors to agent types (UI-only; does not change game logic)
legend = tk.LabelFrame(ludo.get_frame(), text="Legend", bg=Color.CYAN, font=(None, 14))
legend.place(x=40, y=20)

tk.Label(legend, text="Green  → Human Player", bg=Color.CYAN, anchor="w", font=(None, 12)).pack(fill="x", padx=10, pady=2)
tk.Label(legend, text="Red    → Random Agent", bg=Color.CYAN, anchor="w", font=(None, 12)).pack(fill="x", padx=10, pady=2)
tk.Label(legend, text="Blue   → Heuristic Agent", bg=Color.CYAN, anchor="w", font=(None, 12)).pack(fill="x", padx=10, pady=2)
tk.Label(legend, text="Yellow → Utility Agent", bg=Color.CYAN, anchor="w", font=(None, 12)).pack(fill="x", padx=10, pady=2)

# NOTE : Pick a legal coin for the current AI player and move it.

# NOTE : Move evaluation helpers for heuristic agent.
def _square_has_opponent(flag: int, x: int, y: int):
    """Return True if there is at least one opponent coin on (x,y)."""
    for i in range(4):
        if i == flag:
            continue
        for c in colors[i]:
            if c.curr_x == x and c.curr_y == y and not c.is_at_home():
                return True
    return False

def _count_opponents_on_square(flag: int, x: int, y: int):
    cnt = 0
    for i in range(4):
        if i == flag:
            continue
        for c in colors[i]:
            if c.curr_x == x and c.curr_y == y and not c.is_at_home():
                cnt += 1
    return cnt

def _would_capture(coin, target_idx: int) -> bool:
    """Approximate capture check without mutating game state."""
    x, y, is_safe = coin.path_list[target_idx]
    if is_safe:
        return False
    # In original can_attack(): capture happens when there is exactly 1 opponent on that square
    # (and not a protected stack). We'll follow that behavior.
    return _count_opponents_on_square(coin.flag, x, y) == 1

def _heuristic_score(coin, roll: int) -> float:
    """Heuristic: prefer captures, leaving home, and progress."""
    if coin.is_at_home():
        if roll != 6:
            return -1e9  # illegal
        target_idx = 0
        base = 50.0  # leaving home is valuable early
    else:
        target_idx = coin.curr_index + roll
        base = 0.0

    # Progress reward
    base += 1.5 * roll

    # Captures are high value
    if _would_capture(coin, target_idx):
        base += 100.0

    # Prefer landing on safe squares
    if coin.path_list[target_idx][2]:
        base += 10.0

    # Slight preference for moving coins that are already out
    if not coin.is_at_home():
        base += 2.0

    return base


# NOTE : Utility-based evaluation helpers.
def _coord_to_indices(path_list):
    """Build a mapping from (x,y) -> list of indices in a path_list."""
    m = {}
    for idx, (x, y, _safe) in enumerate(path_list):
        m.setdefault((x, y), []).append(idx)
    return m

# Precompute coordinate->indices maps for each player's path list (cheap and helps utility evaluation)
_PATH_INDEX_MAPS = None

def _init_path_maps_once():
    global _PATH_INDEX_MAPS
    if _PATH_INDEX_MAPS is not None:
        return
    _PATH_INDEX_MAPS = []
    for plist in [path.green_path, path.red_path, path.blue_path, path.yellow_path]:
        _PATH_INDEX_MAPS.append(_coord_to_indices(plist))

def _risk_of_capture(flag: int, target_idx: int) -> float:
    """Estimate risk that an opponent can capture the target square next turn.

    We approximate by checking whether any opponent token could reach the same (x,y)
    in 1..6 steps on their next roll (ignoring their own constraints like needing a 6 to leave home).
    Safe squares are treated as zero risk (captures don't apply there in this codebase).
    """  # NOTE (Step 5)
    _init_path_maps_once()

    my_coin_example = None  # only used to read coords/safe from my path list
    # use any coin to access the player's path_list safely
    # (colors[flag] is guaranteed to exist at runtime)
    my_path = colors[flag][0].path_list
    x, y, safe = my_path[target_idx]
    if safe:
        return 0.0

    risk = 0.0
    for opp_flag in range(4):
        if opp_flag == flag:
            continue
        for opp_coin in colors[opp_flag]:
            if opp_coin.disable or opp_coin.is_at_home():
                continue
            opp_path = opp_coin.path_list
            idx_map = _PATH_INDEX_MAPS[opp_flag]
            hits = idx_map.get((x, y), [])
            for hit_idx in hits:
                dist = hit_idx - opp_coin.curr_index
                if 1 <= dist <= 6:
                    # each threat adds some risk; multiple threats accumulate
                    risk += 1.0
                    break
    return risk

def _utility_score(coin, roll: int) -> float:
    """Utility score: reward progress/captures/safety, penalize capture risk."""  # NOTE (added - Step 5)
    # illegal moves get very low utility
    if coin.is_at_home() and roll != 6:
        return -1e9

    if coin.is_at_home():
        target_idx = 0
    else:
        target_idx = coin.curr_index + roll

    path_list = coin.path_list
    n = len(path_list)

    # Base utility: progress toward finish
    util = 2.0 * roll

    # Big reward for finishing
    if target_idx == n - 1:
        util += 500.0

    # Reward captures
    if _would_capture(coin, target_idx):
        util += 150.0

    # Reward safe squares
    if path_list[target_idx][2]:
        util += 20.0

    # Mild reward for leaving home (important early)
    if coin.is_at_home() and roll == 6:
        util += 60.0

    # Penalize being capturable next turn (risk model)
    risk = _risk_of_capture(coin.flag, target_idx)
    util -= 40.0 * risk

    return util

def ai_pick_legal_coin(flag: int):
    """Pick a legal coin for the current AI player."""  # NOTE (Step 4)
    if len(Dice.roll) == 0:
        return None
    r = Dice.roll[0]

    candidates = []
    for c in colors[flag]:
        if c.disable:
            continue
        if c.is_at_home():
            if r == 6:
                candidates.append(c)
        else:
            n = len(c.path_list)
            max_moves = n - c.curr_index - 1
            if max_moves >= r:
                candidates.append(c)

    if not candidates:
        return None

    agent = AI_AGENT_BY_FLAG.get(flag, AI_RANDOM)  # NOTE (Step 4)

    if agent == AI_HEURISTIC:
        # Choose the move with the highest heuristic score
        best = max(candidates, key=lambda c: _heuristic_score(c, r))
        return best

    if agent == AI_UTILITY:  # NOTE (added - Step 5)
        # Choose the move with the highest utility score (risk-aware).
        best = max(candidates, key=lambda c: _utility_score(c, r))
        return best


    # Default: random (reflex) agent
    return choice(candidates)



def ai_take_action():
    """Called after the dice is rolled for an AI player."""  # NOTE (Step 3)
    flag = Dice.chance
    if flag not in AI_PLAYER_FLAGS:
        return

    coin = ai_pick_legal_coin(flag)
    if coin is None:
        # No legal move; advance turn using existing logic
        Dice.update_panel()
        return

    # Programmatically move the coin (same handler as a human click)
    coin.moveCoin(None)

    # If the AI earned an extra roll (rolled a 6), roll again automatically.
    if Dice.extra_turn and len(Dice.roll) == 0 and Dice.chance in AI_PLAYER_FLAGS:
        root.after(AI_MOVE_DELAY_MS, Dice.start)

position = []
colors = []
colors.append(align(2.1*Board.SQUARE_SIZE, 2.1*Board.SQUARE_SIZE, color='green', path_list=path.green_path, flag=0))
colors.append(align(2.1*Board.SQUARE_SIZE, 11.1*Board.SQUARE_SIZE, color='red', path_list=path.red_path, flag=1))
colors.append(align(11.1*Board.SQUARE_SIZE, 11.1*Board.SQUARE_SIZE, color='blue', path_list=path.blue_path, flag=2))
colors.append(align(11.1*Board.SQUARE_SIZE, 2.1*Board.SQUARE_SIZE, color='yellow', path_list=path.yellow_path, flag=3))

for i in range(4):
    for j in range(4):
        colors[i][j].change_state(0)

button = tk.Button(ludo.get_frame(), text='ROLL', command=Dice.start, width=20, height=2)
button.place(x=210, y=470)


welcome_msg = ''' Welcome Champs let's get into the game of LUDO :-) \n
        Rules of the game:
- The players roll a six-sided die in turns and can advance any of their coins on the track by the number of steps as displayed by the dice.\n
- Once you get a six in a dice throw, you have to roll the dice again, and must use all scores while making the final selection of what coins to move where.\n
- If you get a six three times in a row, your throws are reset and you will lose that chance.\n
- The coin can advance in the home run only if it reaches exactly inside the home pocket, or moves closer to it through the home run. 
For example, if the coin is four squares away from the home pocket and the player rolls a five, he must apply the throw to some other coin. \
However, if you roll a two, you can advance the coin by two squares and then it rests there until the next move.\n 
    
    Enjoy the game and have fun.
        # Best of luck #
'''
tkinter.messagebox.showinfo('Welcome', welcome_msg)

root.protocol("WM_DELETE_WINDOW", on_closingroot)

# NOTE Skip the nickname dialog and start immediately with default player labels.
startgame()

root.mainloop()