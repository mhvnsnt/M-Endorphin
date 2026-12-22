extends Node3D
## Lane 2 in-engine proof (authored here, no vendor code): two 15-body
## pin-jointed ragdolls under Godot 4.6 + Jolt Physics, matching the
## vendored PhySim project's engine settings. Attacker charges at the
## playable spear speed (5.1 m/s) into a standing defender; PhySim-style
## environment presets (vacuum / atmosphere / fluid) set drag + buoyancy.
## Run: godot --headless --path . -- env=atmosphere   (exit 0 = PASS)

const JOINTS := ["pelvis", "chest", "head", "shL", "elL", "haL", "shR", "elR",
	"haR", "hipL", "kneeL", "footL", "hipR", "kneeR", "footR"]
const MASS := {"pelvis": 3.2, "chest": 3.0, "head": 1.1, "shL": 0.8, "elL": 0.55,
	"haL": 0.4, "shR": 0.8, "elR": 0.55, "haR": 0.4, "hipL": 1.0, "kneeL": 0.7,
	"footL": 0.5, "hipR": 1.0, "kneeR": 0.7, "footR": 0.5}
const OFFSET := {"pelvis": Vector3(0, 0, 0), "chest": Vector3(0, 0.45, 0),
	"head": Vector3(0, 0.85, 0), "shL": Vector3(-0.25, 0.35, 0),
	"elL": Vector3(-0.5, 0.1, 0), "haL": Vector3(-0.65, -0.15, 0),
	"shR": Vector3(0.25, 0.35, 0), "elR": Vector3(0.5, 0.1, 0),
	"haR": Vector3(0.65, -0.15, 0), "hipL": Vector3(-0.15, -0.45, 0),
	"kneeL": Vector3(-0.18, -0.85, 0), "footL": Vector3(-0.18, -1.2, 0),
	"hipR": Vector3(0.15, -0.45, 0), "kneeR": Vector3(0.18, -0.85, 0),
	"footR": Vector3(0.18, -1.2, 0)}
const LINKS := [["pelvis", "chest"], ["chest", "head"], ["chest", "shL"],
	["shL", "elL"], ["elL", "haL"], ["chest", "shR"], ["shR", "elR"],
	["elR", "haR"], ["pelvis", "hipL"], ["hipL", "kneeL"], ["kneeL", "footL"],
	["pelvis", "hipR"], ["hipR", "kneeR"], ["kneeR", "footR"]]
const ENVS := {"vacuum": {"damp": 0.0, "gravity_scale": 1.0},
	"atmosphere": {"damp": 0.05, "gravity_scale": 1.0},
	"fluid": {"damp": 1.2, "gravity_scale": 0.3}}
const FRAMES := 240

var env_name := "atmosphere"
var atk: Dictionary = {}
var def: Dictionary = {}
var frame := 0
var def_start_x := 0.0
var contact_frame := -1
var samples: Array = []

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("env="):
			env_name = a.trim_prefix("env=")
	if not ENVS.has(env_name):
		env_name = "atmosphere"
	_make_floor()
	atk = _make_ragdoll("atk", Vector3(-2.0, 1.35, 0), 5.1, 2, 1 | 4)
	def = _make_ragdoll("def", Vector3(0.5, 1.35, 0), 0.0, 4, 1 | 2)
	def_start_x = (def["pelvis"] as RigidBody3D).global_position.x
	print("PROOF_START env=%s engine=%s physics=%s bodies=%d" % [env_name,
		Engine.get_version_info().get("string", "?"),
		ProjectSettings.get_setting("physics/3d/physics_engine", "?"),
		atk.size() + def.size()])

func _make_floor() -> void:
	var floor_body := StaticBody3D.new()
	floor_body.name = "floor"
	floor_body.collision_layer = 1
	floor_body.collision_mask = 0
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(30, 0.2, 30)
	shape.shape = box
	shape.position = Vector3(0, -0.1, 0)
	floor_body.add_child(shape)
	add_child(floor_body)

func _make_ragdoll(prefix: String, origin: Vector3, vx: float,
		layer: int, mask: int) -> Dictionary:
	var bodies: Dictionary = {}
	var env: Dictionary = ENVS[env_name]
	for j in JOINTS:
		var b := RigidBody3D.new()
		b.name = prefix + "_" + j
		b.mass = MASS[j]
		b.collision_layer = layer
		b.collision_mask = mask
		b.linear_damp = env["damp"]
		b.angular_damp = env["damp"]
		b.gravity_scale = env["gravity_scale"]
		var mat := PhysicsMaterial.new()
		mat.friction = 0.8
		mat.bounce = 0.05
		b.physics_material_override = mat
		var cs := CollisionShape3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.16 if j in ["pelvis", "chest"] else 0.09
		cap.height = 0.36
		cs.shape = cap
		b.add_child(cs)
		b.position = origin + OFFSET[j]
		add_child(b)
		b.linear_velocity = Vector3(vx, 0, 0)
		bodies[j] = b
	for link in LINKS:
		var a: RigidBody3D = bodies[link[0]]
		var c: RigidBody3D = bodies[link[1]]
		var joint := PinJoint3D.new()
		joint.name = prefix + "_joint_" + link[0] + "_" + link[1]
		joint.position = (a.position + c.position) * 0.5
		add_child(joint)
		joint.node_a = a.get_path()
		joint.node_b = c.get_path()
	return bodies

func _physics_process(_delta: float) -> void:
	frame += 1
	var ap: Vector3 = (atk["pelvis"] as RigidBody3D).global_position
	var dp: Vector3 = (def["pelvis"] as RigidBody3D).global_position
	if contact_frame < 0 and absf(dp.x - def_start_x) > 0.05:
		contact_frame = frame
	if frame % 30 == 0 or frame == FRAMES:
		samples.append({"frame": frame, "atk_pelvis": [ap.x, ap.y, ap.z],
			"def_pelvis": [dp.x, dp.y, dp.z]})
	if frame >= FRAMES:
		var finite := true
		for fig in [atk, def]:
			for j in JOINTS:
				var p: Vector3 = (fig[j] as RigidBody3D).global_position
				if not (is_finite(p.x) and is_finite(p.y) and is_finite(p.z)):
					finite = false
		var def_dx := dp.x - def_start_x
		# Fluid drag/buoyancy legitimately softens the drive; vacuum is hardest.
		var need := 0.15 if env_name == "fluid" else 0.3
		var ok := finite and contact_frame > 0 and def_dx > need \
			and ap.x > -2.0 + 1.0 and dp.y > -0.5
		print("RESULT " + JSON.stringify({"env": env_name, "frames": frame,
			"contact_frame": contact_frame, "atk_pelvis": [ap.x, ap.y, ap.z],
			"def_pelvis": [dp.x, dp.y, dp.z], "def_dx": def_dx,
			"finite": finite, "samples": samples, "pass": ok}))
		print(("PASS" if ok else "FAIL") +
			" godot4.6-jolt ragdoll spear env=" + env_name)
		get_tree().quit(0 if ok else 1)
