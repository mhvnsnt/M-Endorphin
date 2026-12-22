# Lane A vendor probe — runs inside vendor PhySim project (Godot 4.6 headless).
# Instantiates vendor ragdoll + floor scenes, steps physics, prints numbers.
# — Muse Cape (lane A vendor)
extends SceneTree

func _collect(n: Node, out: Array) -> void:
	if n is PhysicalBone3D or n is RigidBody3D:
		out.append(n)
	for c in n.get_children():
		_collect(c, out)

func _initialize() -> void:
	var floor_scene: PackedScene = load("res://Physics Objects/Floor/floor.tscn")
	var rag_scene: PackedScene = load("res://Physics Objects/Ragdoll/ragdoll_final_backup.tscn")
	print("PROBE floor_loaded=", floor_scene != null, " ragdoll_loaded=", rag_scene != null)
	if floor_scene:
		root.add_child(floor_scene.instantiate())
	# vendor floor is CSG visual (use_collision unset) — add probe static ground
	var ground := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(50, 1, 50)
	cs.shape = box
	cs.position = Vector3(0, -0.5, 0)
	ground.add_child(cs)
	root.add_child(ground)
	var rag: Node = null
	if rag_scene:
		rag = rag_scene.instantiate()
		if rag is Node3D:
			(rag as Node3D).position = Vector3(0, 3, 0)
		root.add_child(rag)
	var bodies: Array = []
	if rag:
		_collect(rag, bodies)
	print("PROBE bodies=", bodies.size())
	_run(rag, bodies)

func _run(rag: Node, bodies: Array) -> void:
	await physics_frame
	await physics_frame
	for b in bodies.slice(0, 5):
		print("PROBE body ", b.name, " y0=", snappedf((b as Node3D).global_position.y, 0.001))
	var sim = rag.get_node_or_null("metarig/Skeleton3D/PhysicalBoneSimulator3D")
	print("PROBE simulator=", sim != null)
	if sim:
		sim.physical_bones_start_simulation()
	for i in 240:
		await physics_frame
	var finite := 0
	var ys: Array = []
	for b in bodies:
		var p: Vector3 = (b as Node3D).global_position
		if is_finite(p.x) and is_finite(p.y) and is_finite(p.z):
			finite += 1
		ys.append(snappedf(p.y, 0.001))
	ys.sort()
	print("PROBE frames=240 finite=", finite, "/", bodies.size())
	if ys.size():
		print("PROBE y_min=", ys[0], " y_median=", ys[ys.size() / 2], " y_max=", ys[-1])
	print("PROBE gravity=", ProjectSettings.get_setting("physics/3d/default_gravity"), " engine=", ProjectSettings.get_setting("physics/3d/physics_engine"))
	quit(0 if bodies.size() > 0 and finite == bodies.size() else 2)
