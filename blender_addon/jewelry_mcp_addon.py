bl_info = {
    "name": "Jewelry MCP Server",
    "author": "Claude Code Integration",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Jewelry MCP",
    "description": "MCP Server for jewelry design with precise measurements",
    "category": "Interface",
}

import bpy
import bmesh
import socket
import threading
import json
import math
from mathutils import Vector, Matrix
from bpy.props import FloatProperty, IntProperty, BoolProperty, StringProperty

# ============================================================================
# JEWELRY-SPECIFIC OPERATORS
# ============================================================================

class JEWELRY_OT_scale_to_size(bpy.types.Operator):
    """Scale selected object to exact size in millimeters"""
    bl_idname = "jewelry.scale_to_size"
    bl_label = "Scale to Size (mm)"
    bl_options = {'REGISTER', 'UNDO'}

    target_size: FloatProperty(
        name="Target Size (mm)",
        description="Target size in millimeters",
        default=24.0,
        min=0.1,
        max=1000.0
    )

    dimension: bpy.props.EnumProperty(
        name="Dimension",
        items=[
            ('X', 'Width (X)', 'Scale based on X dimension'),
            ('Y', 'Depth (Y)', 'Scale based on Y dimension'),
            ('Z', 'Height (Z)', 'Scale based on Z dimension'),
            ('MAX', 'Maximum', 'Scale based on largest dimension'),
            ('DIAMETER', 'Diameter', 'Scale based on XY diameter (for round objects)'),
        ],
        default='DIAMETER'
    )

    def execute(self, context):
        obj = context.active_object
        if obj is None:
            self.report({'ERROR'}, "No active object selected")
            return {'CANCELLED'}

        # Get current dimensions in Blender units (meters by default)
        dims = obj.dimensions

        # Calculate current size based on selected dimension
        if self.dimension == 'X':
            current_size = dims.x * 1000  # Convert to mm
        elif self.dimension == 'Y':
            current_size = dims.y * 1000
        elif self.dimension == 'Z':
            current_size = dims.z * 1000
        elif self.dimension == 'MAX':
            current_size = max(dims) * 1000
        else:  # DIAMETER
            current_size = max(dims.x, dims.y) * 1000

        if current_size == 0:
            self.report({'ERROR'}, "Object has zero size")
            return {'CANCELLED'}

        # Calculate scale factor
        scale_factor = self.target_size / current_size

        # Apply uniform scale
        obj.scale *= scale_factor

        self.report({'INFO'}, f"Scaled to {self.target_size}mm (factor: {scale_factor:.4f})")
        return {'FINISHED'}


class JEWELRY_OT_scale_inner_circle(bpy.types.Operator):
    """Scale inner circle/hole to exact size"""
    bl_idname = "jewelry.scale_inner_circle"
    bl_label = "Scale Inner Circle"
    bl_options = {'REGISTER', 'UNDO'}

    target_diameter: FloatProperty(
        name="Target Diameter (mm)",
        description="Target inner diameter in millimeters",
        default=4.0,
        min=0.1,
        max=100.0
    )

    def execute(self, context):
        obj = context.active_object
        if obj is None or obj.type != 'MESH':
            self.report({'ERROR'}, "Select a mesh object")
            return {'CANCELLED'}

        # Enter edit mode
        bpy.ops.object.mode_set(mode='EDIT')
        bm = bmesh.from_edit_mesh(obj.data)

        # Find inner vertices (those closest to center with smallest radius)
        center = Vector((0, 0, 0))

        # Calculate vertex distances from center
        vertex_distances = []
        for v in bm.verts:
            dist = math.sqrt(v.co.x**2 + v.co.y**2)
            vertex_distances.append((v, dist))

        if not vertex_distances:
            bpy.ops.object.mode_set(mode='OBJECT')
            self.report({'ERROR'}, "No vertices found")
            return {'CANCELLED'}

        # Sort by distance
        vertex_distances.sort(key=lambda x: x[1])

        # Find the inner ring (vertices at minimum non-zero distance)
        min_dist = None
        inner_verts = []
        tolerance = 0.001  # 1mm tolerance for grouping

        for v, dist in vertex_distances:
            if dist < 0.0001:  # Skip center vertices
                continue
            if min_dist is None:
                min_dist = dist
                inner_verts.append(v)
            elif abs(dist - min_dist) < tolerance:
                inner_verts.append(v)
            else:
                break

        if not inner_verts or min_dist is None:
            bpy.ops.object.mode_set(mode='OBJECT')
            self.report({'ERROR'}, "Could not identify inner circle")
            return {'CANCELLED'}

        # Calculate scale factor for inner circle
        current_diameter = min_dist * 2 * 1000  # Convert to mm
        target_radius = (self.target_diameter / 2) / 1000  # Convert to meters

        # Move inner vertices to new radius
        for v in inner_verts:
            if v.co.x != 0 or v.co.y != 0:
                current_radius = math.sqrt(v.co.x**2 + v.co.y**2)
                scale = target_radius / current_radius
                v.co.x *= scale
                v.co.y *= scale

        bmesh.update_edit_mesh(obj.data)
        bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, f"Inner circle scaled from {current_diameter:.2f}mm to {self.target_diameter}mm")
        return {'FINISHED'}


