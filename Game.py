from pygame import mixer #thư viện quản lý nhạc
import pygame
import pickle
from pygame.locals  import *
from os import path

pygame.mixer.pre_init()
mixer.init()
pygame.init()

clock = pygame.time.Clock()

screen_width = 800
screen_height = 800

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Game from Group 1')

#define font
font = pygame.font.SysFont('Bauhaus 93', 70)
font_score = pygame.font.SysFont('Bauhaus 93', 30)

#define game variables
tile_size = 40
game_over = 0
game_menu = True
level = 1
max_level = 7
score = 0

#define colours
white = (255, 255, 255)
blue = (0, 0, 255)

#load imagesx
sun_img = pygame.image.load('img/sun.png')
back_ground = pygame.image.load('img/sky.png')
back_ground = pygame.transform.scale(back_ground, (1000,800))
restart_img = pygame.image.load('img/restart_btn.png')
start_img = pygame.image.load('img/start_btn.png')
exit_img = pygame.image.load('img/exit_btn.png')


#load sound
pygame.mixer.music.load('img/music.wav')
pygame.mixer.music.play(-1, 0 , 5000)
pygame.mixer.music.set_volume(0.4)
jump_ef = pygame.mixer.Sound('img/jump.wav')
jump_ef.set_volume(0.5)
coin_ef = pygame.mixer.Sound('img/coin.wav')
coin_ef.set_volume(0.5)
game_over_ef = pygame.mixer.Sound('img/game_over.wav')


def draw_text(text, font, text_col, x, y):
	img = font.render(text, True, text_col)
	screen.blit(img, (x, y))

