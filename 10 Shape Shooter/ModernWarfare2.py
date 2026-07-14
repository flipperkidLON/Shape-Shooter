import pygame,random,math

pygame.init()
pygame.font.init()

def checkQuit(events):
    for event in events:
        if event.type == pygame.QUIT:
            return True
    return False

def displayCircle(dimensions,radius,colour):
    return pygame.draw.circle(dis,colour,dimensions,radius)

def displayRect(dimensions, colour,center=False):
    location = dimensions[:]
    if center == True:
        location[0] -= location[2]//2
        location[1] -= location[3]//2
    return pygame.draw.rect(dis,colour,location)

def displayMessage(msg,loc,colour="black",size=25,center=False):
    comicSans = pygame.freetype.SysFont('Consolas', size)
    text_surface,rect = comicSans.render(msg,colour)
    if center:
        text_rect = text_surface.get_rect(center=loc)
        return dis.blit(text_surface,text_rect)
    else:
        text_rect = text_surface.get_rect(topleft=loc)
        return dis.blit(text_surface, text_rect)

def loadImage(imageSrc):
    return pygame.image.load("./images/" + imageSrc)

def displayImage(imageVar,loc,scale=1,center=False):
    size = imageVar.get_size()
    width = size[0] * scale
    height = size[1] * scale
    imp = pygame.transform.scale(imageVar, (width,height))
    coord = loc[:]
    if center == True:
        coord[0] -= width//2 
        coord[1] -= height//2
    return dis.blit(imp, coord)

def displayImageRotated(imageVar,loc,scale,angle):
    size = imageVar.get_size()
    imp = pygame.transform.scale(imageVar, (int(size[0]*scale),int(size[1]*scale)))
    rotated = pygame.transform.rotate(imp, angle)
    rect = rotated.get_rect(center=loc)
    return dis.blit(rotated, rect)

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
dis=pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
pygame.display.set_caption("shape shooting thingy")
clock = pygame.time.Clock()


# //////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////


# load images

health = loadImage("health.png")
sight = loadImage("sight.png")
Denemy = loadImage("enemycount.png")
pointsimg = loadImage("points.png")
S = loadImage("shield.png")
Denemies = {"wave1":loadImage("redT.png"),"wave2":loadImage("yellowT.png"),"wave3":loadImage("purpleT.png"),"wave4":loadImage("goldT.png"),"wave5":loadImage("illuminatiT.png"), "wave6+":loadImage("waring.png")}
backgrounds = {"background1":loadImage("space1.jpg"),"background2":loadImage("space2.jpg"),"background3":loadImage("space3.png")}
rockets = {"level1":loadImage("level1.png"),"level2":loadImage("level2.png"),"level3":loadImage("level3.png"),"level4":loadImage("level4.png"),"level5":loadImage("level5.png")}

# game variables

state = "menu"; level = 0; OGlevel = 0; displayMenu = False; paused = False
enemies = []; enemyCount = len(enemies)
frames = 0
armour = 1; damage = 1; shield = 0; speed = 1; healthpoints = 1000 * armour; points = 1000
costA = 3; costD = 3; costSh = 3; costSp = 3
shieldactive = 0; charge = 0; shieldUnlocked = True; rechargeRate = 0
menuOptions = ["START","QUIT"]; selectedOption = 0
rocket_x = 380; rocket_y = 250
velocity_x = 0; velocity_y = 0
shots = []
shotcolour = ["red","orange","yellow","blue","purple"]
SHOT_SPEED = 8
MAX_SPEED = 4; ACCEL = 0.3; FRICTION = 0.92
spawncoords = [[random.randint(-50,850),-20],[random.randint(-50,850),620],[-20,random.randint(-20,620)],[820,random.randint(-20,620)]]

# game loop