class JEWELRY_OT_create_prongs(bpy.types.Operator):
    """Create prongs around a center point for holding a gemstone"""
    bl_idname = "jewelry.create_prongs"
    bl_label = "Create Prongs"
    bl_options = {'REGISTER', 'UNDO'}

    num_prongs: IntProperty(
        name="Number of Prongs",
        description="Number of prongs to create",
        default=4,
        min=3,
        max=12
    )

    stone_diameter: FloatProperty(
        name="Stone Diameter (mm)",
        description="Diameter of the gemstone in millimeters",
        default=3.0,
        min=0.5,
        max=50.0
    )

    prong_height: FloatProperty(
        name="Prong Height (mm)",
        description="Height of prongs above base",
        default=1.5,
        min=0.2,
        max=10.0
    )

    prong_thickness: FloatProperty(
        name="Prong Thickness (mm)",
        description="Thickness of each prong",
        default=0.8,
        min=0.2,
        max=5.0
    )

    def execute(self, context):
        # Convert to meters (Blender units)
        stone_radius = (self.stone_diameter / 2) / 1000
        prong_h = self.prong_height / 1000
        prong_t = self.prong_thickness / 1000

        # Create prong collection
        prong_collection = bpy.data.collections.new("Prongs")
        context.scene.collection.children.link(prong_collection)

        # Create prongs around the circle
        for i in range(self.num_prongs):
            angle = (2 * math.pi * i) / self.num_prongs

            # Position on the stone perimeter
            x = stone_radius * math.cos(angle)
            y = stone_radius * math.sin(angle)

            # Create prong mesh
            bpy.ops.mesh.primitive_cone_add(
                vertices=8,
                radius1=prong_t/2,
                radius2=prong_t/4,
                depth=prong_h,
                location=(x, y, prong_h/2)
            )

            prong = context.active_object
            prong.name = f"Prong_{i+1}"

            # Rotate prong to point inward at top
            prong.rotation_euler.x = math.radians(-15)
            prong.rotation_euler.z = angle + math.pi

            # Move to prong collection
            for coll in prong.users_collection:
                coll.objects.unlink(prong)
            prong_collection.objects.link(prong)

        self.report({'INFO'}, f"Created {self.num_prongs} prongs for {self.stone_diameter}mm stone")
        return {'FINISHED'}


