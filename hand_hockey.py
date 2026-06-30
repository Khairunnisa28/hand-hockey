import cv2
import mediapipe as mp
import numpy as np
import random

cap = cv2.VideoCapture(0)

# =====================
# INPUT NAMA PEMAIN DI WINDOW
# =====================

player_left = ""
player_right = ""
current_input = "left"

while True:

    frame = np.zeros((500,900,3),dtype=np.uint8)

    cv2.putText(frame,"AIR HOCKEY GAME",(250,120),
                cv2.FONT_HERSHEY_SIMPLEX,1.5,(0,255,255),3)

    if current_input == "left":

        cv2.putText(frame,"Masukkan Nama Player Kiri",(200,220),
                    cv2.FONT_HERSHEY_SIMPLEX,1,(255,0,0),2)

        cv2.putText(frame,player_left,(250,300),
                    cv2.FONT_HERSHEY_SIMPLEX,1.5,(255,0,0),3)

    else:

        cv2.putText(frame,"Masukkan Nama Player Kanan",(200,220),
                    cv2.FONT_HERSHEY_SIMPLEX,1,(0,0,255),2)

        cv2.putText(frame,player_right,(250,300),
                    cv2.FONT_HERSHEY_SIMPLEX,1.5,(0,0,255),3)

    cv2.imshow("Input Player",frame)

    key = cv2.waitKey(1)

    if key == 13:  # ENTER
        if current_input == "left":
            current_input = "right"
        else:
            break

    elif key == 8:  # BACKSPACE
        if current_input == "left":
            player_left = player_left[:-1]
        else:
            player_right = player_right[:-1]

    elif 32 <= key <= 126:
        if current_input == "left":
            player_left += chr(key)
        else:
            player_right += chr(key)

cv2.destroyWindow("Input Player")

# =====================
# MEDIAPIPE
# =====================

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(max_num_hands=2)

# =====================
# BOLA
# =====================

ball_x = 320
ball_y = 240
speed_x = 8
speed_y = 6
radius = 15

score_left = 0
score_right = 0

goal_cooldown = False

# =====================
# GAME LOOP
# =====================

while True:

    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame,1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    finger_positions = []

    if result.multi_hand_landmarks:

        for hand in result.multi_hand_landmarks:

            x = int(hand.landmark[8].x * w)
            y = int(hand.landmark[8].y * h)

            finger_positions.append((x,y))

            # warna node tergantung sisi
            color = (255,0,0) if x < w//2 else (0,0,255)

            cv2.circle(frame,(x,y),25,color,-1)

            mp_draw.draw_landmarks(frame,hand,mp_hands.HAND_CONNECTIONS)

    # =====================
    # GERAKAN BOLA
    # =====================

    ball_x += speed_x
    ball_y += speed_y

    if ball_y <= radius or ball_y >= h-radius:
        speed_y *= -1

    for fx,fy in finger_positions:

        dist = np.sqrt((ball_x-fx)**2 + (ball_y-fy)**2)

        if dist < 40:
            speed_x *= -1
            speed_y += random.randint(-2,2)

    goal_top = h//3
    goal_bottom = 2*h//3

    if radius < ball_x < w-radius:
        goal_cooldown = False

    # =====================
    # GOAL
    # =====================

    if not goal_cooldown and ball_x <= radius and goal_top < ball_y < goal_bottom:

        score_right += 1
        speed_x = abs(speed_x)
        ball_x = radius + 5
        goal_cooldown = True

    if not goal_cooldown and ball_x >= w-radius and goal_top < ball_y < goal_bottom:

        score_left += 1
        speed_x = -abs(speed_x)
        ball_x = w-radius-5
        goal_cooldown = True

    if ball_x <= radius or ball_x >= w-radius:
        speed_x *= -1

    # =====================
    # CEK MENANG
    # =====================

    if score_left == 10 or score_right == 10:

        winner = player_left if score_left == 10 else player_right

        while True:

            win = np.zeros((500,900,3),dtype=np.uint8)

            cv2.putText(win,"GAME OVER",(250,200),
                        cv2.FONT_HERSHEY_SIMPLEX,2,(0,255,255),4)

            cv2.putText(win,f"{winner} MENANG!",(200,320),
                        cv2.FONT_HERSHEY_SIMPLEX,2,(0,255,0),4)

            cv2.imshow("Winner",win)

            if cv2.waitKey(1) & 0xFF == 27:
                break

        break

    # =====================
    # GAMBAR ARENA
    # =====================

    cv2.circle(frame,(ball_x,ball_y),radius,(0,255,255),-1)

    cv2.line(frame,(w//2,0),(w//2,h),(255,255,255),2)

    # gawang kiri biru
    cv2.rectangle(frame,(0,goal_top),(10,goal_bottom),(255,0,0),3)

    # gawang kanan merah
    cv2.rectangle(frame,(w-10,goal_top),(w,goal_bottom),(0,0,255),3)

    # score
    cv2.putText(frame,f"{player_left}: {score_left}",(20,50),
                cv2.FONT_HERSHEY_SIMPLEX,1,(255,0,0),2)

    cv2.putText(frame,f"{player_right}: {score_right}",(w-300,50),
                cv2.FONT_HERSHEY_SIMPLEX,1,(0,0,255),2)

    cv2.imshow("Hand Air Hockey",frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()