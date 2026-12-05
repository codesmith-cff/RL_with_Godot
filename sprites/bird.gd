extends Node2D

# The bird's moving body is the CharacterBody2D child node.
@onready var bird: CharacterBody2D = $CharacterBody2D
# The AI controller decides when the bird flaps during training.
@onready var ai_controller = $AIController2D
@onready var starting_position: Vector2 = bird.position

# How fast the bird moves upward when it flaps.
@export var jump_velocity = 100

var dead := false
# Get the project's default gravity value.
var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity")

func _ready() -> void:
	ai_controller.init(self)


func _physics_process(delta: float) -> void:
	# When an episode has ended, start a new one.
	if ai_controller.needs_reset:
		if ai_controller.heuristic == "human" or not ai_controller.done:
			get_parent().reset_game()
		return

	if dead:
		return

	# REWARD: a small reward for every moment the bird stays alive.
	ai_controller.reward += 0.1 * delta

	# Decide whether to flap: the keyboard decides when a human plays,
	# and the AI decides during training.
	var should_flap := false
	if ai_controller.heuristic == "human":
		should_flap = Input.is_action_just_pressed("ui_accept")
	else:
		should_flap = ai_controller.flap_requested
	ai_controller.flap_requested = false

	# ---------------- YOUR CODE STARTS HERE ----------------
	# 1. Pull the bird down: add gravity to its vertical velocity.
	#    (Hint: it works just like gravity on your Unit 1 player.)
	# 2. If should_flap is true, set the bird's vertical velocity
	#    so that it moves up. Use jump_velocity.
	# 3. Move the bird with move_and_slide().
	#
	# Remember: the moving body is called "bird" in this script,
	# so use bird.velocity and bird.move_and_slide().

	# ----------------- YOUR CODE ENDS HERE -----------------

	# The bird crashes if it falls below the screen.
	if bird.global_position.y > 650.0:
		die()


# Called when the bird hits a pipe or falls below the screen.
func die() -> void:
	if dead:
		return

	dead = true
	bird.velocity = Vector2.ZERO
	ai_controller.flap_requested = false
	# REWARD: a penalty for crashing.
	ai_controller.reward -= 1.0
	ai_controller.done = true
	ai_controller.needs_reset = true

	get_parent().stop_game()

func reset_bird() -> void:
	bird.position = starting_position
	bird.velocity = Vector2.ZERO
	dead = false

	ai_controller.reset()
	ai_controller.done = false
	ai_controller.reward = 0.0
	ai_controller.flap_requested = false
