import turtle
import threading
import time
import random

# ==========================================
# CONFIGURACIÓN DE LA PANTALLA (ESTÉTICA HACKER)
# ==========================================
win = turtle.Screen()
win.title("Simulador de Seguridad CAN Bus - Demo Clase")
win.bgcolor("black")
win.setup(width=900, height=600)
win.tracer(0) # Desactivamos animación automática para control manual

# --- ELEMENTOS VISUALES ---

# 1. El Robot (Coche)
robot = turtle.Turtle()
robot.shape("square")
robot.shapesize(2.5, 2.5) # Más grande para que se vea bien
robot.color("#00FF00")    # Verde Hacker
robot.penup()
robot.goto(-350, 0)

# 2. El Muro (Peligro)
muro = turtle.Turtle()
muro.shape("square")
muro.shapesize(8, 1) 
muro.color("red")
muro.penup()
muro.goto(250, 0)

# 3. Panel de Información (HUD)
hud = turtle.Turtle()
hud.hideturtle()
hud.color("white")
hud.penup()
hud.goto(0, 220)

# --- VARIABLES DEL SISTEMA ---
# Simulamos un Buffer de CAN Bus (La cola de mensajes)
bus_de_datos = [] 
velocidad_robot = 4
distancia_seguridad = 80 # Metros antes del muro para frenar

# Variables de control
ataque_activo = False
sistema_frenado = False
colision = False

# ==========================================
# LAS FUNCIONES (EL CEREBRO)
# ==========================================

# HILO 1: EL SENSOR (LIDAR)
# Vigila la distancia y manda mensajes al bus
def sensor_lidar():
    global bus_de_datos
    while True:
        if not colision:
            distancia_al_muro = 250 - robot.xcor()
            
            # Si estamos cerca, GRITAMOS al bus que pare
            if distancia_al_muro < distancia_seguridad:
                # Mensaje de ALTA PRIORIDAD (ID 0)
                bus_de_datos.append({"id": 0, "msg": "FRENAR_EMERGENCIA"})
            else:
                bus_de_datos.append({"id": 100, "msg": "TODO_OK"})
            
            time.sleep(0.05) # Frecuencia del sensor (20Hz)

# HILO 2: EL HACKER (TU CÓDIGO MALIGNO)
# Este es el que enseñas a los alumnos
def hacker_injection():
    global bus_de_datos
    while True:
        if ataque_activo and not colision:
            # ATAQUE DOS: Inundación de mensajes
            # Enviamos 50 mensajes basura por cada mensaje real
            for _ in range(50):
                bus_de_datos.append({"id": 0, "msg": "BASURA_DATOS_RUIDO"})
            time.sleep(0.01) # Velocidad de inyección brutal
        else:
            time.sleep(0.1)

# HILO 3: LA CPU DEL COCHE
# Intenta leer los mensajes y reaccionar
def cpu_coche():
    global velocidad_robot, sistema_frenado, bus_de_datos
    
    capacidad_proceso = 10 # La CPU solo puede leer 10 mensajes por ciclo
    
    while True:
        if len(bus_de_datos) > 0:
            mensajes_leidos = 0
            
            # La CPU intenta vaciar la cola, pero tiene un límite
            while len(bus_de_datos) > 0 and mensajes_leidos < capacidad_proceso:
                mensaje = bus_de_datos.pop(0) # FIFO (El primero que entra es el primero que sale)
                mensajes_leidos += 1
                
                # Lógica de control
                if mensaje["msg"] == "FRENAR_EMERGENCIA":
                    sistema_frenado = True
            
            # Retraso simulado de procesamiento
            time.sleep(0.02)
        else:
            time.sleep(0.01)

# ==========================================
# CONTROLES Y BUCLE PRINCIPAL
# ==========================================

def toggle_ataque():
    global ataque_activo
    ataque_activo = not ataque_activo

def reiniciar():
    global robot, velocidad_robot, sistema_frenado, colision, bus_de_datos, ataque_activo
    robot.goto(-350, 0)
    robot.color("#00FF00")
    velocidad_robot = 4
    sistema_frenado = False
    colision = False
    ataque_activo = False
    bus_de_datos = []

# Conectar teclado
win.listen()
win.onkeypress(toggle_ataque, "space")
win.onkeypress(reiniciar, "r")

# Iniciar los hilos en segundo plano
t1 = threading.Thread(target=sensor_lidar, daemon=True)
t2 = threading.Thread(target=hacker_injection, daemon=True)
t3 = threading.Thread(target=cpu_coche, daemon=True)

t1.start()
t2.start()
t3.start()

# Bucle visual (Main Loop)
while True:
    # 1. Física
    if not sistema_frenado and not colision:
        robot.forward(velocidad_robot)
    
    # 2. Detectar Choque
    if robot.xcor() > 230:
        colision = True
        robot.color("red")
    
    # 3. Dibujar textos (HUD)
    hud.clear()
    latencia = len(bus_de_datos) # Cuántos mensajes hay esperando
    
    # Texto de estado
    estado_texto = "SISTEMA SEGURO"
    color_texto = "green"
    
    if ataque_activo:
        estado_texto = "⚠️ BAJO ATAQUE HACKER ⚠️"
        color_texto = "red"
    
    hud.color(color_texto)
    hud.write(f"ESTADO: {estado_texto}\n"
              f"LATENCIA (Mensajes en cola): {latencia}\n"
              f"[ESPACIO] = Atacar/Parar  |  [R] = Reiniciar", 
              align="center", font=("Courier", 18, "bold"))

    if colision:
        hud.goto(0, 0)
        hud.color("red")
        hud.write("¡ACCIDENTE FATAL!\nFallo por Latencia", align="center", font=("Arial", 30, "bold"))
        hud.goto(0, 220)

    win.update()
    time.sleep(0.01)