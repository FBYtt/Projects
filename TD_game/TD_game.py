from pygame import *
import pygame as pg
import random


pg.init()
screen_width = pg.display.get_desktop_sizes()[0][0]
screen_height = pg.display.get_desktop_sizes()[0][1]
print(screen_width, screen_height)
screen_scale_y = 1536 / screen_width
screen_scale_x = 864 / screen_height
print(screen_scale_x, screen_scale_y)
screen = pg.display.set_mode((screen_width, screen_height), pg.RESIZABLE)
clock = pg.time.Clock()

minions = []
bullets = []
cells = []
used_cells = []
dices_outlines = []
merge_dices_outlines = []
dices_to_clear_click = []
lives = 3
spawn_timer = 0
small_font = 20
dice_scale = 0.3
game_state = "playing"
colours = ["gray","yellow","red","blue","green"]


#Fonts
font = pg.font.SysFont("comicsans", int(small_font))

#images
gray_dice_image = pg.image.load("dice_set/gray/gray_1.png").convert_alpha()
blue_dice_image = pg.image.load("dice_set/blue/blue_1.png").convert_alpha()
red_dice_image = pg.image.load("dice_set/red/red_1.png").convert_alpha()
yellow_dice_image = pg.image.load("dice_set/yellow/yellow_1.png").convert_alpha()
green_dice_image = pg.image.load("dice_set/green/green_1.png").convert_alpha()
dice_images = [("gray",gray_dice_image),("blue",blue_dice_image),("red",red_dice_image),("yellow",yellow_dice_image),("green",green_dice_image)]
class Monster:
    def __init__(self,health,width,height,speed,y):
        self.health = health
        self.width = width
        self.height = height
        self.colour = (35,35,35)
        self.speed = speed
        self.x = 200
        self.y = y
        self.rect = pg.Rect(self.x,self.y,self.width,self.height)
        self.state = "none"
        self.timer = 0
    def move(self):
        if self.y >= screen_height / 3 and self.x == 200:
            self.y -= self.speed
            self.state = 1
        if self.y <= screen_height / 3 and self.x <= screen_width - 200:
            self.x += self.speed
            self.state = 2
        if self.x >= screen_width - 200 - self.width and self.y < screen_height:
            self.y += self.speed
            self.state = 3
    def draw(self,screen):
        pg.draw.rect(screen, self.colour, (self.x, self.y, self.width, self.height))
        health = font.render(str(self.health), True, (255,255,255))
        screen.blit(health,(self.x + self.width /3,self.y + self.height - 10))

class Dice:
    def __init__(self,x,y,colour,image,shoot_speed,scale):
        self.width = 80
        self.height = 80
        self.width = gray_dice_image.get_width()
        self.height = gray_dice_image.get_height()
        self.x = x
        self.y = y
        self.image = pg.transform.scale(image,(int(self.width * scale),int(self.height * scale)))
        self.shoot_speed = shoot_speed
        self.time_passed = 0
        self.rect = self.image.get_rect(topleft=(self.x, self.y))
        self.state = "none"
        self.lvl = 1
        self.colour = colour
    def calculate(self,minions):

        if minions[0].state == 1:
            dx = ((minions[0].x + minions[0].width / 2) - self.x) / 60
            dy = (minions[0].y - self.y) / 60
            vel_x = (dx * -1) / 0.2
            vel_y = (dy * -1) / 0.2
            return vel_x, vel_y
        elif minions[0].state == 2:
            dx = ((minions[0].x + minions[0].width/2) - self.x) / 60
            dy = ((minions[0].y + minions[0].height / 2) - self.y) / 60
            vel_x = ((dx * -1) / 0.2)
            vel_y = ((dy * -1) / 0.2)
            return vel_x, vel_y
        elif minions[0].state == 3:
            dx = ((minions[0].x + minions[0].width / 2) - self.x) / 60
            dy = ((minions[0].y + minions[0].height / 2) - self.y) / 60
            vel_x = ((dx * -1) / 0.2)
            vel_y = ((dy * -1) / 0.2)
            return vel_x ,vel_y
        return None

    def draw(self,screen):
        # pg.draw.rect(screen,self.image, (self.x, self.y, self.width, self.height))
        screen.blit(self.image,self.rect)
    def shoot(self,dt):
        if self.time_passed < self.shoot_speed:
            self.time_passed += dt
        if self.time_passed >= self.shoot_speed and len(minions) > 0:
            vel_x,vel_y = self.calculate(minions)
            bullets.append(Bullet(self.x + 40 ,self.y + 40 ,vel_x,vel_y,20,(140,0,0)))
            self.time_passed = 0
    def is_clicked(self,event):
        if event.type == pg.MOUSEBUTTONDOWN:
            return self.rect.collidepoint(event.pos)
        return False



