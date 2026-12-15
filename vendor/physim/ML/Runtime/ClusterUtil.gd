#Physics Simulation Environment - A Godot 4 physics sandbox with ragdolls,
#fluid dynamics, and a Blender-like editor interface.
#Copyright (C) 2026 Tricia Almeida
#Copyright (C) 2026 Ricky Dbritto
#Copyright (C) 2026 Steve Miranda
#Copyright (C) 2026 Dhruv Dalvi
#
#This program is free software: you can redistribute it and/or modify
#it under the terms of the GNU General Public License as published by
#the Free Software Foundation, either version 3 of the License, or
#(at your option) any later version.
#
#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.
#
#You should have received a copy of the GNU General Public License
#along with this program.  If not, see <https://www.gnu.org/licenses/>.

# ML/Runtime/ClusterUtil.gd
# Static helpers for XZ-plane proximity clustering (Sonata-II regime).
# No instance state. Call as ClusterUtil.cluster_by_xz(bodies).

class_name ClusterUtil
extends RefCounted

const XZ_RADIUS : float = 3.0    # metres
const MAX_CLUSTER_SIZE : int = 6  # = NMAX

# Returns Array of Arrays of RigidBody3D.
# Each inner array is one cluster, len ≤ MAX_CLUSTER_SIZE.
# Greedy single-pass — fast enough for ≤100 active objects.
static func cluster_by_xz(bodies: Array) -> Array:
	var clusters  : Array = []
	var assigned  : Dictionary = {}

	for body in bodies:
		if assigned.has(body): continue
		var cluster : Array = [body]
		assigned[body] = true

		for other in bodies:
			if assigned.has(other): continue
			if cluster.size() >= MAX_CLUSTER_SIZE: break
			var bp : Vector3= body.global_position
			var op : Vector3= other.global_position
			var d  := Vector2(bp.x - op.x, bp.z - op.z).length()
			if d <= XZ_RADIUS:
				cluster.append(other)
				assigned[other] = true

		clusters.append(cluster)
	return clusters
