import bpy
import pymunk
import pymunk.pygame_util
import numpy as np
import pygame
import random
import math
import bpy_extras

NUMSCENES=500
bpy.context.scene.render.image_settings.file_format = 'PNG'
filepath = '/Users/sean/Blender/AI/ALLIMG/'
TEST = False
SIZE = 4*5
BORDER = 5
WIDTH, HEIGHT = int(27.5*SIZE),int(42.75*SIZE)
SWidth, SHeight = int(3.5*SIZE)+BORDER, int(1.5*SIZE)+BORDER
SIMSTEPS=5
colors = [(0,0,158),(200,43,30),(200,200,64)]
baseCol =[bpy.data.objects['Blue'],bpy.data.objects['Red'],bpy.data.objects['Yellow']]
followPoint=bpy.data.objects['CameraF']
CamPoint=bpy.data.objects['CameraP']
Cam = bpy.data.objects['CameraMain']
specs=[[],[],[]]
blenderspecs=[[],[],[]]
pointind = [17189,17190,17187,17188]
space = pymunk.Space()
time=0
ammount=0

def writeToFile():
    global scene, ammount
    with open(filepath + str(scene) + '_' + str(ammount)+".txt", "a") as file:
        for col in range(3):
            for Block in blenderspecs[col]:
                file.write(blockTo3DSpace(Block , col))
def blockTo3DSpace(block,col):
    global pointind
    shi=[]
    for a in pointind:
        vertex=block.data.vertices[a]
        position_world_space= block.matrix_world @ vertex.co
        vec = bpy_extras.object_utils.world_to_camera_view(bpy.context.scene,Cam,position_world_space)
        shi.append(str(vec.x))
        shi.append(str(1-vec.y))
        if(1>vec.x>0 and 1>vec.y>0):
            pass
        else:
            return ""
    return str(col) + " " + " ".join(shi) + "\n"
def setup():
    global specs, blenderspecs, space,time,ammount
    specs=[[],[],[]]
    blenderspecs=[[],[],[]]
    space = pymunk.Space()
    add_walls(space)
    InitSpecs()
    time = 0
    
    
    #ammount = 1
    ammount = random.randint(8,20)
    
    
    print("restart")

def RandomPosition():
    followPoint.location = (random.randint(5,95)/10,-random.randint(5,165)/10,0)

def rectRotated(x,y,height, width, color, rotation):
    # calculate the rotation in radians
    rot_radians = rotation

    # calculate the points around the center of the rectangle, taking width and height into account
    angle = math.atan2(height / 2, width / 2)
    angles = [angle, -angle + math.pi, angle + math.pi, -angle]
    radius = math.sqrt((height / 2)**2 + (width / 2)**2)

    # create a numpy array of the points
    points = np.array([
        [x + radius * math.cos(angle + rot_radians), y + radius * math.sin(angle + rot_radians)]
        for angle in angles
    ])

    # draw the polygon
    pygame.draw.polygon(window, color, points)

def PickRandomPointAndMove():
    force = 0.05
    a=random.randint(0,2)
    b=random.randint(0,len(specs[a])-1)
    picked = specs[a][b]
    slope = math.tan(math.radians(random.randint(0,360)))
    vector = np.array([slope, 1])
    magnitude = np.linalg.norm(vector)
    normV = (vector/magnitude)*force
    OX=picked.body.position.x
    forcex=picked.body.position.x
    forcey=picked.body.position.y
    space.remove(picked)
    del specs[a][b]
    while WIDTH>forcex>0 and HEIGHT>forcey>0:
        forcex+=random.randint(0,200)/60
        forcey+=(OX-forcex)*slope
        for body in space.bodies:
            body.apply_impulse_at_world_point(normV.tolist(),(forcex,forcey))

def CreateSpecs():
    size = 20
    mass = 10.0
    moment = pymunk.moment_for_box(mass, (size, size))
    body=pymunk.Body(mass,moment*2,body_type = pymunk.Body.DYNAMIC)
    body.position = (random.randint(int(SWidth/2),WIDTH-int(SWidth/2)),random.randint(int(SHeight/2),HEIGHT-int(SHeight/2)))
    body.angle = math.radians(random.randint(0,360))
    body.friction = 0.5
    shape = pymunk.Poly.create_box(body,(SWidth,SHeight))
    space.add(body,shape)
    return shape
def clearDuplicates():
    global blenderspecs
    collection = bpy.data.collections['duplicates']
    for obj in list(collection.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    blenderspecs=[[],[],[]]
def SpawnObjects():
    global blenderspecs, specs
    for a in range(3):
        for b in specs[a]:
            new_obj = bpy.data.objects.new("SPEC", baseCol[a].data)
            new_obj.location = (b.body.position.x/(SIZE*2.6), (-b.body.position.y)/(SIZE*2.6),0)
            new_obj.rotation_euler = (0,0,-b.body.angle)
            bpy.data.collections["duplicates"].objects.link(new_obj)
            blenderspecs[a].append(new_obj)
    bpy.context.view_layer.update()
    frame_number=random.randint(0,81)
    bpy.context.scene.frame_set(frame_number)
def setToZero():
    for a in specs:
        for b in a:
            b.body.velocity = (0, 0)
    
def InitSpecs():
    for c in range(len(specs)):
        for i in range(20):
            specs[c].append(CreateSpecs())

def DrawCircle():
    for i, ColL in enumerate(specs):
        for spec in ColL:
            posX = int(spec.body.position.x)
            posY = int(spec.body.position.y)
            #print(spec.body.angle)
            rectRotated(posX,posY,SHeight-BORDER,SWidth-BORDER,colors[i],spec.body.angle)
            #pygame.draw.rect(window,colors[i],(posX,posY,SWidth,SHeight),0)
def add_walls(space):
    static_body = space.static_body
    # Define the four walls
    walls = [
        pymunk.Segment(static_body, (0, 0), (0, HEIGHT), 1),
        pymunk.Segment(static_body, (0, 0), (WIDTH, 0), 1),
        pymunk.Segment(static_body, (WIDTH, 0), (WIDTH, HEIGHT), 1),
        pymunk.Segment(static_body, (0, HEIGHT), (WIDTH, HEIGHT), 1)
    ]
    # Set properties for the walls
    for wall in walls:
        wall.friction = 0.8
        wall.elasticity = 0.99
        space.add(wall)
        
setup()
clearDuplicates()
if TEST:
    pygame.init()
    clock = pygame.time.Clock()
    window = pygame.display.set_mode((WIDTH,HEIGHT))

    while time < SIMSTEPS:
        for Event in pygame.event.get():
            if Event.type == pygame.QUIT:
                pygame.quit()
        window.fill((217,217,217))
        DrawCircle()
        space.step(1/50)
        pygame.display.update()
        clock.tick(120)
        time+=1/50
        if(time>SIMSTEPS-0.1 and ammount>0):
            clearDuplicates()
            SpawnObjects()
            PickRandomPointAndMove()
            ammount-=1
            time=0
            setToZero()
    pygame.quit()
else:
    for scene in range(NUMSCENES):
        while time < SIMSTEPS:
            space.step(1/50)
            time+=1/50
            if(time>SIMSTEPS-0.1 and ammount>0):
                RandomPosition()
                SpawnObjects()
                
                bpy.context.scene.render.filepath = filepath + str(scene) + '_' + str(ammount)
                bpy.ops.render.render(write_still=True)
                writeToFile()
                
                clearDuplicates()
                PickRandomPointAndMove()
                ammount-=1
                time=0
                setToZero()
        setup()
        time=0
bpy.ops.wm.quit_blender()