class JEWELRY_OT_deepen_grooves(bpy.types.Operator):
    """Deepen grooves/recesses in the mesh"""
    bl_idname = "jewelry.deepen_grooves"
    bl_label = "Deepen Grooves"
    bl_options = {'REGISTER', 'UNDO'}

    depth: FloatProperty(
        name="Depth (mm)",
        description="How much to deepen grooves",
        default=0.3,
        min=0.01,
        max=5.0
    )

    threshold: FloatProperty(
        name="Concavity Threshold",
        description="How concave a vertex must be to be considered a groove",
        default=0.1,
        min=0.0,
        max=1.0
    )

    def execute(self, context):
        obj = context.active_object
        if obj is None or obj.type != 'MESH':
            self.report({'ERROR'}, "Select a mesh object")
            return {'CANCELLED'}

        depth_m = self.depth / 1000  # Convert to meters

        bpy.ops.object.mode_set(mode='EDIT')
        bm = bmesh.from_edit_mesh(obj.data)
        bm.verts.ensure_lookup_table()

        # Calculate vertex normals and identify grooves
        groove_verts = []

        for v in bm.verts:
            if len(v.link_faces) < 2:
                continue

            # Calculate average position of neighbors
            neighbor_center = Vector((0, 0, 0))
            neighbor_count = 0

            for e in v.link_edges:
                other = e.other_vert(v)
                neighbor_center += other.co
                neighbor_count += 1

            if neighbor_count > 0:
                neighbor_center /= neighbor_count

                # Vector from vertex to neighbor center
                to_center = neighbor_center - v.co

                # If neighbors are "above" the vertex (in normal direction), it's a groove
                dot = to_center.normalized().dot(v.normal)

                if dot > self.threshold:
                    groove_verts.append(v)

        # Move groove vertices inward along their normals
        for v in groove_verts:
            v.co -= v.normal * depth_m

        bmesh.update_edit_mesh(obj.data)
        bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, f"Deepened {len(groove_verts)} groove vertices by {self.depth}mm")
        return {'FINISHED'}


class JEWELRY_OT_extrude_pattern(bpy.types.Operator):
    """Extrude raised pattern elements"""
    bl_idname = "jewelry.extrude_pattern"
    bl_label = "Extrude Pattern"
    bl_options = {'REGISTER', 'UNDO'}

    height: FloatProperty(
        name="Height (mm)",
        description="How much to raise the pattern",
        default=0.5,
        min=0.01,
        max=5.0
    )

    threshold: FloatProperty(
        name="Convexity Threshold",
        description="How convex a vertex must be to be considered raised",
        default=0.1,
        min=0.0,
        max=1.0
    )

    def execute(self, context):
        obj = context.active_object
        if obj is None or obj.type != 'MESH':
            self.report({'ERROR'}, "Select a mesh object")
            return {'CANCELLED'}

        height_m = self.height / 1000  # Convert to meters

        bpy.ops.object.mode_set(mode='EDIT')
        bm = bmesh.from_edit_mesh(obj.data)
        bm.verts.ensure_lookup_table()

        # Identify raised vertices (convex)
        raised_verts = []

        for v in bm.verts:
            if len(v.link_faces) < 2:
                continue

            neighbor_center = Vector((0, 0, 0))
            neighbor_count = 0

            for e in v.link_edges:
                other = e.other_vert(v)
                neighbor_center += other.co
                neighbor_count += 1

            if neighbor_count > 0:
                neighbor_center /= neighbor_count
                to_center = neighbor_center - v.co
                dot = to_center.normalized().dot(v.normal)

                # Convex vertices have neighbors "below" them
                if dot < -self.threshold:
                    raised_verts.append(v)

        # Move raised vertices outward along their normals
        for v in raised_verts:
            v.co += v.normal * height_m

        bmesh.update_edit_mesh(obj.data)
        bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, f"Raised {len(raised_verts)} pattern vertices by {self.height}mm")
        return {'FINISHED'}