class Bullet:
    def __init__(self,x,y,vel_x,vel_y,damage,colour):
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.damage = damage
        self.colour = colour
        self.x = x
        self.y = y
        self.width = 8
        self.height = 8

    def move(self):
        self.y -= self.vel_y
        self.x -= self.vel_x


    def draw(self,screen):
        pg.draw.circle(screen,self.colour, (self.x, self.y), self.width, self.height)
    def check_collision(self,minion):
        minion.rect = pg.Rect(minion.x,minion.y,minion.width,minion.height)
        self.rect = pg.Rect(self.x,self.y,self.width,self.height)
        if self.rect.colliderect(minion.rect):

            minion.health -= self.damage
            return True
        else:
            return False

class Button:
    def __init__(self,x,y,name):
        self.x = x
        self.y = y
        self.width = gray_dice_image.get_width()
        self.height = gray_dice_image.get_height()
        self.colour = (255,255,255)
        self.name = name
        self.image = pg.transform.scale(gray_dice_image,(int(self.width * 0.3125),int(self.height * 0.3125)))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))
    def draw(self,screen):
        pg.draw.rect(screen,self.colour,self.rect)
        #screen.blit(self.image,self.rect)
    def is_clicked(self,event):
        if event.type == pg.MOUSEBUTTONDOWN:
            return self.rect.collidepoint(event.pos)
        return False

class Board:
    def __init__(self):
        self.x = 615
        self.y = int(screen_height/3 +320)
        self.cell = ()
        self.cell_size = 80
        self.colour = (255,255,255)
        self.image = pg.transform.scale(gray_dice_image,(int(gray_dice_image.get_width() * 0.3125),int(gray_dice_image.get_height() * 0.3125)))
    def build_cells_coordinates(self):
        counter = 1
        for column in range(3):
            for row in range(5):
                self.cell = (self.x + (row-1) * 120,self.y + (column-1) * 120,counter)
                cells.append(self.cell)
                counter += 1


    def draw(self,screen):
        for column in range(3):
            for row in range(5):
                self.rect = pg.Rect(self.x -2+ (row-1) * 120,self.y -2 + (column-1) * 120,self.cell_size,self.cell_size)
                pg.draw.rect(screen,self.colour,self.rect)

def draw_outline(monsters,screen,colour):
    for monster in monsters:
        pg.draw.rect(screen,colour,monster,5)

def spawn_monsters(monsters,dt):
    global spawn_timer
    if spawn_timer >= 1:
        monsters.append(Monster(1000, 100, 100, 2, screen_height))
        spawn_timer = 0
    else:
        spawn_timer += dt

dices = []
running = True
paused = False
board = Board()
button_test = Button(1400,500,"test")
buttons = [button_test]
board.build_cells_coordinates()

print(button_test.rect)
test_minion = Monster(1000, 100, 100, 2, screen_height)