#function to reset level
def reset_level(level):
	player.reset(100, screen_height - 130)
	blob_group.empty()
	platform_group.empty()
	coin_group.empty()
	lava_group.empty()
	exit_group.empty()

	# Tải dữ liệu level từ file
	if path.exists(f'level{level}_data'):
		pickle_in = open(f'level{level}_data', 'rb')
		world_data = pickle.load(pickle_in)
	world = World(world_data)

	# Tạo đồng xu giả để hiển thị điểm số
	score_coin = Coin(tile_size // 2, tile_size // 2)
	coin_group.add(score_coin)
	return world

class Button():
	def __init__(self, x, y ,image):
		self.image = image
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		self.clicked = False


	#draw Buttons
	def update(self):
		action = False
		pos = pygame.mouse.get_pos()
		if self.rect.collidepoint(pos) :
			if pygame.mouse.get_pressed()[0] and self.clicked == False :
				self.clicked = True
				action = True
		if pygame.mouse.get_pressed()[0] == False :
			self.clicked = False

		#Draw button
		screen.blit(self.image , (self.rect.x, self.rect.y))
		return action
class Player():
	def __init__(self,x,y):
		self.reset(x,y)
	def reset(self,x,y):

		self.index_jumped = 0
		self.index = 0
		self.counter = 0
		self.image_right = []
		self.image_left = []
		self.image_jumped = []
		self.is_jumping = False
		self.image_ghost = pygame.image.load('img/ghost (2).png')
		self.image_ghost = pygame.transform.scale(self.image_ghost, (60,80))
		for i in range(1, 6):
			img_right = pygame.image.load(f'img/O{i}.png')
			img_right = pygame.transform.scale(img_right, (45, 65))
			self.image_right.append(img_right)
			img_left = pygame.transform.flip(img_right, True, False)
			self.image_left.append(img_left)
		for i in range(1, 3):
			img_jumped = pygame.image.load(f'img/O_jumped{i}.png')
			img_jumped = pygame.transform.scale(img_jumped, (45, 65))
			self.image_jumped.append(img_jumped)
		self.image = self.image_right[self.index]
		self.rect = self.image.get_rect()
		self.height = self.image.get_height()
		self.width = self.image.get_width()
		self.rect.x = x
		self.rect.y = y
		self.vel_y = 0  # thêm vào vận tốc khi nhảy
		self.jumped = False
		self.direction = 0

	def update(self,game_over):
		dx = 0
		dy = 0
		self.walk_countdown = 5
		col_thresh = 20
		# Kiểm soát bằng game_over
		if game_over == 0:

			# get keypresses
			key = pygame.key.get_pressed()
			if key[pygame.K_SPACE] and self.jumped == False and self.is_jumping == False :
				self.vel_y = -12
				self.jumped = True
				self.is_jumping = True
				jump_ef.play()
			if key[pygame.K_SPACE] == False :
				self.jumped = False
			if key[pygame.K_LEFT]:
				dx -= 3
				self.counter += 1
				self.direction = -1
			if key[pygame.K_RIGHT]:
				dx += 3
				self.counter += 1
				self.direction = 1
			if key[pygame.K_LEFT] == False and key[pygame.K_RIGHT] == False:
				self.counter = 0
				if self.direction == 1 or self.direction == 0:
					self.image = self.image_right[0]
				else:
					self.image = self.image_left[0]

			# animation
			if self.is_jumping :
				if self.vel_y <0 :
					if self.direction == 1:
						self.image = self.image_jumped[0]
					elif self.direction == -1 :
						self.image = pygame.transform.flip(self.image_jumped[0], True , False)
				else :
					if self.direction == 1 :
						self.image = self.image_jumped[1]
					elif self.direction == -1 :
						self.image = pygame.transform.flip(self.image_jumped[1],True,False)
			elif self.counter > self.walk_countdown:
				self.index += 1
				self.counter = 0
				if self.index >= len(self.image_right):
					self.index = 0
				if self.direction == 1:
					self.image = self.image_right[self.index]
				if self.direction == -1:
					self.image = self.image_left[self.index]
				self.index_jumped = 0
			# add gravity
			self.vel_y += 1
			if self.vel_y > 10:
				self.vel_y = 10
			dy += self.vel_y

			# check for collision
			self.is_jumping = True
			for tile in world.tile_list:

				# check collision in y direction
				if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
					# check if below the ground i.e. jumping
					if self.vel_y < 0:
						dy = tile[1].bottom - self.rect.top
						self.vel_y = 0
					# check if above the ground i.e. falling
					elif self.vel_y >= 0:
						dy = tile[1].top - self.rect.bottom
						self.vel_y = 0
						self.is_jumping = False

				# check collision in x direction
				if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
					# if character on the left side of block
					if self.rect.x <= tile[1].left:
						dx = 0
					if self.rect.x >= tile[1].right:
						dx = 0
				# check for collision with lava
				if pygame.sprite.spritecollide(self, lava_group, False) :
					game_over = -1

				# Kill enemy
				# Kiểm tra va chạm với các quái vật mà người chơi giẫm lên
				collided_blobs = pygame.sprite.spritecollide(self, blob_group, False)

				for blob in collided_blobs:
					# Kiểm tra va chạm từ trên xuống (nhảy lên đầu quái vật)
					if self.vel_y > 0 and self.rect.bottom <= blob.rect.top + 10:
						blob.kill()  # Tiêu diệt quái vật
						self.vel_y = -10  # Tạo hiệu ứng bật lại sau khi nhảy lên đầu quái vật
					# Kiểm tra va chạm từ dưới lên hoặc ngang (khi va chạm với quái vật không phải từ trên xuống)
					elif self.vel_y >= 0 and self.rect.bottom > blob.rect.top:
						game_over = -1  # Trò chơi kết thúc

				#check for collision with gate
				if pygame.sprite.spritecollide(self,exit_group,False) :
					game_over = 1

				for platform in platform_group:
					# collision in the x direction
					if platform.rect.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
						dx = 0
					# collision in the y direction
					if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
						# check if below platform
						if abs((self.rect.top + dy) - platform.rect.bottom) < col_thresh:
							self.vel_y = 0
							dy = platform.rect.bottom - self.rect.top
						# check if above platform
						elif abs((self.rect.bottom + dy) - platform.rect.top) < col_thresh:
							self.rect.bottom = platform.rect.top - 1
							self.is_jumping = False
							dy = 0
						# move sideways with the platform
						if platform.move_x != 0:
							self.rect.x += platform.move_direction

			#update player coordinates
			self.rect.x += dx
			self.rect.y += dy
		elif game_over == -1 :
			self.image = self.image_ghost
			draw_text('GAME OVER!', font, blue, (screen_width // 2) - 200, screen_height // 2)
			if self.rect.y > 200:
					self.rect.y -= 1
		#draw player onto screen
		screen.blit(self.image, self.rect)
		return game_over


class World():
	def __init__(self, data):
		self.tile_list = []

		#load images
		dirt_img = pygame.image.load('img/dirt.png')
		grass_img = pygame.image.load('img/grass.png')

		row_count = 0
		for row in data:
			col_count = 0
			for tile in row:
				if tile == 1:
					img = pygame.transform.scale(dirt_img, (tile_size, tile_size))
					img_rect = img.get_rect()
					img_rect.x = col_count * tile_size
					img_rect.y = row_count * tile_size
					tile = (img, img_rect)
					self.tile_list.append(tile)
				if tile == 2:
					img = pygame.transform.scale(grass_img, (tile_size, tile_size))
					img_rect = img.get_rect()
					img_rect.x = col_count * tile_size
					img_rect.y = row_count * tile_size
					tile = (img, img_rect)
					self.tile_list.append(tile)
				if tile == 3:
					blob = Enemy(col_count * tile_size, row_count * tile_size )
					blob_group.add(blob)
				if tile == 4:
					platform = Platform(col_count * tile_size, row_count * tile_size, 1, 0)
					platform_group.add(platform)
				if tile == 5:
					platform = Platform(col_count * tile_size, row_count * tile_size, 0, 1)
					platform_group.add(platform)
				if tile == 6:
					lava = Lava(col_count * tile_size, row_count * tile_size + 10)
					lava_group.add(lava)
				if tile == 7:
					coin = Coin(col_count * tile_size + (tile_size // 2), row_count * tile_size + (tile_size // 2))
					coin_group.add(coin)
				if tile == 8:
					exit = Exit(col_count * tile_size, row_count * tile_size +10)
					exit_group.add(exit)
				col_count += 1
			row_count += 1


	def draw(self):
		for tile in self.tile_list:
			screen.blit(tile[0], tile[1])


class Enemy(pygame.sprite.Sprite):
	def __init__(self ,x ,y):
		pygame.sprite.Sprite.__init__(self)
		self.image = pygame.image.load('img/blob.png')
		self.image = pygame.transform.scale(self.image,(50 ,50))
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		self.movedirection = 1
		self.movecounter = 0
	def update(self):
		self.rect.x += self.movedirection
		self.movecounter +=1
		if self.movecounter > 50 :
			self.movedirection *= -1
			self.movecounter *= -1




class Coin(pygame.sprite.Sprite):
	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load('img/coin.png')
		self.image = pygame.transform.scale(img, (tile_size // 2, tile_size // 2))
		self.rect = self.image.get_rect()
		self.rect.center = (x, y)



class Platform(pygame.sprite.Sprite):
	def __init__(self, x, y, move_x, move_y):
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load('img/platform.png')
		img = pygame.transform.scale(img,(50,50))
		self.image = pygame.transform.scale(img, (tile_size, tile_size // 2))
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		self.move_counter = 0
		self.move_direction = 1
		self.move_x = move_x
		self.move_y = move_y


	def update(self):
		self.rect.x += self.move_direction * self.move_x
		self.rect.y += self.move_direction * self.move_y
		self.move_counter += 1
		if abs(self.move_counter) > 50:
			self.move_direction *= -1
			self.move_counter *= -1


class Lava(pygame.sprite.Sprite):
	def __init__(self,x,y):
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load('img/lava.png')
		self.image = pygame.transform.scale(img,(50,40))
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y

class Exit(pygame.sprite.Sprite):
	def __init__(self,x,y):
		pygame.sprite.Sprite.__init__(self)

		img = pygame.image.load(f'img/exit{level}.png')
		img = pygame.transform.scale(img, (40,100))
		self.image = pygame.transform.scale(img,(50,40))
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y

player = Player(100, screen_height-130)

#Buttons list
restart_button = Button(screen_width //2 - 70, screen_height //2, restart_img)
start_button = Button(screen_width//2 - 350 ,  screen_height //2 , start_img)
exit_button = Button(screen_width//2 + 140 ,  screen_height //2 , exit_img)
blob_group = pygame.sprite.Group()
coin_group = pygame.sprite.Group()
lava_group = pygame.sprite.Group()
exit_group = pygame.sprite.Group()
platform_group = pygame.sprite.Group()

#create dummy coin for showing the score
score_coin = Coin(tile_size // 2, tile_size // 2)
coin_group.add(score_coin)

#load level for world_data from a file
if path.exists(f'level{level}_data') :
	pickle_in = open(f'level{level}_data', 'rb')
	world_data = pickle.load(pickle_in)
world = World(world_data)


run = True
while run:

	clock.tick(120)

	screen.blit(back_ground, (0, 0))
	screen.blit(sun_img, (30, 50))
	if game_menu == True :
		if exit_button.update() :
			run = False
		elif start_button.update():
			game_menu = False
	else:

		world.draw()
		lava_group.draw(screen)
		coin_group.draw(screen)
		platform_group.draw(screen)
		exit_group.draw(screen)
		blob_group.draw(screen)
		if game_over == 0 :
			blob_group.update()
			platform_group.update()

		game_over = player.update(game_over)
		if pygame.sprite.spritecollide(player, coin_group, True):
			score += 1
			coin_ef.play()
		draw_text('X ' + str(score), font_score, white, tile_size - 10, 10)
		#If player dead
		if game_over == -1 :
			draw_text('YOUR SCORE' +' : '+str(score), font,blue, (screen_width // 2) - 250, screen_height // 2-100)
			if restart_button.update() :
				world_data = []
				reset_level(level)
				game_over = 0
				score = 0
				game_over_ef.play()
		# check for player completed the level
		if game_over == 1 :
			level += 1
			if level <= max_level:
				world_data = []
				world = reset_level(level)
				game_over = 0
			else :
				draw_text('YOU WIN!', font, blue, (screen_width // 2) - 140, screen_height // 2)
				if restart_button.update():
					level = 1
					# reset level
					world_data = []
					world = reset_level(level)
					game_over = 0
					score = 0

	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			run = False

	pygame.display.update()

pygame.quit()