class JEWELRY_OT_smooth_mesh(bpy.types.Operator):
    """Smooth mesh while preserving sharp edges"""
    bl_idname = "jewelry.smooth_mesh"
    bl_label = "Smooth Mesh"
    bl_options = {'REGISTER', 'UNDO'}

    iterations: IntProperty(
        name="Iterations",
        description="Number of smoothing iterations",
        default=2,
        min=1,
        max=10
    )

    factor: FloatProperty(
        name="Factor",
        description="Smoothing strength",
        default=0.5,
        min=0.0,
        max=1.0
    )

    preserve_edges: BoolProperty(
        name="Preserve Sharp Edges",
        description="Keep sharp edges sharp",
        default=True
    )

    def execute(self, context):
        obj = context.active_object
        if obj is None or obj.type != 'MESH':
            self.report({'ERROR'}, "Select a mesh object")
            return {'CANCELLED'}

        # Add smooth modifier
        mod = obj.modifiers.new(name="JewelrySmooth", type='SMOOTH')
        mod.factor = self.factor
        mod.iterations = self.iterations

        # Apply modifier
        bpy.ops.object.modifier_apply(modifier=mod.name)

        if self.preserve_edges:
            # Mark sharp edges
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.mark_sharp(clear=False, use_verts=False)
            bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, f"Applied {self.iterations} smoothing iterations")
        return {'FINISHED'}


class JEWELRY_OT_cleanup_mesh(bpy.types.Operator):
    """Clean up mesh by removing small artifacts and fixing topology"""
    bl_idname = "jewelry.cleanup_mesh"
    bl_label = "Cleanup Mesh"
    bl_options = {'REGISTER', 'UNDO'}

    merge_distance: FloatProperty(
        name="Merge Distance (mm)",
        description="Merge vertices closer than this distance",
        default=0.05,
        min=0.001,
        max=1.0
    )

    remove_doubles: BoolProperty(
        name="Remove Doubles",
        description="Merge overlapping vertices",
        default=True
    )

    fix_normals: BoolProperty(
        name="Fix Normals",
        description="Recalculate normals to face outward",
        default=True
    )

    def execute(self, context):
        obj = context.active_object
        if obj is None or obj.type != 'MESH':
            self.report({'ERROR'}, "Select a mesh object")
            return {'CANCELLED'}

        merge_m = self.merge_distance / 1000  # Convert to meters

        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')

        removed_count = 0

        if self.remove_doubles:
            # Store vert count before
            bm = bmesh.from_edit_mesh(obj.data)
            before = len(bm.verts)

            bpy.ops.mesh.remove_doubles(threshold=merge_m)

            bm = bmesh.from_edit_mesh(obj.data)
            after = len(bm.verts)
            removed_count = before - after

        if self.fix_normals:
            bpy.ops.mesh.normals_make_consistent(inside=False)

        # Remove loose vertices and edges
        bpy.ops.mesh.delete_loose()

        bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, f"Cleaned mesh: removed {removed_count} duplicate vertices")
        return {'FINISHED'}


class JEWELRY_OT_set_unit_scale(bpy.types.Operator):
    """Set scene to millimeter scale for jewelry work"""
    bl_idname = "jewelry.set_unit_scale"
    bl_label = "Set Jewelry Scale (mm)"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        # Set units to metric millimeters
        context.scene.unit_settings.system = 'METRIC'
        context.scene.unit_settings.scale_length = 0.001  # 1 unit = 1mm
        context.scene.unit_settings.length_unit = 'MILLIMETERS'

        self.report({'INFO'}, "Scene set to millimeter scale")
        return {'FINISHED'}


# ============================================================================
# MCP SERVER
# ============================================================================

