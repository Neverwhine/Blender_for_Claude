# Jewelry Design Commands for Claude Code

This document provides example prompts and commands you can use with Claude Code to manipulate your jewelry designs in Blender through MCP.

## Getting Started

After installing the addon and configuring MCP, start with these commands:

```
Set the scene to millimeter scale for jewelry work
```

```
Import my 3D model from [path/to/file.glb]
```

## Sizing and Scaling

### Overall Dimensions

```
Scale the pendant to exactly 24mm in diameter
```

```
Set the ring to 18mm diameter (US size 8)
```

```
Make the earring 15mm tall and 10mm wide
```

```
Resize the charm to fit within a 20mm x 20mm bounding box
```

### Inner Circles and Holes

```
Set the inner circle diameter to 4mm for the gemstone setting
```

```
Make the bail opening 3mm wide
```

```
Adjust the ring band inner diameter to 17.3mm (US size 7)
```

## Prong and Setting Creation

### Basic Prong Settings

```
Create 4 prongs around the center for a 3mm round diamond
```

```
Add 6 prongs for a 5mm stone with 1.2mm prong height
```

```
Create prong setting for a 4mm princess cut stone
```

### Advanced Settings

```
Create a bezel setting for a 6mm round cabochon
```

```
Add claw prongs at the corners for a 4mm square stone
```

## Pattern and Relief Adjustments

### Deepening Grooves

```
Deepen the grooves by 0.3mm to make the pattern more pronounced
```

```
Make the recessed areas 0.5mm deeper
```

```
Increase the depth of the engraved lines by 0.2mm
```

### Raising Patterns

```
Make the raised pattern stick out 0.5mm more
```

```
Extrude the relief design by 0.4mm
```

```
Increase the height of the decorative elements by 0.3mm
```

### Fine-Tuning

```
Deepen only the deepest grooves by 0.2mm (threshold 0.15)
```

```
Raise only the highest points by 0.3mm
```

## Mesh Cleanup and Smoothing

### Smoothing

```
Smooth the mesh surface with 2 iterations
```

```
Apply light smoothing (factor 0.3) to the entire piece
```

```
Smooth the mesh while preserving the sharp edges
```

### Cleanup

```
Clean up the mesh by merging vertices within 0.05mm
```

```
Remove duplicate vertices and fix normals
```

```
Remove small artifacts and clean up the wireframe
```

### Combined Operations

```
Clean up and smooth the imported model:
1. Remove duplicate vertices within 0.03mm
2. Fix inverted normals
3. Apply light smoothing (2 iterations, factor 0.4)
```

## Complex Workflows

### Pendant Adjustment Workflow

```
I have a pendant that needs adjustment:
1. Scale it to 24mm diameter
2. Reduce the inner circle to 4mm
3. Create 4 prongs for a 3mm diamond
4. Deepen the decorative grooves by 0.3mm
5. Smooth the surface
```

### Ring Modification Workflow

```
Adjust my ring model:
1. Set the outer diameter to 20mm
2. Set the inner diameter to 17.3mm (size 7)
3. Make the band 3mm wide
4. Clean up mesh artifacts
5. Smooth the inside surface
```

### Earring Finishing Workflow

```
Finish my earring design:
1. Scale to 12mm diameter
2. Make the pattern stick out 0.4mm more
3. Clean up the mesh
4. Smooth the back surface only
```

## Inspection Commands

### Getting Information

```
What are the current dimensions of the selected object?
```

```
Show me all objects in the scene with their sizes in millimeters
```

```
How many vertices and faces does this mesh have?
```

### Verification

```
Verify the pendant is exactly 24mm in diameter
```

```
Check if the inner hole is 4mm diameter
```

## Common Ring Sizes Reference

When working with rings, use these inner diameter measurements:

| US Size | Inner Diameter (mm) |
|---------|---------------------|
| 5       | 15.7               |
| 6       | 16.5               |
| 7       | 17.3               |
| 8       | 18.1               |
| 9       | 18.9               |
| 10      | 19.8               |

Example:
```
Set the ring inner diameter to 17.3mm for US size 7
```

## Gemstone Size Reference

Common gemstone sizes for prong creation:

| Stone Size | Typical Use |
|------------|-------------|
| 2mm        | Accent stones, melee |
| 3mm        | Small center stones |
| 4mm        | Medium center stones |
| 5mm        | Standard center stones |
| 6mm+       | Large center stones |

## Tips for Best Results

1. **Always start fresh**: Set the scene to mm scale before importing
2. **Work incrementally**: Make one adjustment at a time
3. **Save often**: Save your work before major modifications
4. **Verify dimensions**: Check measurements after each operation
5. **Clean before smoothing**: Remove artifacts before smoothing operations
6. **Use appropriate thresholds**: Adjust thresholds based on your model's detail level

## Troubleshooting

### If commands don't work:

```
Check if the MCP server is running in Blender
```

### If scaling seems wrong:

```
Set the scene to millimeter scale and try again
```

### If prongs look incorrect:

```
Make sure the object is centered at origin before creating prongs
```
