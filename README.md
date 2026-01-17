# Blender MCP for Jewelry Design

A Model Context Protocol (MCP) integration for controlling Blender through Claude Code, specifically optimized for jewelry design workflows with precise measurements.

## Features

- **Precise Measurements**: Set exact dimensions in millimeters for jewelry pieces
- **Prong Creation**: Automatically create prong settings for gemstones
- **Pattern Manipulation**: Deepen grooves and adjust relief patterns
- **Mesh Cleanup**: Clean up lines and smooth surfaces
- **Real-world Units**: Work with actual jewelry dimensions (mm)

## Requirements

- **Blender 3.6+** (tested with 4.x)
- **Python 3.10+**
- **uv** package manager
- **Claude Code** (web or CLI)

## Quick Start

### 1. Install the Blender Addon

1. Open Blender
2. Go to **Edit > Preferences > Add-ons**
3. Click **Install...**
4. Select `blender_addon/jewelry_mcp_addon.py` from this repository
5. Enable the addon by checking the box next to "Jewelry MCP Server"
6. In the 3D Viewport sidebar (press N), find the "Jewelry MCP" panel
7. Click **Start Server**

### 2. Install the MCP Server

```bash
# Install uv if you don't have it
pip install uv

# Install blender-mcp
uv pip install blender-mcp
```

### 3. Configure Claude Code

Run this command in your terminal:

```bash
claude mcp add blender-jewelry -- uvx blender-mcp
```

Or add to your `.mcp.json`:

```json
{
  "mcpServers": {
    "blender-jewelry": {
      "command": "uvx",
      "args": ["blender-mcp"]
    }
  }
}
```

### 4. Verify Connection

1. Start Blender with the addon server running
2. In Claude Code, run `/mcp` to verify the connection shows "connected"

## Jewelry Design Tools

### Precise Scaling

Tell Claude to resize objects with exact measurements:
- "Scale the pendant to 24mm diameter"
- "Set the ring band width to 2.5mm"
- "Make the bail 8mm tall"

### Prong Creation

Create gemstone settings:
- "Create 4 prongs around the center hole for a 3mm diamond"
- "Add 6 prongs for a 5mm round stone"

### Pattern Adjustments

Modify surface details:
- "Deepen the grooves by 0.5mm"
- "Make the pattern stick out 1mm more"
- "Extrude the design elements by 0.3mm"

### Mesh Cleanup

Clean up imported models:
- "Smooth the mesh edges"
- "Clean up the wireframe lines"
- "Remove small artifacts under 0.1mm"

## Example Workflow

```
1. Import your AI-generated 3D model (from Tripo3D or Meshy)
2. Ask Claude: "Increase the pendant size to 24mm diameter"
3. Ask Claude: "Reduce the inner circle to 4mm diameter"
4. Ask Claude: "Create 4 prongs around the inner circle for a 3mm diamond"
5. Ask Claude: "Deepen the grooves by 0.3mm"
6. Ask Claude: "Smooth the surface and clean up mesh artifacts"
7. Export for 3D printing or rendering
```

## Troubleshooting

### Connection Issues

1. Make sure Blender is running with the addon server started
2. Check that port 9876 is not blocked
3. Run `claude --mcp-debug` for detailed connection info

### Server Not Starting

1. Check Blender's console for error messages
2. Ensure no other application is using port 9876
3. Try restarting Blender

### Commands Not Working

1. First command sometimes fails - try again
2. Break complex operations into smaller steps
3. Save your work before executing mesh modifications

## File Structure

```
Blender_for_Claude/
├── README.md                    # This file
├── blender_addon/
│   └── jewelry_mcp_addon.py     # Custom Blender addon
├── mcp_config/
│   └── .mcp.json               # MCP configuration template
├── scripts/
│   ├── install.sh              # Linux/Mac install script
│   └── install.ps1             # Windows install script
└── examples/
    └── jewelry_commands.md     # Example commands
```

## License

MIT License
