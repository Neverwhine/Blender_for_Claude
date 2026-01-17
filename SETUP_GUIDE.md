# Complete Setup Guide: Blender MCP for Jewelry Design

This guide walks you through setting up Claude Code to control Blender for jewelry design with precise measurements.

## Prerequisites

Before starting, ensure you have:

- **Windows PC** with internet connection
- **Blender 3.6+** installed (4.x recommended)
- **Python 3.10+** installed
- **Claude Code** access (web version)

## Step 1: Install Python Dependencies

### 1.1 Open Command Prompt or PowerShell

Press `Win + R`, type `cmd` or `powershell`, and press Enter.

### 1.2 Verify Python Installation

```cmd
python --version
```

You should see `Python 3.10.x` or higher. If not, download Python from [python.org](https://www.python.org/downloads/).

### 1.3 Install uv Package Manager

```cmd
pip install uv
```

### 1.4 Install blender-mcp

```cmd
uv pip install blender-mcp
```

Or alternatively:
```cmd
pip install blender-mcp
```

## Step 2: Install the Blender Addon

### 2.1 Download the Addon

Download `jewelry_mcp_addon.py` from this repository's `blender_addon/` folder.

### 2.2 Install in Blender

1. Open **Blender**
2. Go to **Edit > Preferences**
3. Click the **Add-ons** tab
4. Click **Install...** button (top right)
5. Navigate to and select `jewelry_mcp_addon.py`
6. Click **Install Add-on**

### 2.3 Enable the Addon

1. In the Add-ons list, search for "Jewelry MCP"
2. Check the box next to **"Interface: Jewelry MCP Server"**
3. Close Preferences

### 2.4 Verify Installation

1. In the 3D Viewport, press **N** to open the sidebar
2. Look for the **"Jewelry MCP"** tab
3. You should see the control panel with server controls

## Step 3: Configure Claude Code MCP

### 3.1 For Claude Code CLI

If you have Claude Code CLI installed, run:

```cmd
claude mcp add blender-jewelry -- cmd /c uvx blender-mcp
```

### 3.2 For Claude Code Web

Since you're using Claude Code on web, you'll need to configure MCP through the web interface:

1. Open Claude Code in your browser
2. Look for MCP/Server settings in the interface
3. Add a new MCP server with these settings:
   - **Name**: `blender-jewelry`
   - **Command**: `uvx`
   - **Arguments**: `blender-mcp`

### 3.3 Alternative: Manual Configuration

Create or edit your `.mcp.json` file in your project directory:

```json
{
  "mcpServers": {
    "blender-jewelry": {
      "command": "uvx",
      "args": ["blender-mcp"],
      "env": {
        "BLENDER_HOST": "localhost",
        "BLENDER_PORT": "9876"
      }
    }
  }
}
```

## Step 4: Start the MCP Server in Blender

### 4.1 Open Blender

1. Launch Blender
2. Press **N** to open the sidebar (if not visible)
3. Click on the **"Jewelry MCP"** tab

### 4.2 Start the Server

1. In the Jewelry MCP panel, click **"Start Server"**
2. The status should change to **"Status: Running"**
3. The server listens on port **9876** by default

### 4.3 Set Jewelry Scale (Optional but Recommended)

Click **"Set mm Scale"** to configure the scene for millimeter measurements.

## Step 5: Verify the Connection

### 5.1 In Claude Code

1. Open Claude Code
2. Type `/mcp` to check MCP server status
3. You should see `blender-jewelry: connected`

### 5.2 Test a Simple Command

Ask Claude:
```
Get the current scene information from Blender
```

If working, you'll receive information about objects in your Blender scene.

## Step 6: Your Jewelry Design Workflow

### 6.1 Import Your AI-Generated Model

1. In Blender, go to **File > Import**
2. Choose your format (GLB, OBJ, FBX)
3. Select your model from Tripo3D or Meshy
4. The model will appear in the scene

### 6.2 Example Workflow

Tell Claude:

```
I have a pendant imported. Please:
1. Scale it to 24mm diameter
2. Set the inner circle to 4mm diameter
3. Create 4 prongs for a 3mm diamond
4. Deepen the grooves by 0.3mm
5. Smooth and clean up the mesh
```

### 6.3 Export for 3D Printing

After modifications:
1. **File > Export > STL** (for 3D printing)
2. Or **File > Export > GLB** (for rendering)

## Troubleshooting

### Server Won't Start

- Check if port 9876 is already in use
- Try restarting Blender
- Check Blender's System Console for errors (Window > Toggle System Console)

### MCP Not Connecting

- Ensure the server is running in Blender (check "Status: Running")
- Verify blender-mcp is installed: `pip show blender-mcp`
- Try restarting Claude Code

### Commands Not Working

- The first command sometimes fails - try again
- Make sure an object is selected in Blender
- Break complex operations into smaller steps

### Scaling Issues

- Always click "Set mm Scale" first
- Verify your model's units after import
- Check dimensions with: "What are the dimensions of the selected object?"

## Quick Reference: Common Commands

| Task | Example Command |
|------|-----------------|
| Scale to size | "Scale the pendant to 24mm diameter" |
| Inner circle | "Set the inner circle to 4mm diameter" |
| Create prongs | "Create 4 prongs for a 3mm diamond" |
| Deepen grooves | "Deepen the grooves by 0.3mm" |
| Raise pattern | "Make the pattern stick out 0.5mm more" |
| Smooth mesh | "Smooth the mesh surface" |
| Clean up | "Clean up the mesh and fix normals" |
| Get info | "What are the current dimensions?" |

## Support

- **blender-mcp issues**: [github.com/ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp)
- **Claude Code issues**: [github.com/anthropics/claude-code](https://github.com/anthropics/claude-code)
- **Blender support**: [blender.org/support](https://www.blender.org/support/)

## Next Steps

1. Practice with simple shapes first
2. Import a test model and try basic scaling
3. Gradually move to more complex adjustments
4. Develop your own workflow based on your needs

Good luck with your jewelry designs!