while running:
    for event in pg.event.get():
        #random keys handling
        if event.type == pg.QUIT:
            running = False
        if event.type == MOUSEBUTTONDOWN:
            #dices_to_clear_click.append()
            list.clear(dices_outlines)
            list.clear(merge_dices_outlines)
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_BACKSPACE:
                running = False
            if event.key == pg.K_ESCAPE:
                paused = not paused
            if event.key == pg.K_SPACE:
                list.clear(minions)
                list.clear(dices)
                list.clear(used_cells)
                list.clear(cells)
                board.build_cells_coordinates()
            if event.key == pg.K_DELETE:
                pass
        #Buttons handling
        for button in buttons:
            if button.is_clicked(event) and button.name == "test" and len(dices) < 15:
                if len(used_cells) == 0:
                    pick = random.choice(cells)
                    used_cells.append(pick)
                    cell_x = pick[0]
                    cell_y = pick[1]
                    choice = random.choice(dice_images)
                    dice_colour = choice[0]
                    dice_image = choice[1]
                    dices.append(Dice(cell_x, cell_y,dice_colour,dice_image, 0.5, dice_scale))
                    cells.remove(pick)
                else:
                    pick = random.choice(cells)
                    if pick in used_cells:
                        pick = random.choice(cells)
                    elif pick != used_cells:
                        cell_x = pick[0]
                        cell_y = pick[1]
                        choice = random.choice(dice_images)
                        dice_colour = choice[0]
                        dice_image = choice[1]
                        dices.append(Dice(cell_x,cell_y,dice_colour,dice_image,0.5,dice_scale))
                        used_cells.append(pick)
                        cells.remove(pick)
        #dice clicks handling
        for dice in dices:
            #outline handling
            if dice.is_clicked(event) and len(dices_outlines) < 1:
                dices_outlines.append(dice.rect)
                dice_mergeable_lvl,dice_mergeable_colour = dice.lvl, dice.colour

            if len(dices_outlines) > 0:
                if dice.lvl == dice_mergeable_lvl and dice.colour == dice_mergeable_colour:
                    if len(merge_dices_outlines) < 14:
                        merge_dices_outlines.append(dice.rect)
                        print(len(merge_dices_outlines))
                    else:
                        pass


    if game_state == "playing":
        if not paused:
            dt = clock.tick(60) / 1000
            screen.fill((120, 120, 200))
            #Drawables

            #Path
            pg.draw.line(screen,(0,0,0),(250,screen_height),(250,screen_height/3 + 50),20)#left line
            pg.draw.line(screen,(0,0,0),(250,screen_height/3 + 50),(screen_width - 250,screen_height/3 + 50),20)#top line
            pg.draw.line(screen,(0,0,0),(screen_width - 250,screen_height/3 + 50),(screen_width - 250,screen_height),20)#right line
            pg.draw.circle(screen,(0,0,0),(250,screen_height/3 + 50),9)#left circle
            pg.draw.circle(screen, (0, 0, 0), (screen_width - 198 - 50,screen_height/3 + 50),9)#right circle
            #Board outline
            pg.draw.rect(screen,(0,0,0),(450,screen_height/3 +160,650,400),0,10)#board backboard
            #Cells
            board.draw(screen)
            #Lists and functions!!!

            #Buttons
            for button in buttons:
                button.draw(screen)
            #Bulletsss
            for bullet in bullets[:]:
                if len(minions) != 0:
                    bullet.move()
                    bullet.draw(screen)
                    #checks if bullet collides with the first minion
                    if bullet.check_collision(minions[0]):
                        bullets.remove(bullet)
                    #checks if bullet flies past the path of monsters
                    elif bullet.y < screen_height / 3 or bullet.x < 200 or bullet.x > screen_width - 200:
                        bullets.remove(bullet)
                #if no monsters on board all bullets get deleted
                if len(minions) == 0:
                    list.clear(bullets)
            #Towers aka dice
            for dice in dices:
                dice.draw(screen)
                draw_outline(merge_dices_outlines, screen, (0, 0, 255))
                draw_outline(dices_outlines,screen,(0,155,255))


                if len(minions) > 0:
                    dice.shoot(dt)

            #Summon minions(has to be after dice.shoot for some reason)
            spawn_monsters(minions, dt)
            #Minionsss
            for minion in minions[:]:
                minion.move()
                minion.draw(screen)
                if minion.x >= screen_width - 200 - minion.width and minion.y >= screen_height:
                    minions.remove(minion)
                if minion.health <= 0:
                    minions.remove(minion)
                    list.clear(bullets)
        if paused:
            pass


    pg.display.flip()
pg.quit()