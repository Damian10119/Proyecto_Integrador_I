import pygame
import math
import random

# Inicialización de Pygame
pygame.init()

# Configuración de la pantalla
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Escape del Laberinto Matemático")

game_icon = pygame.image.load("logo.png")  # Icono para la pantalla de juego
game_over_bg = pygame.image.load("over.png")  # Fondo para game over
win_bg = pygame.image.load("win.png")  # Fondo para pantalla de victoria
# Ajustar tamaño del icono
game_icon = pygame.transform.scale(game_icon, (50, 50))

# Colores
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
GRAY = (200, 200, 200)

# Fuente personalizada (letras más pequeñas)
font_title = pygame.font.SysFont("Courier", 40, bold=True)
font_text = pygame.font.SysFont("Arial", 20)
font_question = pygame.font.SysFont("Arial", 18)

# Gravedad
g = 9.8

# Variables del personaje
initial_x, initial_y = 100, 500
velocity = 50
angle = 45
projectile_active = False
trajectory = []
score = 0
attempts = 10
maze_level = 1
question_active = False  # Para mostrar la pregunta

# Banco amplio de preguntas de álgebra y matemáticas
questions_bank = {
    # Nivel 1 - Preguntas básicas
    1: [
        {"question": "¿Cuánto es 7 x 8?", "options": ["54", "56", "58"], "answer": 1},
        {"question": "¿Cuál es el área de un cuadrado de lado 5?", "options": ["20", "25", "30"], "answer": 1},
        {"question": "¿Cuánto es 15 + 26?", "options": ["41", "42", "40"], "answer": 0},
        {"question": "¿Cuál es la raíz cuadrada de 16?", "options": ["2", "8", "4"], "answer": 2},
        {"question": "¿Cuánto es 30 ÷ 6?", "options": ["5", "6", "4"], "answer": 0},
        {"question": "¿2 + 2 * 2?", "options": ["8", "6", "4"], "answer": 1},
        {"question": "¿Raíz cuadrada de 81?", "options": ["7", "8", "9"], "answer": 2},
        {"question": "¿Qué es un número primo?", "options": ["Divisible por 1 y sí mismo", "Par", "Multiplo de 3"], "answer": 0}
    ],
    
    # Nivel 2 - Preguntas intermedias
    2: [
        {"question": "¿Cuánto es 2⁴?", "options": ["8", "16", "12"], "answer": 1},
        {"question": "¿Área de un triángulo de base 6 y altura 4?", "options": ["12", "24", "8"], "answer": 0},
        {"question": "¿Cuál es el 20% de 200?", "options": ["40", "20", "50"], "answer": 0},
        {"question": "¿Perímetro de un cuadrado de lado 8?", "options": ["24", "32", "16"], "answer": 1},
        {"question": "¿Cuánto es (-3) × (-4)?", "options": ["12", "-12", "7"], "answer": 0},
        {"question": "¿Cuánto es 5! (factorial de 5)?", "options": ["120", "25", "60"], "answer": 0},
        {"question": "¿Ecuación de una recta?", "options": ["y = mx + b", "y = x^2", "y = ax^2 + bx + c"], "answer": 0}
    ],
    
    # Nivel 3 - Preguntas avanzadas
    3: [
        {"question": "¿Derivada de x²?", "options": ["2x", "x", "x²"], "answer": 0},
        {"question": "¿Valor de π redondeado a 2 decimales?", "options": ["3.14", "3.12", "3.16"], "answer": 0},
        {"question": "¿Cuál es sen(30°)?", "options": ["0.5", "1", "0.866"], "answer": 0},
        {"question": "¿Cuál es log₁₀(100)?", "options": ["2", "10", "1"], "answer": 0},
        {"question": "¿Cuánto es √25 + √16?", "options": ["9", "11", "10"], "answer": 1},
        {"question": "¿Determinante de [[2,1],[4,3]]?", "options": ["2", "-2", "5"], "answer": 1},
        {"question": "¿Suma de los ángulos internos de un triángulo?", "options": ["180°", "90°", "360°"], "answer": 0},
        {"question": "¿Área de un círculo con radio 3?", "options": ["9π", "6π", "3π"], "answer": 0}
    ],
    
    # Nivel 4 - Preguntas más complejas
    4: [
        {"question": "¿Qué es i²?", "options": ["1", "-1", "i"], "answer": 1},
        {"question": "¿MCM de 12 y 18?", "options": ["36", "72", "24"], "answer": 0},
        {"question": "¿Factorial de 4?", "options": ["24", "12", "16"], "answer": 0},
        {"question": "¿Cos(60°)?", "options": ["0.5", "0.866", "0"], "answer": 0},
        {"question": "¿(2 + 3i)(1 - i)?", "options": ["5 + i", "2 - i", "1 + 2i"], "answer": 0},
        {"question": "¿Derivada de x^3?", "options": ["3x^2", "x^2", "x^3"], "answer": 0},
        {"question": "¿Integral de 2x?", "options": ["x^2", "2x^2", "x"], "answer": 0}
    ]
}

