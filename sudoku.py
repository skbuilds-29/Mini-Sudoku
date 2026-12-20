import streamlit as st
import time
import random
def is_valid(board, row, col, num):
    if num in board[row]:
        return False
    for s in range (0,6):
        if num==board[s][col]:
            return False
    if row%2==0:
        r_start = row
        r_end = row + 1
    else:
        r_start = row-1
        r_end = row
    c_start = col//3*3 #will be 0 or 3
    c_end = col//3*3 +3 # will be 3 or 6
    if num in board[r_start][c_start:c_end] or num in board[r_end][c_start:c_end]:
        return False
    return True
def create_board(board):
    numbers = [1,2,3,4,5,6]
    random.shuffle(numbers)
    if(find_empty(board)==None):
        return True
    r1, c1 = find_empty(board)
    for number in numbers:
        if is_valid(board, r1, c1, number):
            board[r1][c1]=number
            if(create_board(board)):
                return True
        board[r1][c1]=0
    return False
def delete_squares(display_board):
    coords = []
    for r in range(6):
        for c in range(6):
            coords.append((r,c))
    random.shuffle(coords)
    for r,c in coords:
        display_board[r][c]=0
        copy_display_board= []
        for i in range(0,6):
            copy_display_board.append(display_board[i][:])
        if count_sols(copy_display_board)>1:
            display_board[r][c]=st.session_state.board[r][c]
        if count_empty(display_board)==18:
            break
def count_empty(display_board):
    count = 0
    for r in range (6):
        for c in range (6):
            if(display_board[r][c]==0):
                count+=1
    return count
def count_sols(board):
    count = 0
    if(find_empty(board)==None):
        return 1
    r1, c1 = find_empty(board)
    for i in range (1,7):
        if is_valid(board, r1, c1, i):
            board[r1][c1]=i
            count+=count_sols(board)
            board[r1][c1]=0
            if count>1:
                return 2
    return count
def find_empty(board):
    for r in range (6):
        for c in range (6):
            if(board[r][c]==0):
                return r,c
    return None
def has_val(display_board, row, col):
    if display_board[row][col]==0:
        return False
    return True
def new_game():
    st.session_state.game_over=False
    st.session_state.board = []
    for x in range (0,6):
        st.session_state.board.append([0]*6)
    st.session_state.display_board = []
    create_board(st.session_state.board)
    for x in range (6):
        st.session_state.display_board.append(st.session_state.board[x][:])
    delete_squares(st.session_state.display_board)
    st.session_state.notes = []
    for x in range (6):
        st.session_state.notes.append([[] for y in range(6)])
    st.session_state.start_time=time.time()
def display_help(row,col):
    if st.session_state.display_board[row][col]!=0:
        return f'{st.session_state.display_board[row][col]}'
    elif len(st.session_state.notes[row][col])>0:
        return notes_arrange(row,col)
    else:
        return ""
def notes_arrange(row,col):
    supers = ["¹","²","³","⁴","⁵","⁶"]
    top = ""
    bottom = ""
    for n in range(1,4):
        if n in st.session_state.notes[row][col]:
            top+=supers[n-1]+"\u2007"
        elif n!=3:
            top+="\u2007"+"\u2007"
    for n in range(4,7):
        if n in st.session_state.notes[row][col]:
            bottom+=supers[n-1]+"\u2007"
        elif n!=6:
            bottom+="\u2007"+"\u2007"
    return f":red[{top}]  \n:red[{bottom}]"
def click(r,c):
    if st.session_state.game_over or st.session_state.display_board[r][c]!=0:
        return
    if st.session_state.mode=="Solve":
        if(st.session_state.selected_num==st.session_state.board[r][c]):
            st.session_state.display_board[r][c]=st.session_state.selected_num
        else:
            st.session_state.game_over = True
    else:
        if st.session_state.selected_num in st.session_state.notes[r][c]:
            st.session_state.notes[r][c].remove(st.session_state.selected_num)
        else:
            st.session_state.notes[r][c].append(st.session_state.selected_num)
@st.fragment(run_every= None if st.session_state.get("game_over",False) else 1)
def show_timer():
    st.write(get_time())
def get_time():
    elapsed= int(time.time()-st.session_state.start_time)
    return f"{elapsed//60:02d}:{elapsed%60:02d}"
if "game_over" not in st.session_state:
    st.session_state.game_over = False
if "board" not in st.session_state:
    st.session_state.board = []
if "notes" not in st.session_state:
    st.session_state.notes = []
if "display_board" not in st.session_state:
    st.session_state.display_board = []
    new_game()
st.set_page_config(layout="wide")
st.title("Play Sudoku!")
board_col, controls_col = st.columns([2,1],gap="large")
with controls_col:
    show_timer()
    st.segmented_control("Mode", ["Solve", "Notes"],default="Solve",key="mode")
    st.segmented_control("Number",[1,2,3,4,5,6],default=1,key="selected_num")
with board_col:
    for band in range(3):
            box_cols = st.columns(2, gap="small")
            for side in range(2):
                with box_cols[side]:
                    with st.container(border=True):
                        for r in range(band*2,band*2+2):
                            cols = st.columns(3, gap ="small")
                            for c in range (side*3, side*3+3):
                                with cols[c%3]:
                                    st.button(display_help(r,c), key=f'board{r}{c}',use_container_width=True, on_click = click, args = (r,c,)) 
if st.session_state.board==st.session_state.display_board:
    st.success("You Win! It took you "+get_time())
    st.session_state.game_over = True
elif st.session_state.game_over:
    st.error("Wrong number! Restart to play again!")
if st.button("Restart"):
    new_game()
    st.rerun()
