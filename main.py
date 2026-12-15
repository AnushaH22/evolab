import pygame

# Window settings
WIDTH = 1100
HEIGHT = 700
FPS = 60

# Colors
BACKGROUND = (18, 22, 30)


def main():
    pygame.init()

    # Create the window
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("EvoLab - Artificial Life Simulator")

    clock = pygame.time.Clock()
    running = True

    # Main loop
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Draw the background
        screen.fill(BACKGROUND)

        # Update the screen
        pygame.display.flip()

        # Limit to 60 FPS
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
    
    