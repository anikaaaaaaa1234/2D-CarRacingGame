2D Car Racing — PyOpenGL

Inspired by classic top-down racing visuals!!

This is a lightweight, smooth, and interactive visual game prototype built using the software library PyOpenGL and the window toolkit GLUT.
You control a car that drives on a scrolling road while avoiding randomly spawning obstacles.

~Features Implemented~

Left/Right Arrow Keys → move the car horizontally

Speed Adjust with A / D → increase or decrease movement speed

Collision Detection (AABB hitboxes) → obstacles trigger Game Over

Infinite Scrolling Road → dashed lane dividers animate continuously

Score Counter → increases gradually as you survive

Restart → press R after Game Over

Quit → press ESC or close the window


~Game Overview~

This is a simple 2D car-racing prototype built with PyOpenGL. You control one car at the bottom of the screen and move it left or right between 3 lanes. Obstacles appear at the top and keep falling down. The road has green sides (grass look) and white dashed lane lines move down so it feels like your car is driving forward.While you avoid the obstacles, your score increases slowly. The longer you survive, the bigger the score gets. The game also lets you reduce your car’s movement speed by pressing D but it has a minimum limit so the car never becomes too slow. You can increase speed again with A. If your car touches any falling obstacle, the game shows Game Over and the score stops increasing.

After game over, you can restart with R or quit the game by pressing ESC or closing the window.