used_questions = []  # Para evitar preguntas repetidas en el mismo ciclo

def get_new_question(level):
    """
    Obtiene una pregunta aleatoria del nivel actual
    """
    difficulty = min(4, (level // 3) + 1)  # Cada 3 niveles aumenta la dificultad
    return random.choice(questions_bank[difficulty])

# Inicialización de la primera pregunta
current_question = get_new_question(1)  # Comenzar con nivel 1



def calculate_trajectory(v, theta):
    """ Calcula los puntos de la trayectoria del proyectil """
    theta = math.radians(theta)
    points = []
    t = 0
    dt = 0.1
    while True:
        x = initial_x + v * math.cos(theta) * t
        y = initial_y - (v * math.sin(theta) * t - 0.5 * g * t ** 2)
        if y > HEIGHT or x > WIDTH:
            break
        points.append((int(x), int(y)))
        t += dt
    return points

def check_collision():
    """ Verifica si el proyectil alcanzó el objetivo """
    for point in trajectory:
        if abs(point[0] - goal_x) < 15 and abs(point[1] - goal_y) < 15:
            return True
    return False

def calculate_score(shots_used, current_level, answer_attempts):
    """
    Calcula la puntuación basada en múltiples factores
    Args:
        shots_used (int): Número de disparos utilizados
        current_level (int): Nivel actual del jugador
        answer_attempts (int): Intentos de respuesta
        
    Returns:
        int: Puntuación calculada
    """
    base_score = 20  # Puntuación base
    
    # Bonificación por nivel (cada nivel suma 5 puntos extra)
    level_bonus = current_level * 5
    
    # Penalización por disparos (cada disparo resta 2 puntos)
    shot_penalty = shots_used * 2
    
    # Penalización por intentos de respuesta (cada intento fallido resta 3 puntos)
    answer_penalty = (answer_attempts - 1) * 3
    
    # Cálculo final
    final_score = base_score + level_bonus - shot_penalty - answer_penalty
    
    # Asegurar que la puntuación no sea menor a 5 puntos
    return max(5, final_score)

# Variables globales necesarias
shots_count = 0  # Contador de disparos
answer_attempts = 1  # Contador de intentos de respuesta

def draw_game():
    """ Dibuja los elementos en la pantalla """
    screen.fill(WHITE)
    
    # Título en dos líneas
    title_line1 = font_title.render("Escape del Laberinto", True, BLACK)
    title_line2 = font_title.render("Matemático", True, BLACK)
    
    # Centrar y posicionar cada línea
    screen.blit(title_line1, (WIDTH // 2 - title_line1.get_width() // 2, 10))
    screen.blit(title_line2, (WIDTH // 2 - title_line2.get_width() // 2, 45))  # Ajusta este número para el espaciado vertical
    
    screen.blit(game_icon, (10, 10))  # Icono en la esquina superior izquierda
    
    pygame.draw.circle(screen, GREEN, (goal_x, goal_y), 15)  # Objetivo
    pygame.draw.circle(screen, BLUE, (initial_x, initial_y), 10)  # Punto de disparo

    if projectile_active:
        for point in trajectory:
            pygame.draw.circle(screen, RED, point, 2)

    for point in default_trajectory:
        pygame.draw.circle(screen, YELLOW, point, 1)  # Guía de disparo

    draw_text(f"Ángulo: {angle}°", 10, 270)
    draw_text(f"Velocidad: {velocity} m/s", 10, 310)
    draw_text(f"Puntuación: {score}", 10, 350)
    draw_text(f"Intentos restantes: {attempts}", 10, 390)
    draw_text(f"Nivel: {maze_level}", 10, 430)
    draw_text(f"Tiempo: {int(timer)}", WIDTH - 100, 10)

    if question_active:
        pygame.draw.rect(screen, GRAY, (10, 180, 780, 200), border_radius=10)  
        question_surface = font_question.render(f"Pregunta: {current_question['question']}", True, BLACK)
        screen.blit(question_surface, (20, 200))

        for i, option in enumerate(current_question["options"]):
            option_surface = font_question.render(f"{i+1}. {option}", True, BLACK)
            screen.blit(option_surface, (20, 240 + i * 30))

    pygame.display.flip()

def draw_text(text, x, y):
    """ Dibuja texto en la pantalla """
    text_surface = font_text.render(text, True, BLACK)
    screen.blit(text_surface, (x, y))

def reset_game():
    """ Reinicia el juego sin afectar el temporizador """
    global attempts, score, maze_level, game_started, projectile_active, question_active, goal_x, goal_y, current_question
    score = 0
    attempts = 5
    maze_level = 1
    projectile_active = False
    question_active = False
    goal_x = random.randint(400, 750)  # Nueva posición X aleatoria
    goal_y = random.randint(200, 500)  # Nueva posición Y aleatoria
    current_question = get_new_question(1)

def show_game_over():
    """ Muestra la pantalla de game over con fondo """
    global running, timer, game_started
    
    # Dibujar el fondo
    screen.blit(game_over_bg, (0, 0))
    
    game_over_surface = font_title.render("GAME OVER", True, RED)
    retry_surface = font_text.render("Presiona Enter para volver al inicio", True, BLACK)  # Cambiado a blanco para mejor visibilidad

    screen.blit(game_over_surface, (WIDTH // 2 - game_over_surface.get_width() // 2, HEIGHT // 2 - 50))
    screen.blit(retry_surface, (WIDTH // 2 - retry_surface.get_width() // 2, HEIGHT // 2 + 50))
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    waiting = False
                    timer = 60
                    game_started = False  # Esto hará que vuelva a la pantalla inicial
    
    reset_game()



def check_answer(answer):
    """ Verifica la respuesta y actualiza nivel, puntuación e intentos """
    global score, maze_level, question_active, current_question, attempts, goal_x, goal_y, shots_count, answer_attempts
    
    if answer == current_question["answer"]:
        # Calcular puntuación con el nuevo sistema
        points = calculate_score(shots_count, maze_level, answer_attempts)
        score += points
        
        # Mostrar puntos ganados
        print(f"¡Correcto! +{points} puntos")
        
        # Resetear contadores para la siguiente ronda
        shots_count = 0
        answer_attempts = 1
        
        # Actualizar nivel y configuración
        maze_level += 1
        question_active = False
        current_question = get_new_question(maze_level)
        attempts = 5
        goal_x = random.randint(400, 750)
        goal_y = random.randint(200, 500)
        return True
    else:
        answer_attempts += 1  # Incrementar contador de intentos fallidos
        return False

def show_win_screen():
    """ Muestra la pantalla de victoria con fondo """
    global running, timer, game_started
    
    # Dibujar el fondo
    screen.blit(win_bg, (0, 0))
    
    win_surface = font_title.render("¡FELICITACIONES!", True, GREEN)
    final_score = font_text.render(f"Puntuación Final: {score}", True, BLACK)  # Cambiado a blanco para mejor visibilidad
    retry_surface = font_text.render("Presiona Enter para volver al inicio", True, BLACK)

    screen.blit(win_surface, (WIDTH // 2 - win_surface.get_width() // 2, HEIGHT // 2 - 50))
    screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2))
    screen.blit(retry_surface, (WIDTH // 2 - retry_surface.get_width() // 2, HEIGHT // 2 + 50))
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    waiting = False
                    timer = 60
                    game_started = False  # Esto hará que vuelva a la pantalla inicial
    
    reset_game()



goal_x, goal_y = random.randint(400, 750), random.randint(200, 500)
default_trajectory = calculate_trajectory(velocity, angle)

# Cargar imagen de fondo de la pantalla de inicio
background = pygame.image.load("backgroundtemple2.png")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

# Pantalla de inicio
logo_inicio = pygame.image.load("proxy-image.png")  # Agrega tu imagen
logo_inicio = pygame.transform.scale(logo_inicio, (700, 200))  # Ajusta el tamaño según necesites

# Modifica la pantalla de inicio
game_started = False
while not game_started:
    screen.blit(background, (0, 0))  # Fondo existente
    
    # Agregar logo
    screen.blit(logo_inicio, (50, 50))  # Ajusta posición según necesites
    
    # Título principal
    title_surface = font_title.render("Escape del Laberinto Matemático", True, BLACK)
    screen.blit(title_surface, (WIDTH // 2 - title_surface.get_width() // 2, 280))
    
    # Texto adicional - puedes crear diferentes tamaños de fuente para diferentes textos
    font_subtitle = pygame.font.SysFont("times new roman", 30)
    font_instructions = pygame.font.SysFont("times new roman", 25)
    
    # Subtítulo
    subtitle_surface = font_subtitle.render("¡Aventúrate en el mundo de las matemáticas!", True, BLACK)
    screen.blit(subtitle_surface, (WIDTH // 2 - subtitle_surface.get_width() // 2, 350))
    
    # Instrucciones o texto adicional
    instructions1 = font_instructions.render("Usa las flechas para ajustar el ángulo y la velocidad", True, BLACK)
    instructions2 = font_instructions.render("Espacio para disparar", True, BLACK)
    instructions3 = font_instructions.render("Responde correctamente para avanzar", True, BLACK)
    
    # Posicionar las instrucciones
    screen.blit(instructions1, (WIDTH // 2 - instructions1.get_width() // 2, 400))
    screen.blit(instructions2, (WIDTH // 2 - instructions2.get_width() // 2, 430))
    screen.blit(instructions3, (WIDTH // 2 - instructions3.get_width() // 2, 460))
    
    # Texto para iniciar
    start_surface = font_text.render("Presiona Enter para empezar", True, BLACK)
    screen.blit(start_surface, (WIDTH // 2 - start_surface.get_width() // 2, 520))
    
    pygame.display.flip()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                game_started = True
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                game_started = True

# Bucle principal del juego
running = True
timer = 60  # Tiempo en segundos
clock = pygame.time.Clock()
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                angle = min(angle + 1, 90)
            elif event.key == pygame.K_DOWN:
                angle = max(angle - 1, 0)
            elif event.key == pygame.K_RIGHT:
                velocity = min(velocity + 1, 100)
            elif event.key == pygame.K_LEFT:
                velocity = max(velocity - 1, 10)
            elif event.key == pygame.K_SPACE and attempts > 0:
                projectile_active = True
                trajectory = calculate_trajectory(velocity, angle)
                shots_count += 1  # Incrementar contador de disparos
                if check_collision():
                    question_active = True
                attempts -= 1

            elif question_active:
                answer = event.key - pygame.K_1
                if 0 <= answer < 3:
                    check_answer(answer)
            if score >= 200:
                show_win_screen()


    if attempts <= 0 or timer <= 0:
            show_game_over()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        score = 0
                        attempts = 10
                        maze_level = 1
                        game_started = False
                        while not game_started:
                            screen.blit(background, (0, 0))  # Fondo de la pantalla de inicio
                            title_surface = font_title.render("Escape del Laberinto Matemático", True, BLACK)
                            screen.blit(title_surface, (WIDTH // 2 - title_surface.get_width() // 2, 100))
                            start_surface = font_text.render("Presiona Enter para empezar", True, BLACK)
                            screen.blit(start_surface, (WIDTH // 2 - start_surface.get_width() // 2, HEIGHT // 2))
                            pygame.display.flip()
                            for event in pygame.event.get():
                                if event.type == pygame.QUIT:
                                    pygame.quit()
                                    exit()
                                elif event.type == pygame.KEYDOWN:
                                    if event.key == pygame.K_RETURN:
                                        game_started = True


    # Actualizar el cronómetro
    if timer > 0:
        timer -= 1 / 60  # Decrementa el tiempo
    draw_game()
    clock.tick(60)


pygame.quit()