game_over = False
while game_over == False:
    events = pygame.event.get()
    mouse_x,mouse_y = pygame.mouse.get_pos()
    frames += 1
    if checkQuit(events):
        game_over = True

    # display menu

    if state == "menu":
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_DOWN,pygame.K_s):
                    selectedOption = (selectedOption+1)%len(menuOptions)
                if event.key in (pygame.K_UP,pygame.K_w):
                    selectedOption = (selectedOption-1)%len(menuOptions)
                if event.key == pygame.K_RETURN:
                    if selectedOption == 0: state = "game"; shots = []
                    if selectedOption == 1: game_over = True

        dis.fill((0,0,0)); displayMessage("SHAPE SHOOTER", (SCREEN_WIDTH//2 , 180),"purple", 48, center=True)
        for opt in menuOptions:
            col = "gold" if opt == menuOptions[selectedOption] else "white"
            displayMessage(opt, (SCREEN_WIDTH//2 , 300+menuOptions.index(opt)*50), col, 28, center=True)

    # start game

    if state == "game":
        current_max_speed = MAX_SPEED + (speed - 1) * 1.0
        current_accel = ACCEL + (speed - 1) * 0.075

        keys = pygame.key.get_pressed()
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: state = "menu"
                if event.key == pygame.K_SPACE:
                    dx = mouse_x - rocket_x; dy = mouse_y - rocket_y; dist = math.hypot(dx,dy)
                    if dist != 0: shots.append([float(rocket_x), float(rocket_y), dx/dist*SHOT_SPEED, dy/dist*SHOT_SPEED, damage])

        # movement

        if keys[pygame.K_w] or keys[pygame.K_UP]: velocity_y = max(velocity_y - current_accel, -current_max_speed)
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: velocity_y = min(velocity_y + current_accel, current_max_speed)
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: velocity_x = min(velocity_x + current_accel, current_max_speed)
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: velocity_x = max(velocity_x - current_accel, -current_max_speed)

        velocity_x *= FRICTION; velocity_y *= FRICTION

        rocket_x = max(20, min(SCREEN_WIDTH - 20 , rocket_x + velocity_x))
        rocket_y = max(20, min(SCREEN_HEIGHT - 20 , rocket_y + velocity_y))

        # angle to mouse

        dx = mouse_x - rocket_x; dy = mouse_y - rocket_y
        angle = math.degrees(math.atan2(-dy, dx)) - 90

        # update shots

        for shot in shots[:]:
            shot[0] += shot[2]; shot[1] += shot[3]
            if shot[0] <= 0 or shot[0] >= SCREEN_WIDTH or shot[1] <= 0 or shot[1] >= SCREEN_HEIGHT: shots.remove(shot)

        #` display variables

        dis.fill("black")
        if OGlevel == 1: displayImage(backgrounds["background1"], [0,0], 1.65)
        if OGlevel == 2: displayImage(backgrounds["background2"], [0,0], 1.67)
        if OGlevel >= 3: displayImage(backgrounds["background3"], [0,0], 1.56)
        rocket = displayImageRotated(rockets["level" + str(armour)], (int(rocket_x),int(rocket_y)), 1, angle)
        displayImage(sight, [mouse_x - 25, mouse_y - 25], 0.15)
        displayImage(Denemy, (20,20), 1); displayMessage(str(enemyCount), (80,30), "gold", 30)
        displayImage(health, (15,100), 1); displayMessage(str(int(healthpoints * armour)), (80,118), "gold", 30)
        displayImage(pointsimg, (20, 60), 1); displayMessage(str(points), (80,78), "gold", 30)
        displayMessage("LEVEL: " + str(OGlevel), (340, 20), "orange", 30)
        Dupgrades = displayRect([695,15,90,30], "darkgray"); displayMessage("UPGRADES", (700,23), "gold", 18)

        # shield code

        if shield == 1: rechargeRate = 0.25
        if shield == 2: rechargeRate = 0.5
        if shield == 3: rechargeRate = 0.75
        if shield == 4: rechargeRate = 1

        if shieldUnlocked: 
            if shieldactive > 0: shieldactive -= 1; displayImage(S, [rocket_x - 35, rocket_y - 35], 0.25)
            if charge < 100: charge += rechargeRate
            if keys[pygame.K_LSHIFT] and charge >= 100: shieldactive = shield * 15; charge = 0

            displayRect([20, 145, 100, 15], "black")
            if charge >= 100: displayRect([20, 145, int(charge), 15], "cyan")
            elif charge >= 67: displayRect([20, 145, int(charge), 15], "green")
            elif charge >= 33: displayRect([20, 145, int(charge), 15], "yellow")
            else: displayRect([20, 145, int(charge), 15], "red")

        # display shots

        for shot in shots: bullet = displayCircle((int(shot[0]),int(shot[1])), 2 + shot[4], shotcolour[armour-1])

        # display upgrade menu

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and Dupgrades.collidepoint(mouse_x,mouse_y): displayMenu = not displayMenu; paused = not paused

        # enemy logic

        if enemyCount == 0 and level == 0: level = OGlevel + 1; enemies = []

        if level != 0:
            for x in range(level * 10):
                if level < 6: enemies.append([Denemies["wave"+str(level)], level*0.1, spawncoords[random.randint(0,3)][:], random.randint(0,360)])
                else: enemies.append([Denemies["wave6+"], OGlevel*0.05, spawncoords[random.randint(0,3)][:], random.randint(0,360)])
            OGlevel = level; enemyCount = len(enemies); level = 0

        for x in range(enemyCount):
            if rocket_x > enemies[x][2][0]: enemies[x][2][0] += (random.randint(1,3))*(enemies[x][1] * OGlevel)
            if rocket_x < enemies[x][2][0]: enemies[x][2][0] -= (random.randint(1,3))*(enemies[x][1] * OGlevel)
            if rocket_y > enemies[x][2][1]: enemies[x][2][1] += (random.randint(1,3))*(enemies[x][1] * OGlevel)
            if rocket_y < enemies[x][2][1]: enemies[x][2][1] -= (random.randint(1,3))*(enemies[x][1] * OGlevel)
        for x in range(enemyCount): displayImageRotated(enemies[x][0], (enemies[x][2][0],enemies[x][2][1]), 0.2, enemies[x][3])

        # upgrade menu
        
        if displayMenu:
            s = pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT))
            s.set_alpha(128); s.fill((0,0,0)); dis.blit(s, (0,0))
            displayRect([400,50,385,540], "darkblue")
            displayRect([420,80,245,30], "darkgray"); displayRect([420,200,245,30], "darkgray"); displayRect([420,320,245,30], "darkgray"); displayRect([420,440,245,30], "darkgray")
            displayCircle((420,95), 15, "darkgray"); displayCircle((665,95), 15, "darkgray"); displayCircle((420,215), 15, "darkgray"); displayCircle((665,215), 15, "darkgray"); displayCircle((420,335), 15, "darkgray"); displayCircle((665,335), 15, "darkgray"); displayCircle((420,455), 15, "darkgray"); displayCircle((665,455), 15, "darkgray")
            
            for x in range(shield): displayCircle((440 + (x*50), 95), 10, "lightblue")
            for x in range(damage): displayCircle((440 + (x*50), 215), 10, "lightblue")
            for x in range(armour): displayCircle((440 + (x*50), 335), 10, "lightblue")
            for x in range(speed): displayCircle((440 + (x*50), 455), 10, "lightblue")

            Dshield = displayRect([490, 120, 100, 20], "darkgray"); 
            if shield < 5: 
                displayMessage("upgrade", (505, 122), "white", 18); displayMessage("cost: " + str(costSh), (570, 60), "gold", 20)
            else: displayMessage("MAX", (525, 125), "darkgreen", 15)
            Ddamage = displayRect([490, 240, 100, 20], "darkgray")
            if damage < 5: 
                displayMessage("upgrade", (505, 242), "white", 18); displayMessage("cost: " + str(costD), (570, 180), "gold", 20)
            else: displayMessage("MAX", (525, 245), "darkgreen", 15)
            Darmour = displayRect([490, 360, 100, 20], "darkgray")
            if armour < 5: 
                displayMessage("upgrade", (505, 362), "white", 18); displayMessage("cost: " + str(costA), (570, 300), "gold", 20)
            else: displayMessage("MAX", (525, 365), "darkgreen", 15)
            Dspeed = displayRect([490, 480, 100, 20], "darkgray")
            if speed < 5: 
                displayMessage("upgrade", (505, 482), "white", 18); displayMessage("cost: " + str(costSp), (570, 420), "gold", 20)
            else: displayMessage("MAX", (525, 485), "darkgreen", 15)

            displayMessage("SHIELD", (430, 60), "gold", 20)
            displayMessage("DAMAGE", (430, 180), "gold", 20)
            displayMessage("ARMOUR", (430, 300), "gold", 20)
            displayMessage("SPEED", (430, 420), "gold", 20)

            
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and displayMenu:
                if Dshield.collidepoint(mouse_x,mouse_y) and points >= costSh and shield < 5: shield += 1; costSh += 3; points -= costSh
                if Ddamage.collidepoint(mouse_x,mouse_y) and points >= costD and damage < 5: damage += 1; costD += 3; points -= costD
                if Darmour.collidepoint(mouse_x,mouse_y) and points >= costA and armour < 5: armour += 1; costA += 3; points -= costA
                if Dspeed.collidepoint(mouse_x,mouse_y) and points >= costSp and speed < 5: speed += 1; costSp += 3; points -= costSp

        # destroy enemies and take damage

        enemy_rects = [displayImageRotated(enemies[x][0], [int(enemies[x][2][0]), int(enemies[x][2][1])], 0.2, enemies[x][3]) for x in range(enemyCount)]

        for shot in shots[:]:
            hits = 0
            for x in range(enemyCount-1, -1, -1):
                if hits >= shot[4]: break
                if enemy_rects[x].collidepoint(int(shot[0]), int(shot[1])):
                    enemies.pop(x); enemy_rects.pop(x); enemyCount -= 1; points += 1; hits += 1
                    if hits > 0 and shot in shots: shots.remove(shot)

        for x in range(enemyCount):
            if enemy_rects[x].collidepoint(rocket_x, rocket_y):
                if shieldactive > 0: pass
                elif OGlevel < 5: healthpoints -= 0.1 / max(armour * 0.5, 1)
                else: healthpoints -= 2 / max(armour*0.2, 1)

        # death

        if healthpoints <= 0:
            dis.fill((0,0,0))
            displayMessage("GAME OVER", (400,240), "red", 45, True)
            Dquit2 = displayMessage("QUIT", (400, 400), "gold", 30, True)
        
            for event in events:
                if Dquit2.collidepoint(mouse_x,mouse_y) and event.type == pygame.MOUSEBUTTONDOWN:
                    pygame.quit()

    # update frame

    clock.tick(60)
    pygame.display.update()
pygame.quit()