class JewelryMCPServer:
    """Socket server for MCP communication with Claude"""

    def __init__(self, host='localhost', port=9876):
        self.host = host
        self.port = port
        self.server = None
        self.running = False
        self.thread = None

    def start(self):
        if self.running:
            return False

        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            self.server.bind((self.host, self.port))
            self.server.listen(5)
            self.running = True
            self.thread = threading.Thread(target=self._run)
            self.thread.daemon = True
            self.thread.start()
            return True
        except Exception as e:
            print(f"Failed to start server: {e}")
            return False

    def stop(self):
        self.running = False
        if self.server:
            self.server.close()

    def _run(self):
        while self.running:
            try:
                self.server.settimeout(1.0)
                try:
                    client, addr = self.server.accept()
                    self._handle_client(client)
                except socket.timeout:
                    continue
            except Exception as e:
                if self.running:
                    print(f"Server error: {e}")

    def _handle_client(self, client):
        try:
            data = client.recv(65536).decode('utf-8')
            if data:
                response = self._process_command(data)
                client.send(json.dumps(response).encode('utf-8'))
        except Exception as e:
            error_response = {"error": str(e)}
            client.send(json.dumps(error_response).encode('utf-8'))
        finally:
            client.close()

    def _process_command(self, data):
        try:
            command = json.loads(data)
            cmd_type = command.get('type', '')
            params = command.get('params', {})

            # Execute command in main thread
            result = {'success': False, 'message': 'Unknown command'}

            def execute():
                nonlocal result
                try:
                    if cmd_type == 'scale_to_size':
                        bpy.ops.jewelry.scale_to_size(
                            target_size=params.get('size', 24.0),
                            dimension=params.get('dimension', 'DIAMETER')
                        )
                        result = {'success': True, 'message': f"Scaled to {params.get('size')}mm"}

                    elif cmd_type == 'scale_inner_circle':
                        bpy.ops.jewelry.scale_inner_circle(
                            target_diameter=params.get('diameter', 4.0)
                        )
                        result = {'success': True, 'message': f"Inner circle set to {params.get('diameter')}mm"}

                    elif cmd_type == 'create_prongs':
                        bpy.ops.jewelry.create_prongs(
                            num_prongs=params.get('count', 4),
                            stone_diameter=params.get('stone_size', 3.0),
                            prong_height=params.get('height', 1.5),
                            prong_thickness=params.get('thickness', 0.8)
                        )
                        result = {'success': True, 'message': f"Created {params.get('count', 4)} prongs"}

                    elif cmd_type == 'deepen_grooves':
                        bpy.ops.jewelry.deepen_grooves(
                            depth=params.get('depth', 0.3),
                            threshold=params.get('threshold', 0.1)
                        )
                        result = {'success': True, 'message': f"Deepened grooves by {params.get('depth')}mm"}

                    elif cmd_type == 'extrude_pattern':
                        bpy.ops.jewelry.extrude_pattern(
                            height=params.get('height', 0.5),
                            threshold=params.get('threshold', 0.1)
                        )
                        result = {'success': True, 'message': f"Extruded pattern by {params.get('height')}mm"}

                    elif cmd_type == 'smooth_mesh':
                        bpy.ops.jewelry.smooth_mesh(
                            iterations=params.get('iterations', 2),
                            factor=params.get('factor', 0.5)
                        )
                        result = {'success': True, 'message': 'Mesh smoothed'}

                    elif cmd_type == 'cleanup_mesh':
                        bpy.ops.jewelry.cleanup_mesh(
                            merge_distance=params.get('merge_distance', 0.05),
                            remove_doubles=params.get('remove_doubles', True),
                            fix_normals=params.get('fix_normals', True)
                        )
                        result = {'success': True, 'message': 'Mesh cleaned up'}

                    elif cmd_type == 'execute_python':
                        code = params.get('code', '')
                        exec(code)
                        result = {'success': True, 'message': 'Code executed'}

                    elif cmd_type == 'get_scene_info':
                        objects = []
                        for obj in bpy.context.scene.objects:
                            obj_info = {
                                'name': obj.name,
                                'type': obj.type,
                                'location': list(obj.location),
                                'dimensions': list(obj.dimensions),
                                'dimensions_mm': [d * 1000 for d in obj.dimensions]
                            }
                            objects.append(obj_info)
                        result = {'success': True, 'objects': objects}

                    elif cmd_type == 'get_selected_info':
                        obj = bpy.context.active_object
                        if obj:
                            result = {
                                'success': True,
                                'name': obj.name,
                                'type': obj.type,
                                'location': list(obj.location),
                                'dimensions': list(obj.dimensions),
                                'dimensions_mm': [d * 1000 for d in obj.dimensions],
                                'vertex_count': len(obj.data.vertices) if obj.type == 'MESH' else 0,
                                'face_count': len(obj.data.polygons) if obj.type == 'MESH' else 0
                            }
                        else:
                            result = {'success': False, 'message': 'No object selected'}

                    else:
                        result = {'success': False, 'message': f'Unknown command: {cmd_type}'}

                except Exception as e:
                    result = {'success': False, 'message': str(e)}

            bpy.app.timers.register(execute, first_interval=0.0)

            # Wait for execution (simple polling)
            import time
            for _ in range(50):  # 5 second timeout
                time.sleep(0.1)
                if result.get('success') is not None:
                    break

            return result

        except json.JSONDecodeError:
            return {'success': False, 'message': 'Invalid JSON'}


