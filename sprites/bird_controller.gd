extends AIController2D

const PLAY_WIDTH := 1150.0
const PLAY_HEIGHT := 650.0
const FLAP_SPEED := 400.0

var flap_requested := false

# Your moving body is a sibling of this controller.
@onready var bird: CharacterBody2D = $"../CharacterBody2D"

# Training rounds (episodes) end after reset_after physics steps,
# even if the bird has not crashed. Set reset_after in the Inspector.
func _physics_process(_delta: float) -> void:
	if heuristic == "human":
		return
	n_steps += 1
	if n_steps > reset_after and not needs_reset:
		done = true
		needs_reset = true

# OBSERVATIONS: the numbers the AI receives before every decision.
func get_obs() -> Dictionary:
	# Default target when there are no pipes
	var gap_offset := Vector2(PLAY_WIDTH, 0.0)
	var nearest_distance := INF

	# Get each pipe in the game from the group
	for pipe in get_tree().get_nodes_in_group("pipes"):
		# Grab the marker in the middle of the pipe's gap
		var marker: Marker2D = pipe.get_node("GapCenter")
		var offset: Vector2 = marker.global_position - bird.global_position

		# Keep observing this pipe until the bird clears it.
		# About 85 pixels covers the pipe half-width + bird radius.
		if offset.x < -85.0:
			continue

		if offset.x < nearest_distance:
			nearest_distance = offset.x
			gap_offset = offset

	return {
		"obs": [
			# How far ahead the next pipe is
			gap_offset.x / PLAY_WIDTH,
		]
	}

# To flap or not to flap! 0 == do nothing, 1 == flap
# "size": 2 means there are 2 choices
func get_action_space() -> Dictionary:
	return {
		"flap": {
			"size": 2,
			"action_type": "discrete",
		}
	}

# The plugin calls set_action() when an action arrives from Python. The controller stores whether the bird should flap.
# The name "flap" must match the name in get_action_space().
func set_action(action) -> void:
	flap_requested = action["flap"] == 1

func get_reward() -> float:
	return reward