# Global server instance
_server = None


# ============================================================================
# UI PANEL
# ============================================================================

class JEWELRY_PT_main_panel(bpy.types.Panel):
    """Jewelry MCP Control Panel"""
    bl_label = "Jewelry MCP"
    bl_idname = "JEWELRY_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Jewelry MCP'

    def draw(self, context):
        layout = self.layout

        # Server controls
        box = layout.box()
        box.label(text="MCP Server", icon='WORLD')

        global _server
        if _server and _server.running:
            box.label(text="Status: Running", icon='CHECKMARK')
            box.operator("jewelry.stop_server", text="Stop Server", icon='PAUSE')
        else:
            box.label(text="Status: Stopped", icon='X')
            box.operator("jewelry.start_server", text="Start Server", icon='PLAY')

        # Quick actions
        box = layout.box()
        box.label(text="Quick Actions", icon='TOOL_SETTINGS')
        box.operator("jewelry.set_unit_scale", text="Set mm Scale", icon='DRIVER_DISTANCE')

        # Scaling tools
        box = layout.box()
        box.label(text="Scaling", icon='FULLSCREEN_ENTER')
        box.operator("jewelry.scale_to_size", icon='ARROW_LEFTRIGHT')
        box.operator("jewelry.scale_inner_circle", icon='MESH_CIRCLE')

        # Jewelry tools
        box = layout.box()
        box.label(text="Jewelry Tools", icon='MESH_ICOSPHERE')
        box.operator("jewelry.create_prongs", icon='OUTLINER_OB_MESH')
        box.operator("jewelry.deepen_grooves", icon='TRIA_DOWN')
        box.operator("jewelry.extrude_pattern", icon='TRIA_UP')

        # Cleanup tools
        box = layout.box()
        box.label(text="Cleanup", icon='BRUSH_DATA')
        box.operator("jewelry.smooth_mesh", icon='MOD_SMOOTH')
        box.operator("jewelry.cleanup_mesh", icon='MESH_DATA')


class JEWELRY_OT_start_server(bpy.types.Operator):
    """Start the MCP server"""
    bl_idname = "jewelry.start_server"
    bl_label = "Start MCP Server"

    def execute(self, context):
        global _server
        if _server is None:
            _server = JewelryMCPServer()

        if _server.start():
            self.report({'INFO'}, f"MCP Server started on port {_server.port}")
        else:
            self.report({'ERROR'}, "Failed to start MCP Server")

        return {'FINISHED'}


class JEWELRY_OT_stop_server(bpy.types.Operator):
    """Stop the MCP server"""
    bl_idname = "jewelry.stop_server"
    bl_label = "Stop MCP Server"

    def execute(self, context):
        global _server
        if _server:
            _server.stop()
            self.report({'INFO'}, "MCP Server stopped")

        return {'FINISHED'}


# ============================================================================
# REGISTRATION
# ============================================================================

classes = [
    JEWELRY_OT_scale_to_size,
    JEWELRY_OT_scale_inner_circle,
    JEWELRY_OT_create_prongs,
    JEWELRY_OT_deepen_grooves,
    JEWELRY_OT_extrude_pattern,
    JEWELRY_OT_smooth_mesh,
    JEWELRY_OT_cleanup_mesh,
    JEWELRY_OT_set_unit_scale,
    JEWELRY_OT_start_server,
    JEWELRY_OT_stop_server,
    JEWELRY_PT_main_panel,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    # Auto-start server on addon load
    global _server
    _server = JewelryMCPServer()
    bpy.app.timers.register(lambda: _server.start() or None, first_interval=1.0)


def unregister():
    global _server
    if _server:
        _server.stop()

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
